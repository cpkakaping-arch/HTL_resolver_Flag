"""Seam Split solver.

The appliance stamps one high-entropy block H at the top of every seam-prime,
but each prime has a different number of random low bits, so the primes (and the
moduli) have different lengths.  Shifting each modulus up to a common length
aligns the seams, turning the instance into a textbook implicit-factorization
problem: all shifted primes share their top t bits.

Run the classic implicit-factorization lattice over a range of t and read the
factor back out of the reduced basis with gcd(v[i], N[i]).

Usage:
    python3 solve.py            # local decrypt
    python3 solve.py --remote   # also POST the factor to the verifier
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from math import gcd

from fpylll import IntegerMatrix, LLL

HERE = os.path.dirname(os.path.abspath(__file__))
SERVICE = "http://crypto.ctf.yogosha.com:9004"


def load_keys() -> tuple[int, list[int], int, int]:
    with open(os.path.join(HERE, "keys.json"), "r", encoding="utf-8") as fh:
        data = json.load(fh)
    moduli = [int(h, 16) for h in data["moduli"]]
    return int(data["e"]), moduli, int(data["flag_index"]), int(data["flag_ciphertext"], 16)


def lattice_factors(moduli: list[int]) -> list[int] | None:
    """Recover one factor per modulus by aligning the shared seam."""
    bits = [n.bit_length() for n in moduli]
    top = max(bits)
    # Common length: every seam-prime ends up with the same bit length, so the
    # shared prefix sits at the same place.
    scaled = [n << (top - b) for n, b in zip(moduli, bits)]
    n = max(v.bit_length() for v in scaled)
    k = len(moduli)

    for t in range(64, n // 2 + 1, 4):
        basis = IntegerMatrix(k, k)
        basis[0, 0] = 1 << (n - t)
        for i in range(1, k):
            basis[0, i] = scaled[i]
        for i in range(1, k):
            basis[i, i] = -scaled[0]

        LLL.reduction(basis)

        for row in range(k):
            vec = [int(basis[row, col]) for col in range(k)]
            found = [gcd(abs(vec[i]), moduli[i]) for i in range(k)]
            if all(1 < g < moduli[i] for i, g in enumerate(found)):
                return found
    return None


def decrypt(p: int, q: int, e: int, ciphertext: int) -> bytes:
    phi = (p - 1) * (q - 1)
    m = pow(ciphertext, pow(e, -1, phi), p * q)
    return m.to_bytes((m.bit_length() + 7) // 8, "big")


def ask_verifier(factor: int) -> str:
    body = json.dumps({"p": format(factor, "x")}).encode()
    req = urllib.request.Request(
        SERVICE + "/factor",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())["flag"]


def main() -> None:
    e, moduli, idx, ciphertext = load_keys()
    factors = lattice_factors(moduli)
    if factors is None:
        raise SystemExit("no factor recovered")

    p = factors[idx]
    q = moduli[idx] // p
    print(f"factor      : {p.bit_length()}-bit")
    print(f"cofactor    : {q.bit_length()}-bit")
    print(f"check       : {moduli[idx] % p == 0}")
    print(f"plaintext   : {decrypt(p, q, e, ciphertext).decode()}")

    if "--remote" in sys.argv:
        print(f"verifier    : {ask_verifier(p)}")


if __name__ == "__main__":
    main()
