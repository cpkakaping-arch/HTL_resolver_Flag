# Lacquerware — writeup

**Flag :** `HTL{leakless_tangerine_on_2_39}`
**Catégorie :** pwn / heap / OOB read
**Fichiers :** [exploit.py](../lacquerware/exploit.py), `store.c`, `PROTOCOL.md`

## Contexte

`lacquerware` est un magasin de notes journalisé. Le protocole binaire
(`LqW1` + opcode) gère des records avec des handles `(slot << 32) | generation` :

- `CREATE cap label data` : alloue un buffer de `max(cap, data_len)` ;
- `UPDATE handle data` : écrit en place si `data_len ≤ capacité`, sinon stage ;
- `COMPACT` : migre les données stagées et **adopte la nouvelle capacité** ;
- `READ` : renvoie `len` octets du buffer.

## Vulnérabilité

`UPDATE` d'une donnée plus grande que la capacité stage le payload et marque le
record (`len = dlen`, `grew = 1`). À la compaction, `op_compact()` fait :

```c
size_t *stitch = (size_t *)(n->buf + n->cap);
*stitch = n->len;          /* écrit 8 octets juste après le buffer */
n->cap = n->len;           /* adopte la nouvelle capacité */
memcpy(n->buf, n->pending, n->plen);   /* copie plen > ancienne cap */
```

La copie déborde donc de `len - cap` octets sur le descripteur du record
suivant, qui contient `len`, `cap` et `buf`.

`READ` fait ensuite confiance à ces champs : un `cap` forgé à `0x8000` donne une
lecture hors bornes de 32 Kio dans le tas.

## Exploitation

1. Allouer trois records adjacents :
   - `B0` avec `cap = 0x58` (chunk de 0x60) ;
   - `B1` avec `cap = 0x18` (chunk de 0x20) ;
   - `N2` (la victime) avec `cap = 0x18`.
   Libérer un quatrième record pour laisser une clé tcache.
2. `UPDATE(B0, payload_0xF8)` : le payload est stagé (`0xF8 > 0x58`).
3. `COMPACT` : la copie déborde de `0xA0` octets sur `N2` et forge son
   descripteur : `gen=1`, `live=1`, `len=0x8000`, `cap=0x8000`, `grew=0`, en
   conservant les tailles de chunks (`0x61`, `0x21`, `0x61`) pour que
   l'allocateur reste cohérent.
4. `READ(N2)` : 32 Kio du tas, dont un pointeur de heap (champ `buf` d'un
   record voisin). On en déduit la base de page du heap.
5. Rejouer l'overflow avec `N2->buf = base_page(heap)` et `len/cap = 0x2000`,
   puis `READ(N2)` : la page contient `g_flag`, première allocation du heap.

```python
base = min(ptrs) & ~0xFFF
... build_stage2(base) ...
dump = c.read(h2)
```

## Pourquoi ça marche

- La capacité « adoptée » n'est appliquée qu'à la compaction, alors que l'écrite
  se fait avant : c'est un décalage entre la taille vérifiée et la taille
  utilisée.
- Les descripteurs sont adjacents aux buffers, sans séparation ni cookie.
- `READ` ne revalide pas `len ≤ cap` ni `buf` par rapport à l'allocation.

## Correction

- Refuser `UPDATE` si `data_len > cap` (ou réallouer immédiatement).
- Vérifier `len <= cap` et `buf` à la lecture.
- Séparer métadonnées et données (slab dédié), et ajouter des guard pages.

## Vérification

L'exploit relancé sur `pwn:30004` retourne
`HTL{leakless_tangerine_on_2_39}`.
