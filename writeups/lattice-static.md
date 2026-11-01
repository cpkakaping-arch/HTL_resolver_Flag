# Lattice Static — writeup

**Flag :** `HTL{the_fo_check_leaks_every_coefficient}`
**Catégorie :** crypto / lattice / KEM
**Fichiers :** [solve.py](../lattice-static/solve.py), `app.py`, `kem.py`

## Contexte

Le service publie une clé publique de type MLWE (`N = 128`, `K = 3`,
`Q = 3457`, module `q/4..3q/4`) et une « boîte » contenant le flag chiffré.
`POST /decap` renvoie simplement **succès ou échec** : c'est une confirmation de
déchiffrement (implicit rejection). Aucun message d'erreur détaillé n'est
renvoyé, mais l'oracle binaire suffit.

## Vulnérabilité

Le déchiffrement calcule `w = v - u · s` puis décode chaque coefficient en
`1` si `q/4 ≤ w < 3q/4`, sinon `0`. Le endpoint valide le tag du message
décodé et répond `200`/`422` : on peut donc tester si un coefficient donné de
`w` franchit la frontière d'arrondi.

En choisissant `u = e_j` (une seule ligne à 1) et `v` constant à `q/2`, on
obtient `w = v - s_j` (rotation près). En plaçant *un seul* coefficient de `v`
près de la frontière (`2593, 2592, 2591, 2590`), le bit décodé à cette position
dépend du coefficient correspondant de `s_j`. Les autres coefficients restent
dans la zone « 1 » et le tag passe, donc la réponse distingue les cas.

## Exploitation

1. `GET /pk` et `GET /flag_ct`.
2. Pour chaque ligne `j` et chaque position `p` :
   - construire `u` avec `u[j][0] = 1`, `v = [q/2] * N`, `v[p] = v_p` ;
   - pour `v_p ∈ {2593, 2592, 2591, 2590}`, envoyer `{"u","v","tag"}` à
     `/decap` ;
   - le motif de réponses (`1111`, `0111`, `0011`, `0001`, `0000`) donne
     `s[j][p] ∈ {2, 1, 0, -1, -2}` (le pattern `0000`/ambigu est traité comme
     erreur).
3. Reconstruire le message du flag : `w = v_ct - u_ct · s` (produit cyclique),
   puis `m = decode(w)` et vérifier `tag_of(m) == ct["tag"]`.
4. Dériver `key = SHA-256("lattice-static/key/v1" || m)`, vérifier le MAC
   HMAC-SHA256 de la boîte (`nonce || enc || mac`) et déchiffrer le flux
   `SHA-256("lattice-static/stream/v1" || key || nonce || counter)`.

Coût : `4 · N · K = 1536` requêtes, avec backoff sur `429`.

## Pourquoi ça marche

Le décodage est une fonction en escalier : la frontière `q/4` (et `3q/4`)
transforme une variation infinitésimale de `v` en bascule de bit. Le endpoint
transforme cette bascule en bit de réponse (accept/reject). C'est une fuite
d'information par oracle de confirmation de plaintext, coefficient par
coefficient : `s` est entièrement récupérable.

## Correction

- Ne pas exposer un oracle binaire par requête (rate-limit fort, ou réponse
  constante).
- Utiliser un KEM dont l'échec est indiscernable (rejet implicite mais sans
  variation observable côté attaquant) et, surtout, ne pas permettre des
  ciphertexts arbitraires à grande échelle.
- Ici la clé secrète est directement extractible : c'est un problème de
  conception de l'API, pas seulement de paramètres.

## Vérification

Le script affiche `flag ct tag matches recovered m: True`, `box mac ok: True`
et le flag `HTL{the_fo_check_leaks_every_coefficient}`.
