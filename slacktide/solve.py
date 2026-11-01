#!/usr/bin/env python3
"""
SLACKTIDE — solve.

disk.img contient deux partitions :
  p1 : ext4 (32 Mio)  -> /payload (f00..f39), /logs (30 leurres), /etc
  p2 : btrfs (128 Mio) -> arbre leurre (8 x 80 fichiers de 40 'x')

Le code RS(55,31) est porté par les nanosecondes des inodes ext4 :
  atime_ns & 0xFF  = symbole du codeword
  mtime_ns & 0xFF  = index du symbole (0xA5 ? non : l'index)
  ctime_ns & 0xFF  = 0xA5 (marqueur "inode sain")

12 inodes ont leurs 3 champs randomisés (nettoyage) : leurs symboles sont
perdus. Les 15 derniers symboles (40..54) ont été supprimés avec les
fichiers f40..f54. On a donc 24 syndromes, 2 contraintes de format
(prefixe "HTL") et 27 inconnues : 1 degré de liberté -> 256 candidats,
un seul est du texte lisible.

Usage : python3 solve.py [disk.img]
"""
import struct
import sys

# ---------------------------------------------------------------- GF(2^8)
EXP = [0] * 512
LOG = [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x
    LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def mul(a, b):
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def inv(a):
    return EXP[255 - LOG[a]] if a else 0


N, NSYM = 55, 24          # longueur du codeword, symboles de parité
K = N - NSYM              # 31 symboles de message


# ------------------------------------------------------------- partitions
def partitions(img):
    parts = []
    for i in range(4):
        e = img[446 + 16 * i: 446 + 16 * (i + 1)]
        if len(e) < 16 or e[4] == 0:
            continue
        start = struct.unpack_from("<I", e, 8)[0] * 512
        size = struct.unpack_from("<I", e, 12)[0] * 512
        parts.append(img[start:start + size])
    return parts


# ------------------------------------------------------------ ext4 inodes
def inode_table(ext4, ino):
    """Retourne (offset_table, block_size) pour l'inode `ino`."""
    sb = ext4[1024:2048]
    log_bs = struct.unpack_from("<I", sb, 0x18)[0]
    bs = 1024 << log_bs
    inodes_per_group = struct.unpack_from("<I", sb, 0x28)[0]
    first_data_block = struct.unpack_from("<I", sb, 0x14)[0]
    gdt_blk = first_data_block + 1
    gdt = ext4[gdt_blk * bs: (gdt_blk + 1) * bs]
    group = (ino - 1) // inodes_per_group
    index = (ino - 1) % inodes_per_group
    # taille du descripteur : 32 octets, ou 64 si l'option "64bit" est active
    desc_size = struct.unpack_from("<H", sb, 0xFE)[0]
    if desc_size < 32:
        desc_size = 32
    # bg_block_bitmap, bg_inode_bitmap, bg_inode_table (+ high 32 bits a 0x28)
    ent = gdt[group * desc_size:(group + 1) * desc_size]
    itable_lo = struct.unpack_from("<I", ent, 8)[0]
    itable_hi = struct.unpack_from("<I", ent, 0x28)[0] if desc_size >= 64 else 0
    itable = itable_lo | (itable_hi << 32)
    return itable * bs + index * 256


def read_inode(ext4, ino):
    off = inode_table(ext4, ino)
    return ext4[off:off + 256]


def ns(inode, field_off):
    """Nanosecondes d'un champ de temps ext4 : (extra >> 2)."""
    return struct.unpack_from("<I", inode, field_off)[0] >> 2


def dir_entries(ext4, inode):
    """Itere (nom, ino) d'un repertoire non-indexe (extent -> 1 bloc)."""
    bs = 1024 << struct.unpack_from("<I", ext4, 1024 + 0x18)[0]
    out = []
    if struct.unpack_from("<H", inode, 0x28)[0] != 0xF30A:
        return out
    entries = struct.unpack_from("<H", inode, 0x2A)[0]
    for e in range(entries):
        _lblk, _len, _hi, lo = struct.unpack_from("<IHHI", inode, 0x34 + 12 * e)
        blk = ext4[lo * bs:(lo + 1) * bs]
        pos = 0
        while pos + 8 <= len(blk):
            e_ino, rec_len, name_len, ftype = struct.unpack_from("<IHBB", blk, pos)
            if rec_len == 0:
                break
            name = blk[pos + 8:pos + 8 + name_len].decode("latin1")
            if e_ino and name not in (".", ".."):
                out.append((name, e_ino))
            pos += rec_len
    return out


def find_dir(ext4, name):
    root = read_inode(ext4, 2)
    for n, ino in dir_entries(ext4, root):
        if n == name:
            return ino
    return None


# ------------------------------------------------------------------- solve
def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "disk.img"
    img = open(path, "rb").read()
    ext4, btrfs = partitions(img)[:2]
    print(f"[+] ext4  : {len(ext4)} octets")
    print(f"[+] btrfs : {len(btrfs)} octets (arbre leurre a 640 fichiers 'x')")

    payload = find_dir(ext4, "payload")
    logs = find_dir(ext4, "logs")
    files = sorted(dir_entries(ext4, read_inode(ext4, payload)))
    print(f"[+] /payload : {len(files)} fichiers")

    # --- leurre : le drapeau en clair dans les mtime de /logs
    decoy = bytes(
        ns(read_inode(ext4, ino), 0x88) & 0xFF
        for _n, ino in sorted(dir_entries(ext4, read_inode(ext4, logs)))
        if _n.startswith("entry_")
    )
    print(f"[!] leurre /logs (mtime ns) : {decoy.decode('latin1')}")

    # --- canal reel : atime_ns & 0xFF, index dans mtime_ns, marqueur 0xA5
    obs = [None] * N
    damaged = []
    for name, ino in files:
        idx_expected = int(name[1:3])          # f00.bin -> 0
        inode = read_inode(ext4, ino)
        sym = ns(inode, 0x8C) & 0xFF           # atime_extra
        idx = ns(inode, 0x88) & 0xFF           # mtime_extra
        mark = ns(inode, 0x84) & 0xFF          # ctime_extra
        if idx == idx_expected and mark == 0xA5:
            obs[idx_expected] = sym
        else:
            damaged.append(idx_expected)
    print(f"[+] symboles sains : {sum(x is not None for x in obs)} / 40")
    print(f"[+] inodes abimes  : {damaged}")

    # --- systeme lineaire sur GF(256)
    unknown = sorted(set(damaged) | set(range(40, 55)))
    pos = {p: k for k, p in enumerate(unknown)}
    m = len(unknown)
    rows = []
    for j in range(NSYM):
        row = [0] * m
        for p in unknown:
            row[pos[p]] = EXP[(j * (N - 1 - p)) % 255]
        rhs = 0
        for p in range(N):
            if p in pos or obs[p] is None or obs[p] == 0:
                continue
            rhs ^= mul(obs[p], EXP[(j * (N - 1 - p)) % 255])
        rows.append(row + [rhs])
    for p, val in ((1, ord("T")), (2, ord("L"))):   # format HTL{...
        row = [0] * m
        row[pos[p]] = 1
        rows.append(row + [val])

    n = len(rows)
    piv, where = 0, [-1] * m
    for c in range(m):
        sel = next((r for r in range(piv, n) if rows[r][c]), None)
        if sel is None:
            continue
        rows[piv], rows[sel] = rows[sel], rows[piv]
        f = inv(rows[piv][c])
        rows[piv] = [mul(v, f) for v in rows[piv]]
        for r in range(n):
            if r != piv and rows[r][c]:
                f = rows[r][c]
                rows[r] = [rows[r][k] ^ mul(f, rows[piv][k]) for k in range(m + 1)]
        where[c] = piv
        piv += 1
    if any(all(v == 0 for v in rows[r][:m]) and rows[r][m] for r in range(piv, n)):
        sys.exit("[-] systeme inconsistant : mauvais jeu d'erasures")
    free = [c for c in range(m) if where[c] < 0]
    print(f"[+] rang {piv}/{m}, variable(s) libre(s) : {len(free)}")

    def solve(vals):
        sol = [0] * m
        for c in free:
            sol[c] = vals[free.index(c)]
        for c in range(m):
            if where[c] >= 0:
                s = rows[where[c]][m]
                for k in range(m):
                    if k != c and rows[where[c]][k]:
                        s ^= mul(rows[where[c]][k], sol[k])
                sol[c] = s
        cw = [x or 0 for x in obs]          # obs a deja N entrees
        for p in unknown:
            cw[p] = sol[pos[p]]
        return cw

    candidates = []
    for v in range(256):
        cw = solve([v])
        msg = bytes(cw[:K])
        if all(32 <= b < 127 for b in msg):
            candidates.append((v, msg, cw))
    # un vrai drapeau : mots minuscules separes par des underscores
    import re
    word_re = re.compile(r"^[a-z]{2,}(_[a-z]{2,})*$")
    good = [c for c in candidates if word_re.match(c[1][4:-1].decode("ascii"))]
    print(f"[+] {len(candidates)} candidats imprimables, {len(good)} plausibles")
    if len(good) != 1:
        for v, msg, _ in candidates:
            print(f"    v={v:3d} {msg.decode()}")
        sys.exit("[-] selection ambigue")
    v, message, codeword = good[0]

    # --- verification independante avec reedsolo
    import reedsolo
    ref = bytes(reedsolo.RSCodec(NSYM).encode(message))
    assert ref == bytes(codeword), "le codeword ne re-encode pas"
    intact = [i for i in range(40) if obs[i] is not None]
    assert all(obs[i] == ref[i] for i in intact)
    print(f"[+] verification reedsolo OK ({len(intact)} symboles concordants)")
    print(f"\nFLAG = {message.decode()}")


if __name__ == "__main__":
    main()
