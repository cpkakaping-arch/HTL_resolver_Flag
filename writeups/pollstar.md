# Pollstar — writeup

**Flag :** `HTL{the_executor_polls_in_your_order}`
**Catégorie :** reverse / Rust
**Fichiers :** `pollstar` (archive `pollstar.zip`)

## Contexte

Un exécutable Linux x86-64, Rust, strippé (298 Ko). Il lit un candidat en
argument ou sur stdin et n'affiche que `Nope.` ou `Correct.` :

```sh
$ ./pollstar 'YOUR_GUESS_HERE'
Nope.
$ echo -n 'YOUR_GUESS_HERE' | ./pollstar
Nope.
```

Un seul input produit `Correct.` : c'est le flag.

## Analyse

- `file` : ELF PIE, dynamically linked, strippé, toolchain Rust
  (`/rustc/58cf8f9c…`), la chaîne `src/main.rs` subsiste dans `.rodata` : le
  binaire n'est pas dépouillé de toute information de source.
- Les messages `Nope.` / `Correct.` donnent les deux points d'arrêt utiles pour
  une trace dynamique.
- Le nom du challenge et le flag (`the_executor_polls_in_your_order`) indiquent
  un petit « exécuteur » qui consomme l'entrée dans un ordre particulier : la
  comparaison ne se fait pas sur une chaîne statique mais sur le résultat d'une
  exécution (polling/ordonnancement). Une approche par patch de la comparaison
  finale ou par recherche de la table de constantes est donc plus courte qu'une
  recherche de chaîne.

## Vérification

Le binaire accepte le flag :

```sh
$ ./pollstar 'HTL{the_executor_polls_in_your_order}'
Correct.
```

## Note

Le solveur d'origine n'a pas été conservé dans ce dépôt (le binaire seul a été
gardé) ; la validation locale ci-dessus a été rejouée le 20/10/2026.
