#!/usr/bin/env python3
"""
DFIRx01..DFIRx06 -- poste LYC-B12-07 (collection "poste07-triage").

Usage:
    python3 solve.py [path/to/collection]

Dependencies:
    x01..x04 : stdlib only
    x05      : pykeepass + argon2-cffi (KDBX 4), plus the raw CVE-2023-32784 scan
    x06      : impacket + pycryptodome + cryptography (DPAPI + DPAPI-NG)
Run with the venv that has those installed, or let the x05/x06 parts fail loudly.
"""

import base64
import datetime
import hashlib
import hmac
import io
import os
import re
import struct
import sys
import zipfile

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
USER_SID = "S-1-5-21-3358796644-257208423-3314863835-1002"
PW = "objectifsecurite"          # verified against the DPAPI masterkey (see x04)


def p(*parts):
    return os.path.join(ROOT, *parts)


def filetime(ft):
    return datetime.datetime(1601, 1, 1) + datetime.timedelta(microseconds=ft // 10)


# ---------------------------------------------------------------- x01
def x01():
    hist = p("C/Users/eleve/AppData/Roaming/Microsoft/Windows/PowerShell/PSReadLine/ConsoleHost_history.txt")
    txt = open(hist, "rb").read().decode("utf-8", "replace")
    m = re.search(r"([\w.-]+\.exe)\s+-s\s+-A.*?-o\s+\"([^\"]+)\"\s+(\S+)", txt)
    return f"{m.group(1).lower()}_T1105", f"downloader={m.group(1)} url={m.group(3)} -> {m.group(2)}"


# ---------------------------------------------------------------- x02
def x02():
    tasks = p("C/Windows/System32/Tasks")
    for name in sorted(os.listdir(tasks)):
        f = os.path.join(tasks, name)
        if not os.path.isfile(f):
            continue
        xml = open(f, "rb").read().decode("utf-16", errors="replace")
        if "vlc-updater" in xml.lower():
            cmd = re.search(r"<Command>(.*?)</Command>", xml)
            args = re.search(r"<Arguments>(.*?)</Arguments>", xml)
            return f"{name}_T1053.005", f"cmd={cmd.group(1)} args={args.group(1)}"
    raise SystemExit("no malicious task found")


# ---------------------------------------------------------------- x03
def x03():
    rb = p("C/$Recycle.Bin", USER_SID)
    for f in os.listdir(rb):
        if f.startswith("$I"):
            d = open(os.path.join(rb, f), "rb").read()
            size = struct.unpack("<Q", d[8:16])[0]
            ft = struct.unpack("<Q", d[16:24])[0]
            path = d[28:].decode("utf-16-le").rstrip("\x00")
            return filetime(ft).strftime("%Y-%m-%dT%H:%M:%SZ"), f"{path} (size={size}, mtime={filetime(ft).isoformat()}Z)"
    raise SystemExit("no $I file")


# ---------------------------------------------------------------- x04
def x04():
    xml = open(p("C/Windows/Panther/unattend.xml"), encoding="utf-8-sig").read()
    raw = re.search(r"<Value>(.*?)</Value>", xml).group(1)
    decoded = base64.b64decode(raw).decode("utf-16-le")
    return PW, f"unattend base64 -> {decoded!r}; DPAPI masterkey only unlocks with {PW!r}"


# ---------------------------------------------------------------- x05
def keepass_master_password(dump_path):
    """CVE-2023-32784: leftover '***X' strings give every char but the first."""
    data = open(dump_path, "rb").read()
    cands, run, i, n = [], 0, 0, len(data)
    while i < n - 1:
        if data[i] == 0xCF and data[i + 1] == 0x25:      # U+25CF '●'
            run += 1
            i += 1
        elif run:
            if 0x20 <= data[i] <= 0x7E and data[i + 1] == 0x00:
                c = (run * b"\xcf\x25") + bytes([data[i], 0])
                if c not in cands:
                    cands.append(c)
            run = 0
        i += 1
    groups = {}
    for c in cands:
        s = c.decode("utf-16-le")
        groups.setdefault(len(s) - 1, []).append(s[-1])
    return groups


def x05():
    from pykeepass import PyKeePass

    zpath = p("C/Users/Public/Documents/sauvegarde_b12.zip")
    with zipfile.ZipFile(zpath) as z:
        z.extract("KeePass.DMP", "/tmp")
        z.extract("Database.kdbx", "/tmp")
    groups = keepass_master_password("/tmp/KeePass.DMP")
    tail = "".join(groups[i][0] for i in range(1, max(groups) + 1))
    kp, master_pw = None, None
    for ch in "\x00" + "".join(chr(c) for c in range(0x20, 0x7F)):
        try:
            kp = PyKeePass("/tmp/Database.kdbx", password=ch + tail)
            master_pw = ch + tail
            break
        except Exception:
            pass
    if kp is None:
        raise SystemExit("keepass master password not recovered")
    for e in kp.entries:
        if "admin" in (e.title or "").lower():
            return f"{e.username}:{e.password}", f"master={master_pw!r} entry={e.title!r}"
    raise SystemExit("admin entry not found")


# ---------------------------------------------------------------- x06
def x06():
    from impacket.dpapi import DPAPI_BLOB, MasterKey, MasterKeyFile, deriveKeysFromUser
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.keywrap import aes_key_unwrap

    mk = p("C/Users/eleve/AppData/Roaming/Microsoft/Protect", USER_SID,
           "486a28e9-d78a-4864-a14b-09cb28caf143")
    d = open(mk, "rb").read()
    mkf = MasterKeyFile(d)
    master = MasterKey(d[128:128 + mkf["MasterKeyLen"]])
    master.decrypt(deriveKeysFromUser(USER_SID, PW)[0])
    assert master.decryptedKey, "masterkey decrypt failed"

    blob = p("C/Users/eleve/AppData/Local/Microsoft/Windows/Clipboard/Pinned",
             "{804949FD-F327-4D4C-8F19-2CC3B98D6978}",
             "{63210D0A-C073-4768-918D-A7E385D52EDD}", "VGV4dA==")
    raw = open(blob, "rb").read()

    # DPAPI-NG/CNG blob: CMS-ish envelope; offset 0x2d is the nested DPAPI blob
    # (AES-256/SHA-512) holding the AES-256 key-wrap KEK, the 40-byte wrapped CEK
    # sits at 0x170, the 12-byte GCM nonce at 0x1b6 and the ciphertext at 0x1c5.
    kek = DPAPI_BLOB(raw[0x2D:0x2D + 0x106]).decrypt(master.decryptedKey)
    cek = aes_key_unwrap(kek, raw[0x170:0x170 + 40])
    pt = AESGCM(cek).decrypt(raw[0x1B6:0x1B6 + 12], raw[0x1C5:], None)
    return pt.decode("utf-16-le"), f"kek={kek.hex()} cek={cek.hex()}"


ANSWERS = [
    ("DFIRx01", x01),
    ("DFIRx02", x02),
    ("DFIRx03", x03),
    ("DFIRx04", x04),
    ("DFIRx05", x05),
    ("DFIRx06", x06),
]

if __name__ == "__main__":
    for name, fn in ANSWERS:
        try:
            ans, detail = fn()
            print(f"{name}: {ans}\n          {detail}")
        except SystemExit as e:
            print(f"{name}: ERROR {e}")
        except Exception as e:
            print(f"{name}: ERROR {type(e).__name__}: {e}")
