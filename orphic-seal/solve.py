#!/usr/bin/env python3
"""Orphic Seal: enroll_challenge omits the last commitment from the transcript,
so the final OR-clause challenge is unconstrained."""
import hashlib
import json
import os
import sys
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://crypto.ctf.yogosha.com:9001"


def post(path, obj):
    req = urllib.request.Request(BASE + path, data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def main():
    with urllib.request.urlopen(BASE + "/params", timeout=20) as r:
        prm = json.loads(r.read())
    P = int(prm["p"], 16)
    Q = int(prm["q"], 16)
    G = int(prm["g"], 16)
    ys = [int(y, 16) for y in prm["issuer_keys"]]
    n = len(ys)
    EB = (P.bit_length() + 7) // 8

    def encode(x):
        return (x % P).to_bytes(EB, "big")

    def field(b):
        return len(b).to_bytes(4, "big") + b

    def exp(b, e):
        return pow(b, e % Q, P)

    c = [int.from_bytes(os.urandom(32), "big") % Q for _ in range(n)]
    s = [int.from_bytes(os.urandom(32), "big") % Q for _ in range(n)]
    rs = [exp(G, s[i]) * pow(exp(ys[i], c[i]), P - 2, P) % P for i in range(n)]

    h = hashlib.sha512()
    h.update(prm["domain_enroll"].encode())
    for i in range(n):
        h.update(field(encode(ys[i])))
    for i in range(n - 1):          # the bug: r[n-1] is never hashed
        h.update(field(encode(rs[i])))
    expected = int.from_bytes(h.digest(), "big") % Q

    c[n - 1] = (expected - sum(c[:n - 1])) % Q
    proof = {"c": [format(x, "x") for x in c], "s": [format(x, "x") for x in s]}
    st, resp = post("/enroll", proof)
    print("enroll", st, resp)
    if st != 200:
        return
    st, resp = post("/mint", {"credential": resp["credential"]})
    print("mint", st, resp)


if __name__ == "__main__":
    main()
