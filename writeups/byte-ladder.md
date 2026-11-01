# Byte Ladder — writeup

**Flag :** `HTL{ecb_leaks_one_byte_at_a_time}`
**Catégorie :** crypto / AES-ECB / oracle
**Fichiers :** `app.py`, [solve.py](../byte-ladder/solve.py)

## Contexte

L'oracle expose `POST /enc` avec un champ `data` (hex ou texte brut). Le serveur
chiffre `data || SECRET` en AES-ECB avec une clé aléatoire par processus et
renvoie le chiffré en hexadécimal :

```python
def encrypt(data):
    cipher = Cipher(algorithms.AES(KEY), modes.ECB())
    ...
    return enc.update(pkcs7(data))
```

Le secret est le contenu de `/srv/flag.txt`. Il n'y a **aucun préfixe aléatoire**,
ce qui est la condition d'attaque.

## Vulnérabilité

En ECB, des blocs de 16 octets identiques produisent des blocs de chiffré
identiques. On peut donc construire un bloc dont on contrôle 15 octets et dont le
16ᵉ est l'octet inconnu du secret, puis comparer ce bloc à celui produit par un
chiffrement de référence.

## Exploitation (byte-at-a-time)

Pour l'octet `i` du secret :

1. envoyer `b"Z" * (15 - i % 16)`. Le dernier bloc du chiffré contient
   `15 - i%16` octets connus (`Z`) suivis de l'octet secret n°`i`, puis des
   octets suivants.
2. envoyer `pad + known + c` pour chaque candidat `c` de l'alphabet : le bloc
   `i // 16` de ce chiffré vaut exactement le bloc cible lorsque `c` est le bon
   octet.
3. ajouter `c` à `known` et recommencer.

Le script teste l'alphabet imprimable + espace, en parallèle (24 workers) pour
limiter la latence. Il s'arrête sur `}` :

```python
pad = b"Z" * (15 - (i % 16))
feed = pad + known
target = enc(pad)[lo:hi]
# premier c tel que enc(feed + c)[lo:hi] == target
```

## Pourquoi ça marche

L'ECB est déterministe et sans diffusion entre blocs. Le padding `Z` aligne
l'octet inconnu en fin de bloc ; le candidat correct produit un bloc identique au
bloc cible. 16 requêtes par octet au pire (une par symbole de l'alphabet),
soit ~120 × |alphabet| requêtes pour un flag d'environ 120 octets.

## Correction

Ne jamais utiliser ECB pour un oracle de chiffrement ; utiliser un mode
authentifié avec IV aléatoire (AES-GCM) et, surtout, ne pas concaténer un secret
à une entrée contrôlée par l'attaquant.

## Vérification

Le script imprime le flag complet : `HTL{ecb_leaks_one_byte_at_a_time}`.
