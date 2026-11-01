#!/usr/bin/env python3
"""Polyglot Vault -- AES-GCM is not key-committing.

A ticket is verified only by its tag.  GHASH is *linear* in the ciphertext
blocks, so an n-block ciphertext carries n*128 bits of freedom: for any n
candidate keys we can solve the linear system

    tag(K_k) = GHASH_{H_k}(C) xor E_{K_k}(J0) = T          k = 1..n

for the blocks C_i.  One login therefore tests n passphrases at once, which
turns the 200-login budget into thousands of guesses.
"""
from __future__ import annotations

import binascii
import json
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, "/run/media/cpkakaping/Data/concour/polyglot-vault")
import gf128  # noqa: E402

from argon2.low_level import Type, hash_secret_raw  # noqa: E402
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes  # noqa: E402

TAG_INT = 0
BATCH = 32


def ecb(key: bytes, block: bytes) -> bytes:
    enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
    return enc.update(block) + enc.finalize()


def gmul(a: int, b: int) -> int:
    return gf128.mul(a, b)


def gpow(a: int, n: int) -> int:
    r = 1 << 127  # multiplicative identity in this bit order
    while n:
        if n & 1:
            r = gmul(r, a)
        a = gmul(a, a)
        n >>= 1
    return r


def ginv(a: int) -> int:
    return gpow(a, (1 << 128) - 2)


def build_ticket(keys: list[bytes], nonce: bytes, tag_int: int) -> bytes:
    """ciphertext of len(keys) blocks authenticating under every key in `keys`."""
    n = len(keys)
    j0 = nonce + b"\x00\x00\x00\x01"
    length_block = (0).to_bytes(8, "big") + (n * 16 * 8).to_bytes(8, "big")
    lb = gf128.block_to_int(length_block)

    rows = []
    rhs = []
    for key in keys:
        h = gf128.hash_subkey(key)
        e0 = gf128.block_to_int(ecb(key, j0))
        # rhs_k = T xor E_k(J0) xor L*H ; coefficients C_i * H^(n-i)
        rhs.append(tag_int ^ e0 ^ gmul(lb, h))
        hp = [0] * (n + 2)
        hp[0] = 1 << 127
        for i in range(1, n + 2):
            hp[i] = gmul(hp[i - 1], h)
        # GHASH folds the length block in with one more multiply by H:
        # C_i contributes H^(n-i+2), the length block contributes H.
        rows.append([hp[n - i + 1] for i in range(n)])

    # gaussian elimination over GF(2^128)
    mat = [rows[k][:] + [rhs[k]] for k in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if mat[r][col]:
                piv = r
                break
        if piv is None:
            raise RuntimeError("singular matrix")
        mat[col], mat[piv] = mat[piv], mat[col]
        inv = ginv(mat[col][col])
        mat[col] = [gmul(v, inv) for v in mat[col]]
        for r in range(n):
            if r != col and mat[r][col]:
                f = mat[r][col]
                mat[r] = [mat[r][i] ^ gmul(f, mat[col][i]) for i in range(n + 1)]
    blocks = [gf128.int_to_block(mat[i][n]) for i in range(n)]
    ct = b"".join(blocks)
    for k, key in enumerate(keys):
        assert gf128.tag_for(key, nonce, ct) == gf128.int_to_block(tag_int), "ticket mismatch"
    return ct


def post(base: str, path: str, payload: dict) -> dict:
    req = urllib.request.Request(
        base + path,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as exc:
        return json.loads(exc.read())


def login(base: str, keys: list[bytes]) -> bool:
    nonce = b"\x00" * 12
    ct = build_ticket(keys, nonce, TAG_INT)
    ticket = nonce + ct + TAG_INT.to_bytes(16, "big")
    out = post(base, "/login", {"ticket_hex": binascii.hexlify(ticket).decode()})
    print("   login ->", out)
    if out.get("status") == "accepted":
        return True
    if "budget" not in out and "error" in out:
        raise RuntimeError(out)
    if out.get("budget") == 0 and out.get("status") != "accepted":
        raise RuntimeError("budget exhausted")
    return False


def main() -> None:
    base = sys.argv[1] if len(sys.argv) > 1 else "http://crypto.ctf.yogosha.com:9003"
    params = json.loads(urllib.request.urlopen(base + "/params", timeout=10).read())
    salt = bytes.fromhex(params["salt"])
    words = params["grammar"]["words"]
    print("[*] words=%d candidates=%d salt=%s" % (len(words), len(words) ** 2, salt.hex()))

    cands = ["%s-%s" % (a, b) for a in words for b in words]

    def kdf(pw: str) -> bytes:
        return hash_secret_raw(
            pw.encode(),
            salt,
            time_cost=params["kdf"]["time_cost"],
            memory_cost=params["kdf"]["memory_cost"],
            parallelism=params["kdf"]["parallelism"],
            hash_len=params["kdf"]["hash_len"],
            type=Type.ID,
        )

    t0 = time.time()
    keys = [kdf(c) for c in cands]
    print("[*] derived %d keys in %.1fs" % (len(keys), time.time() - t0))

    hit = None
    for start in range(0, len(cands), BATCH):
        batch = cands[start : start + BATCH]
        kb = keys[start : start + BATCH]
        print("[*] batch %d..%d" % (start, start + len(batch) - 1))
        if login(base, kb):
            hit = list(range(start, start + len(batch)))
            break
    if hit is None:
        print("[!] no batch accepted")
        return

    # narrow the batch down with the same trick on subsets
    while len(hit) > 1:
        half = hit[: len(hit) // 2]
        if login(base, [keys[i] for i in half]):
            hit = half
        else:
            hit = hit[len(hit) // 2 :]
    pw = cands[hit[0]]
    print("[+] owner passphrase: %s" % pw)
    print("[+] unlock:", post(base, "/unlock", {"password": pw}))


if __name__ == "__main__":
    main()
