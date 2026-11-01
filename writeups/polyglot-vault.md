# Polyglot Vault — writeup

**Flag :** `HTL{one_ciphertext_many_keys}`
**Catégorie :** crypto / AES-GCM / non-committing encryption
**Fichiers :** [solve.py](../polyglot-vault/solve.py), `app.py`, [gf128.py](../polyglot-vault/gf128.py)

## Contexte

Le coffre ouvre une session à partir d'un « ticket » :

```
nonce(12) || ciphertext(n blocs de 16) || tag(16)
```

Le serveur dérive une clé du mot de passe candidat (Argon2id, sel public) et
vérifie **uniquement le tag GCM**. Le budget est de 200 tentatives de login. Le
mot de passe est de la forme `mot-mot`, deux mots d'une grammaire publique
(≈ `len(words)^2` candidats, bien plus que 200).

## Vulnérabilité

AES-GCM n'est pas *key-committing* : un même couple (nonce, ciphertext, tag)
peut être valide sous plusieurs clés. Plus précisément, pour une clé `K` :

```
tag = GHASH_H(C) xor E_K(J0)     avec H = E_K(0)
```

GHASH est **linéaire en les blocs de C**. Un ciphertext de `n` blocs offre donc
`n·128` bits de liberté : pour `n` clés candidates, on peut résoudre un système
linéaire de `n` équations sur GF(2¹²⁸) pour trouver des blocs `C_i` tels que le
tag vaille la même valeur (0) sous **toutes** les clés à la fois.

## Exploitation

1. `GET /params` : sel, paramètres Argon2id, grammaire.
2. Dériver les clés de tous les candidats (une fois, coûteux mais hors ligne).
3. Par lots de 32 candidats :
   - construire `C` de 32 blocs avec `build_ticket(keys, nonce=0, tag=0)` :
     pour chaque clé `k`, l'équation est
     `T xor E_k(J0) xor L·H_k = Σ C_i·H_k^{n-i+2}` ;
   - élimination de Gauss sur GF(2¹²⁸) (inversion via `a^(2¹²⁸-2)`) ;
   - envoyer `nonce || C || tag` à `/login`. Un `accepted` signifie qu'au moins
     une des 32 clés du lot est la bonne.
4. Dichotomie sur le lot accepté (même technique avec des sous-ensembles) pour
   isoler le mot de passe.
5. `POST /unlock {"password": ...}`.

```python
rows.append([hp[n - i + 1] for i in range(n)])
...
blocks = [gf128.int_to_block(mat[i][n]) for i in range(n)]
```

## Pourquoi ça marche

Le tag ne dépend du chiffré que par une fonction linéaire (GHASH) et d'un terme
indépendant du chiffré (`E_K(J0)`). Avec autant de blocs de chiffré que de clés
visées, le système a une solution : le ticket « authentifie » simultanément
32 mots de passe. Un login teste donc 32 candidats au lieu d'un, et la
dichotomie transforme 200 logins en plusieurs milliers de tests.

## Correction

- Dériver la clé et **lier le mot de passe au chiffré** d'une manière non
  linéaire (par exemple chiffrer une constante connue sous la clé et l'inclure
  dans le tag, ou utiliser un KEM commitant).
- Limiter le nombre de blocs de chiffré acceptés, et surtout ne pas laisser le
  client choisir le ciphertext d'un ticket d'authentification.
- Un mot de passe ne doit pas être vérifiable par un tag sur un message
  arbitraire : utiliser un KDF avec vérificateur dédié (HMAC sur un sel fixe).

## Vérification

`POST /unlock` renvoie `HTL{one_ciphertext_many_keys}`.
