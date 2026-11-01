#!/usr/bin/env python3
"""Lattice Static: the decapsulation endpoint is a plaintext-confirmation oracle.

Ciphertext with u = e_j (constant 1 in one module row) gives w = v - s_j.
Setting every v coefficient to q/2 pins all decoded bits to 1 except the one
probed coefficient, which is placed next to the 3q/4 rounding boundary.  The
accept/reject answer then reveals that coefficient of s.  Recover s, decode the
published flag ciphertext and unseal the box.
"""
import base64
import hashlib
import hmac
import json
import sys
import time
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://crypto.ctf.yogosha.com:9002"
N, K, Q, Q2 = 128, 3, 3457, 1729
DOM_TAG = b"lattice-static/tag/v1"
DOM_KEY = b"lattice-static/key/v1"
DOM_STREAM = b"lattice-static/stream/v1"
DOM_MAC = b"lattice-static/mac/v1"


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=30) as r:
        return json.loads(r.read())


def decap(obj):
    body = json.dumps(obj).encode()
    while True:
        req = urllib.request.Request(BASE + "/decap", data=body,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status == 200
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(2)
                continue
            if e.code == 422:
                return False
            raise


def bits_bytes(bits):
    out = bytearray(len(bits) // 8)
    for i, b in enumerate(bits):
        if b & 1:
            out[i >> 3] |= 1 << (i & 7)
    return bytes(out)


def tag_of(bits):
    return hashlib.sha256(DOM_TAG + bits_bytes(bits)).hexdigest()


def decode(poly):
    return [1 if (Q // 4) <= (c % Q) < (3 * Q) // 4 else 0 for c in poly]


def main():
    pk = get("/pk")
    flagct = get("/flag_ct")
    ct = flagct["ct"]
    box = base64.b64decode(flagct["box"])

    s = [[0] * N for _ in range(K)]
    queries = 0
    # v_p = 2593,2592,2591,2590 -> bit 1 iff s >= 2, 1, 0, -1
    for j in range(K):
        for p in range(N):
            pattern = ""
            for vp in (2593, 2592, 2591, 2590):
                u = [[0] * N for _ in range(K)]
                u[j][0] = 1
                v = [Q2] * N
                v[p] = vp
                ok = decap({"u": u, "v": v, "tag": tag_of([1] * N)})
                queries += 1
                pattern += "1" if ok else "0"
            s[j][p] = {"1111": 2, "0111": 1, "0011": 0,
                       "0001": -1, "0000": -2}.get(pattern)
            if s[j][p] is None:
                raise SystemExit(f"ambiguous pattern {pattern} at s[{j}][{p}]")
        print("row", j, "done, queries", queries, flush=True)

    w = list(ct["v"])
    for j in range(K):
        uj = ct["u"][j]
        for i in range(N):
            if uj[i]:
                for k in range(N):
                    idx = i + k
                    if idx < N:
                        w[idx] -= s[j][k] * uj[i]
                    else:
                        w[idx - N] += s[j][k] * uj[i]
    w = [x % Q for x in w]
    m = decode(w)
    good = tag_of(m) == ct["tag"]
    print("flag ct tag matches recovered m:", good)
    if not good:
        return
    key = hashlib.sha256(DOM_KEY + bits_bytes(m)).digest()
    nonce, enc, mac = box[:16], box[16:-32], box[-32:]
    expected = hmac.new(key, DOM_MAC + nonce + enc, hashlib.sha256).digest()
    print("box mac ok:", expected == mac)
    stream = bytearray()
    counter = 0
    while len(stream) < len(enc):
        stream += hashlib.sha256(DOM_STREAM + key + nonce + counter.to_bytes(8, "big")).digest()
        counter += 1
    print("FLAG:", bytes(a ^ b for a, b in zip(enc, stream)).decode())


if __name__ == "__main__":
    main()
