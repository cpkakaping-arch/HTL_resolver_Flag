# Split Brain — writeup

**Flag :** `HTL{desync_splits_the_brain}`
**Catégorie :** web / HTTP request smuggling
**Fichiers :** [solve.py](../splitbrain/solve.py), `proxy/main.go`, `backend/backend.py`

## Contexte

Deux composants :

- un **edge** (proxy Go) qui route vers un upstream keep-alive partagé et gère
  les sessions via `X-StreamFront-Session` ;
- un **origin** (Flask) qui sert `/`, `/health`, le login de l'agent console
  (`Set-Cookie: adminsession=...`) et `/internal/admin/export`.

L'edge et l'origin ne parsent pas les corps de la même façon : c'est la racine
du *request smuggling*.

## Vulnérabilité

- Avec `Expect: 100-continue`, l'edge **saute ses contrôles TE/CL** et lit
  `Content-Length` octets.
- L'origin, dès qu'il voit un `Transfer-Encoding`, **ignore le corps** et
  traite les octets restants comme la requête suivante sur la connexion
  keep-alive partagée.

On envoie donc une requête « conteneur » dont le corps est une requête interne.
L'edge la transmet en bloc ; l'origin consomme l'en-tête, ignore le corps, et
parse la requête interne comme la **requête suivante** — sur une connexion
partagée avec d'autres clients.

## Exploitation

1. **Désynchroniser** avec :

```http
GET /health HTTP/1.1
Host: front.local
X-StreamFront-Session: sess-...
Expect: 100-continue
Transfer-Encoding: identity
Content-Length: <len>
Connection: keep-alive

GET /?probe=1 HTTP/1.1
Host: front.local
Connection: keep-alive
```

2. La réponse suivante lue sur une **nouvelle** connexion de la même session
   appartient en réalité à la requête précédente : la file de réponses est
   décalée d'un cran. En bouclant des `GET /` on finit par lire la réponse du
   login de l'agent console, qui contient `Set-Cookie: adminsession=...`.

3. Réutiliser ce cookie dans une requête interne smuggled :

```http
GET /internal/admin/export HTTP/1.1
Host: admin.internal
Cookie: adminsession=<token>
Connection: keep-alive
```

4. Lire la réponse exportée : elle contient le flag.

## Pourquoi ça marche

Le désalignement des frontières de message entre deux parseurs crée une
« requête fantôme ». L'edge croit avoir envoyé une requête + un corps ; l'origin
voit deux requêtes. La seconde est attribuée au client suivant sur la connexion
partagée, ce qui permet de voler une session admin (réponse décalée) puis
d'émettre une requête interne authentifiée.

## Correction

- Un seul parseur de frontière de message, ou rejet strict des requêtes
  ambiguës (`TE` + `CL`, `TE` inconnu, `Expect` non géré).
- Ne jamais réutiliser une connexion upstream entre clients différents.
- Normaliser/valider `Transfer-Encoding` avant `Content-Length`, et refuser
  `Transfer-Encoding: identity` comme encodage de corps.

## Vérification

Le script capture `adminsession=...`, envoie l'export smuggled et affiche
`HTL{desync_splits_the_brain}`.
