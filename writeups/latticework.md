# Latticework — writeup

**Flag :** `HTL{the_fabric_remembers_the_flag}`
**Catégorie :** hardware / FPGA / bitstream / SMT
**Fichiers :** `WRITEUP.md` (version longue), [netlist_z3.py](../latticework/netlist_z3.py), [solve_official.py](../latticework/solve_official.py), `latticework.bin`

## Contexte

`latticework.bin` est un bitstream iCE40. L'oracle (`reven:31001`) attend un
flux de 1360 cycles et répond `valid 1` si le design l'accepte. Le flag est
encodé dans ce que le design compare.

## 1. Bitstream → netlist

```sh
iceunpack latticework.bin > latticework.asc
icebox_vlog latticework.asc > lat_sim.v
```

Le design est un validateur bit-sériel : 39 bascules, une BRAM 256×16 lue en
registre (`RE = n28`), et `valid = !n70 & (n69 == n15 ^ din)`. Une comparaison
toutes les 5 horloges, 1356 cycles pour 272 bits utiles (34 octets).

## 2. Le piège : l'ordre des mots de la BRAM

`icebox_vlog` expose les `INIT_0..F`. Le modèle Yosys
(`techlibs/ice40/cells_sim.v`) les charge ainsi :

```
memory[16*k + i] = INIT_k[16*i +: 16]
```

c'est-à-dire **mot de poids faible d'abord** dans chaque constante. Un premier
simulateur lisait `INIT_k` de gauche à droite : tous les mots de la ROM étaient
décalés, z3 trouvait un flux valide pour ce modèle… que l'oracle rejetait.

Avec le bon ordre, la ROM logique est :

```
944f c719 6336 8fbd 0b9e 3165 f888 a685 0ac2 be7a 7b4a 5340 a072 d704 a2c9 3d8a fca5
```

On retrouve exactement les 17 mots chargés par le binaire oracle à `0x40c0`
(`9179 92a7 … 792a` + `ecb9`) via la permutation `j -> reverse4(j)`
(l'entrelacement physique iCE40) : la correspondance est vérifiée, pas supposée.

## 3. Inversion

[netlist_z3.py](../latticework/netlist_z3.py) modélise le netlist avec une
lecture BRAM synchrone (un cycle de latence).
[solve_official.py](../latticework/solve_official.py) injecte la ROM correcte et
demande à z3 un flux de 1360 cycles qui met `valid` à 1 :

```text
$ python3 solve_official.py 1360
result sat
$ python3 oracle_test.py stream_official.txt reven.ctf.yogosha.com 31001
last valid: valid 1
```

Les bits utiles sont `stream[0::5]` (272 bits). Lus par octets **bit de poids
faible d'abord** (`rev8` de chaque octet), ils donnent :

```
HTL{the_fabric_remembers_the_flag}
```

## Vérification

Le flux accepté allume `valid 1` sur l'oracle local **et** sur
`reven.ctf.yogosha.com:31001`.

## Leçon

Un bitstream n'est pas une boîte noire : `iceunpack` + `icebox_vlog` donnent un
netlist simulable. Le vrai piège ici n'est pas la logique mais l'**endianness des
`INIT_*`**, qui fait diverger le modèle de simulation du silicium — d'où
l'importance de confronter le modèle à un oracle réel avant de conclure.
