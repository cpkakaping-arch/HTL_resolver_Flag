# Seam Split — writeup

**Flag :** `HTL{interior_bits_factor_together}`
**Catégorie :** crypto / RSA / LLL / implicit factorization
**Fichiers :** [keys.json](../seam-split/keys.json), [solve.py](../seam-split/solve.py), `app.py`

## Contexte

Huit moduli RSA `N_0..N_7` et une clé publique `e = 65537`. L'index 2 porte le
flag. Le vérificateur ne détient aucune clé privée : il faut lui fournir un
facteur non trivial de `N_2`, il termine alors le déchiffrement.

Le firmware a réutilisé **un même bloc de bits `H` en tête de chaque premier**
« seam », mais chaque premier a un nombre différent de bits aléatoires en
dessous. Les premiers (et donc les moduli) n'ont pas tous la même taille :

```
bits(N) = 1019, 1027, 1014, 1011, 1016, 1016, 1014, 1028
```

Les facteurs retrouvés sont des premiers de **400 bits**, les cofacteurs de
615–628 bits : les moduli sont déséquilibrés, et seuls les petits premiers
portent le seam.

## Vulnérabilité

C'est une instance d'*implicit factorization* (IFP) : des moduli distincts dont
les premiers partagent des bits de poids fort. La difficulté est que les
premiers n'ont pas la même longueur, donc le bloc partagé n'est pas à la même
position dans chaque modulus.

La normalisation est la clé : en décalant chaque modulus de
`max(bits) - bits(N_i)` bits, tous les premiers décalés retrouvent la même
longueur et le même préfixe `H` :

```
p_i = H·2^{o_i} + l_i        (l_i < 2^{o_i})
N_i' = N_i << (D - bits(N_i))
p_i' = H·2^{o_min+D} + l_i·2^{D-o_i}   -> même préfixe H
```

On retombe alors sur le modèle classique « premiers partageant leurs `t` bits
de poids fort », avec `t` inconnu mais balayable.

## Exploitation

Pour chaque `t` testé, on construit le treillis `k×k` (k = 8) :

```
[ 2^(n-t)   N_1'   N_2'  ...  N_{k-1}' ]
[    0      -N_0'    0   ...     0     ]
[    0        0    -N_0' ...     0     ]
[                ...                   ]
```

Une combinaison entière avec les coefficients `(q_0, q_1, ..., q_{k-1})` donne
un vecteur dont la coordonnée `i` vaut `q_0·q_i·(p_i' - p_0')`, petite lorsque
les préfixes coïncident. Après LLL, on lit chaque coordonnée `v[i]` et on calcule
`gcd(|v[i]|, N_i)` : un facteur non trivial apparaît.

Le balayage par pas de 4 trouve le premier succès à `t = 460`, avec les huit
gcd non triviaux simultanément.

```python
scaled = [n << (top - b) for n, b in zip(moduli, bits)]
for t in range(64, n // 2 + 1, 4):
    basis[0, 0] = 1 << (n - t)
    ...
    LLL.reduction(basis)
    found = [gcd(abs(vec[i]), moduli[i]) for i in range(k)]
```

Il ne reste qu'à déchiffrer `N_2` :

```python
phi = (p - 1) * (q - 1)
m = pow(c, pow(e, -1, phi), p * q)
```

puis poster le facteur sur `/factor`.

## Pourquoi ça marche

Les moduli sont déséquilibrés (`p` = 400 bits, `q` ≈ 615 bits), ce qui rend la
condition de l'IFP beaucoup plus favorable que pour des premiers équilibrés : le
terme croisé `q_0·q_i·δ_i` reste petit devant le déterminant du treillis. Le
décalage préalable est indispensable : sans lui, les préfixes ne sont pas
alignés et le gcd reste trivial.

## Correction

Ne jamais dériver plusieurs clés d'un même bloc d'entropie. Ici, un seul bloc de
460 bits réutilisé suffit à casser huit clés, malgré des offsets différents.

## Vérification

```text
$ python3 solve.py --remote
factor      : 400-bit
cofactor    : 615-bit
check       : True
plaintext   : HTL{interior_bits_factor_together}
verifier    : HTL{interior_bits_factor_together}
```

Les deux voies (déchiffrement local et vérificateur HTTP) donnent le même flag.
