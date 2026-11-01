# Orphic Seal — writeup

**Flag :** `HTL{one_unhashed_commitment_breaks_the_proof}`
**Catégorie :** crypto / preuve à divulgation nulle / Fiat-Shamir
**Fichiers :** [solve.py](../orphic-seal/solve.py), `orproof.py`, `app.py`

## Contexte

Le service délivre un badge après une preuve de connaissance du logarithme
discret de **l'une** des clés publiques d'émetteur `Y_1..Y_N`. C'est une
composition OR de Schnorr (Cramer–Damgård–Schoenmakers), rendue non interactive
par Fiat–Shamir :

- le prouveur envoie `c[]` et `s[]` ;
- le vérificateur reconstruit `R_i = G^{s_i} · Y_i^{-c_i}` ;
- il recalcule `H(domain, Y_i, R_i)` et accepte si `Σ c_i == H`.

## Vulnérabilité

Deux fonctions de transcript existent :

```python
def enroll_challenge(domain, ys, rs):
    ...
    for i in range(n - 1):        # <-- le dernier engagement est oublié
        h.update(_field(encode(rs[i])))
```

`enroll_challenge()` n'incorpore pas `R_{n-1}` dans le hash. Or `c_{n-1}` est
précisément la valeur que l'on ajuste pour que la somme des défis égale le défi
global. Normalement, changer `c_{n-1}` change `R_{n-1}`, donc le hash, donc le
défi : c'est ce qui rend la preuve sound. Ici, le lien est cassé.

Autrement dit, la dernière clause OR n'est contrainte par rien : on peut la
« prouver » sans connaître de témoin.

## Exploitation

1. Récupérer `p, q, g` et les `Y_i` sur `/params`.
2. Choisir `c_i, s_i` aléatoires pour toutes les clauses.
3. Calculer les engagements `R_i = g^{s_i} · Y_i^{-c_i}`.
4. Calculer le défi attendu avec le transcript **buggé** (qui omet `R_{n-1}`).
5. Fixer `c_{n-1} = H_transcript - Σ_{i<n-1} c_i (mod q)`.
6. Envoyer `{c, s}` à `/enroll`, récupérer le credential, puis `/mint`.

Le script fait exactement cela :

```python
for i in range(n - 1):          # même boucle que le vérificateur
    h.update(field(encode(rs[i])))
expected = int.from_bytes(h.digest(), "big") % Q
c[n - 1] = (expected - sum(c[:n - 1])) % Q
```

## Pourquoi ça marche

Fiat–Shamir ne rend la preuve non interactive et sound que si **tous** les
engagements sont hachés. Un engagement omis laisse un degré de liberté : le
prouveur choisit `s_{n-1}` sans witness, puis compense avec `c_{n-1}`. Le
vérificateur recalcule `R_{n-1}` à partir de `(c_{n-1}, s_{n-1})` mais ne s'en
sert pas dans le hash, donc la vérification passe.

## Correction

Hacher l'intégralité des engagements (`for i in range(n)`), avec un domaine et un
encodage de longueur, et utiliser la même fonction pour l'enrôlement et la
révocation. Ne jamais laisser une valeur ajustable hors du transcript.

## Vérification

`/enroll` renvoie `200` avec un credential, `/mint` renvoie le flag
`HTL{one_unhashed_commitment_breaks_the_proof}`.
