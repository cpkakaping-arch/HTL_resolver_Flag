# Archivist — writeup

**Flag :** `HTL{l3g4cy_l0c4t0rs_0utl1v3d_th3_p0l1cy}`
**Catégorie :** web / path traversal / SSRF-like locator
**Fichiers :** [solve.py](../archivist/solve.py)

## Contexte

Le service expose une API de références :

```http
POST /api/references   {"ref": "<locator>"}
GET  /api/references/<id>/raw
```

Un *locator* a la forme `classe:chemin`. La classe choisit le backend de
récupération (corpus local, worker de préservation, etc.) ; le chemin est résolu
par ce backend. Le validateur vérifie la classe et normalise le chemin, mais le
worker, lui, concatène le chemin à sa racine sans revalider.

## Vulnérabilité

- La liste des classes autorisées est trop permissive : `arc` (corpus) accepte
  aussi les chemins « legacy » encodés.
- L'encodage `+` → `/` et `__` → `..` est décodé **après** la validation, par le
  worker. La chaîne validée ne contient donc ni `/` ni `..`, mais le chemin
  effectif, lui, remonte l'arborescence.

Résultat : lecture arbitraire de fichiers accessibles au worker.

## Exploitation

1. Lire le code du worker et sa configuration, deux niveaux au-dessus de la
   racine du corpus :

```text
arc:__+__+proc+self+cwd+worker.py
arc:__+__+etc+archivist+worker.conf
```

Le second fichier donne `preservation_class = pv66d45990` et l'endpoint du
coffre de préservation.

2. Lister le coffre via la classe de préservation :

```text
pv66d45990:
```

Le listing (URL de répertoire) montre `pending/queue.txt`, qui nomme les
classes de rétention scellées.

3. Lire le fichier de divulgation de l'incident 7731 :

```text
pv66d45990:sealed/RC-7731-JC86G0/flag.txt
```

`GET /api/references/<id>/raw` renvoie son contenu.

## Pourquoi ça marche

La validation et l'utilisation ne portent pas sur la même représentation : le
validateur voit un identifiant opaque (pas de séparateurs, pas de `..`), le
worker décode puis résout. C'est un TOCTOU de normalisation, classique des
« locators » hérités. L'allow-list de classes ne protège pas si une classe
autorisée sait sortir de sa racine.

## Correction

- Décoder et normaliser **avant** validation, puis valider le chemin canonique
  (résolution réelle, `realpath`, confinement à la racine).
- Refuser `..`, les séparateurs alternatifs et tout encodage maison.
- Supprimer les classes legacy ou les isoler dans un sandbox sans accès au
  système de fichiers de l'hôte.

## Vérification

Le script imprime le flag `HTL{l3g4cy_l0c4t0rs_0utl1v3d_th3_p0l1cy}` depuis
`sealed/RC-7731-JC86G0/flag.txt`.
