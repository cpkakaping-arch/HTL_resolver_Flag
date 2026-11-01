# Slacktide — writeup

**Flag :** `HTL{erasure_coded_in_the_slack}`
**Catégorie :** forensics / ext4 metadata / Reed-Solomon
**Fichiers :** `WRITEUP.md` (version longue), [solve.py](../slacktide/solve.py), `disk.img`

## Contexte

Une image disque MBR avec deux partitions :

| Partition | FS | Contenu |
|---|---|---|
| p1 (32 Mio) | ext4 | `/payload` (f00–f39), `/logs` (30 fichiers), `/etc` |
| p2 (128 Mio) | btrfs | leurre : 8 répertoires × 80 fichiers de 40 `x` |

Deux canaux textuels se présentent, et **les deux sont des leurres** :

- les nanosecondes des `mtime` de `/logs` épellent
  `HTL{nanoseconds_tell_no_tales}` ;
- les `atime` de `/payload` épellent un message corrompu
  (`HF\x04{Jrasu-e_coSed_zn_the_slack}`) : c'est le vrai canal, mais abîmé.

## Le canal réel

Chaque inode ext4 de `/payload` porte des champs `*_extra` non naturels :

| Champ | Offset | Contenu |
|---|---|---|
| `i_ctime_extra` | 0x84 | `aléatoire<<8 \| 0xA5` (marqueur « inode sain ») |
| `i_mtime_extra` | 0x88 | `aléatoire<<8 \| index` (0…39) |
| `i_atime_extra` | 0x8C | `aléatoire<<8 \| symbole` (octet 0 = symbole RS) |

Les nanosecondes se lisent `extra >> 2` (les 2 bits bas sont l'epoch ext4). Le
`mtime` donne l'index, donc l'ordre ; l'`atime` transporte le symbole. **12
inodes** ont perdu ces champs (marqueur ≠ 0xA5) : indices
`1, 2, 4, 9, 14, 18, 31, 32, 35, 36, 37, 39`. Ce sont exactement les octets
faux du message.

Il reste 28 symboles intacts sur 40 ; les indices 40–54 (queue de parité) ont
disparu avec les fichiers f40–f54.

## Reconstruction

`RSCodec(24)` sur GF(2⁸), 55 symboles, 24 de parité :

- 24 syndromes `S_j = Σ c_i α^{j(54-i)}` ;
- 27 inconnues (12 symboles abîmés + 15 de queue) ;
- 2 contraintes de format (`m[1]='T'`, `m[2]='L'`).

Le système est de rang 26 sur 27 inconnues : **1 degré de liberté**, 256
candidats. Huit sont imprimables, un seul est fait de mots minuscules séparés par
`_` :

```
HTL{erasure_coded_in_the_slack}
```

## Vérification

Le codeword reconstruit est ré-encodé par `reedsolo` ; les 28 symboles lisibles
concordent exactement et les 12 écarts sont précisément les 12 inodes marqués
abîmés. `python3 solve.py` rejoue l'extraction.

## Leçon

Les métadonnées (ici le « slack » des champs `extra`) sont un canal caché : un
`mtime`/`atime` anormalement précis n'est pas du bruit. Le leurre `mtime` des
logs et le leurre btrfs sont là pour consommer le temps de l'analyste.
