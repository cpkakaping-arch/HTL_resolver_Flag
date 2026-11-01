# Sealskin — writeup

**Flag :** `HTL{the_verifier_was_wrong_about_one_range}`
**Catégorie :** pwn / bytecode VM / vérificateur statique
**Fichiers :** [solve.py](../sealskin/solve.py), `vm.c`, `README.md`

## Contexte

Le service reçoit un programme de bytecode (instructions de 8 octets, sauts
avant uniquement), le **vérifie statiquement**, puis l'interprète avec un
scratch de 64 slots de 64 bits. L'interpréteur n'a **aucun contrôle de bornes**
sur `LD`/`ST` : toute la sûreté repose sur le vérificateur, qui maintient par
registre un domaine `(umin, umax, off)` où `off` est la plus grande valeur
prouvée lorsqu'un registre sert d'index.

## Vulnérabilité

À la jonction de deux branches, le vérificateur fusionne les états ainsi :

- `umin/umax` avec `max()` sur les bornes (union des plages de valeurs) ;
- `off` avec `min()` (intersection des bornes d'index).

C'est incohérent : si un chemin prouve `index ≤ 5` et l'autre permet une grande
valeur, le `off` fusionné reste `5` alors que la plage de valeurs, elle,
contient la grande valeur. Le vérificateur croit donc que l'index est petit sur
les deux chemins.

## Exploitation

Le programme construit dans [solve.py](../sealskin/solve.py) :

```text
r3 = 1
r1 = scratch[0]
r2 = 0
JEQ r1, r2 -> 6        # si scratch[0] == 0, chemin "petit"
r0 = 64                # sinon r0 = 64 (grand)
JMP 7
r0 = 5
ST r0, r3              # scratch[r0] = 1
HALT
```

- Le chemin « petit » prouve `r0 ≤ 5` ; l'autre met `r0 = 64`.
- À la fusion, `off` reste `5` : `ST r0, r3` est accepté.
- `scratch[0] = 1` (fourni dans l'init) force le fall-through : `r0 = 64`, donc
  `ST` écrit dans `scratch[64]`.

`scratch[64]` n'est pas un slot utilisateur : c'est le `handler_idx` utilisé par
`HALT` pour dispatcher vers `gates[handler_idx]`. En l'écrivant à `1`, `HALT`
appelle `gates[1]`, le handler « cadeau » qui imprime le flag.

## Pourquoi ça marche

Le vérificateur est *sound* seulement si le domaine abstrait est une
surreprésentation cohérente. Ici la fusion « min sur off, max sur umax » est une
sous-approximation de `off` : elle autorise un accès hors bornes. L'interpréteur
faisant confiance au vérificateur, l'écriture hors tableau est immédiate.

## Correction

Fusionner `off` avec `max()` (ou, mieux, invalider `off` dès qu'une des branches
ne le prouve pas), et ajouter un contrôle de bornes runtime en défense en
profondeur. Le scratch devrait aussi séparer les slots utilisateur du
`handler_idx`.

## Vérification

Le service répond `ACCEPT`, exécute le programme et imprime
`HTL{the_verifier_was_wrong_about_one_range}`.
