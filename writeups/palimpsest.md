# Palimpsest — writeup

**Flag :** `HTL{nested_vms_all_the_way_down}`
**Catégorie :** reverse / VM / anti-debug
**Fichiers :** `palimpsest` (archive `palimpsest.zip`)

## Contexte

Un binaire Linux x86-64, PIE, strippé, de 14 Ko seulement. Il lit un candidat en
argument ou sur stdin et répond `Nope.` ou `Correct.` :

```sh
$ ./palimpsest 'YOUR_GUESS_HERE'
Nope.
```

## Analyse statique (éléments vérifiés)

Le binaire est petit, ce qui permet de le lire entièrement :

- **Anti-debug** : `ptrace(PTRACE_TRACEME, 0, 0, 0)` et lecture de
  `/proc/self/status` (`TracerPid:`). Si un traceur est détecté, le programme
  part sur le chemin `Nope.` — il faut donc patcher ou contourner avant de
  tracer.
- **Génération de code** : un LCG (constantes
  `0x9e3779b97f4a7c15`, `0x5851f42d4c957f2d`, `0x14057b7ef767814f`) remplit une
  zone de travail, puis le binaire construit **20 blocs de 19 octets** à partir
  d'une table de 20 entrées de 4 octets. Chaque bloc ressemble à un petit
  programme avec ses propres pseudo-opcodes (`0xa1`, `0xb2`, `0xc3`, …).
- **Flux chiffré** : la zone générée est XORée avec un flux pseudo-aléatoire
  (même LCG), ce qui masque la logique de comparaison.
- **Interpréteur** : une boucle de dispatch interprète ces blocs ; c'est le
  « VM » du titre. Les blocs s'enchaînent (d'où *nested VMs all the way down*).

Autrement dit, l'entrée n'est pas comparée à une chaîne : elle est consommée par
une pile de micro-interpréteurs générés à l'exécution. La stratégie gagnante est
de dumper la zone de travail **après** le déchiffrement (breakpoint après la
boucle XOR, avant le dispatch), puis de reconstruire les 20 blocs et de simuler
l'exécution pour retrouver la contrainte sur les octets du flag.

## Vérification

```sh
$ ./palimpsest 'HTL{nested_vms_all_the_way_down}'
Correct.
```

## Note

Le solveur d'origine n'a pas été conservé dans ce dépôt ; la validation locale
ci-dessus a été rejouée le 20/10/2026. Les éléments d'analyse listés sont ceux
observés dans le désassemblage (offsets `0x10c0`–`0x1d6c`).
