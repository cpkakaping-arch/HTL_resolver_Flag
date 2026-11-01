#!/usr/bin/env python3
"""Byte Ladder: AES-ECB(data || secret) oracle, byte-at-a-time recovery."""
import json
import string
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://crypto.ctf.yogosha.com:9005"
ALPHABET = [c.encode() for c in (string.printable[:-6] + " ")]


def enc(data: bytes) -> bytes:
    body = json.dumps({"data": data.hex()}).encode()
    req = urllib.request.Request(BASE + "/enc", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return bytes.fromhex(json.loads(r.read())["ct"])


def main():
    known = b""
    for i in range(120):
        pad = b"Z" * (15 - (i % 16))
        feed = pad + known
        block = i // 16
        lo, hi = block * 16, (block + 1) * 16
        target = enc(pad)[lo:hi]

        def probe(b):
            return b, enc(feed + b)[lo:hi]

        with ThreadPoolExecutor(max_workers=24) as ex:
            for b, blk in ex.map(probe, ALPHABET):
                if blk == target:
                    known += b
                    print(repr(known), flush=True)
                    break
            else:
                print("no candidate at", i, "known=", repr(known))
                return
        if known.endswith(b"}"):
            print("FLAG:", known.decode())
            return


if __name__ == "__main__":
    main()
