# Sondes serveur non authentifiées — huit contrôles, huit résultats corrects

**Date :** 31/10/2026 — **Cibles :** `0000112p` et `0000114p`, PRONOTE 2026.2.8.
**Méthode :** requêtes directes non authentifiées (`curl`), plus une vérification dans le navigateur
quand l'exécution de JavaScript était nécessaire. Aucune écriture, aucune donnée personnelle lue.
**Statut :** **aucune vulnérabilité**. Ce constat existe pour être joint au dossier : il documente
les axes écartés, et évite qu'ils soient rejoués.

---

## 1. Service en HTTP clair

```
GET http://0000112p.index-education.net/pronote/   → timeout (aucun écouteur sur le port 80)
GET http://0000114p.index-education.net/pronote/   → timeout
```

Le port 80 ne répond pas : la page de connexion n'est **jamais** servie en clair, donc pas de
détournement du formulaire par un attaquant sur le réseau. `Strict-Transport-Security:
max-age=31536000; includeSubDomains` est envoyé sur toutes les réponses HTTPS observées.
*Point mineur, non retenu comme constat :* l'en-tête HSTS n'inclut pas `preload`.

## 2. Versions de TLS

| Client | Résultat |
|---|---|
| `-tls1` | `New, (NONE), Cipher is (NONE)` — aucun cipher négocié, handshake refusé |
| `-tls1_1` | idem |
| `-tls1_2` | `ECDHE-RSA-AES256-GCM-SHA384` |

TLS 1.0 et 1.1 sont **refusés** ; seule la 1.2 (et probablement 1.3) est acceptée, avec une suite
ECDHE/AES-256-GCM. Certificat : `*.index-education.net`, émis par Actalis Domain Validation Server
CA G3, valide du 12/03/2026 au 30/12/2026. Aucun constat.

## 3. Réflexion des paramètres de la page de connexion

```
GET /pronote/eleve.html?login=<img src=x onerror=window.__htlx=1>
GET /pronote/parent.html?login=<b>HTL123</b>
GET /pronote/eleve.html?url=https://example.org/pwn
```

En `curl`, aucune occurrence de la charge utile dans le HTML. Surtout, la vérification a été
**refaite dans le navigateur** (le HTML initial fait 2 258 octets et ne contient que le formulaire,
tout le reste étant construit en JavaScript) : après exécution, `document.documentElement.innerHTML`
ne contient pas `onerror`, aucune `<img src="x">` n'existe dans le DOM et le drapeau `window.__htlx`
reste à 0. Les deux `<input>` présents ont une valeur vide.

Les paramètres `login` et `url` sont donc **ignorés** par cette version : pas de XSS réfléchie
pré-authentification, pas de redirection ouverte par ce biais.

## 4. Détournement d'en-tête `Host`

Test refait en **HTTP/1.1** (en HTTP/2, `curl -H Host:` est ignoré au profit de `:authority` — un
premier test en h2 aurait produit un faux négatif), sur `/pronote/`, `/pronote/eleve.html` et
`/pronote/mobile.eleve.html`, avec `Host: evil.example`, puis `X-Forwarded-Host: evil.example` et
`X-Forwarded-Proto: http`.

Résultat constant : **200**, aucun en-tête `Location`, **zéro** occurrence de `evil.example` dans le
corps. L'application ne construit aucune URL absolue à partir de l'hôte reçu.

À noter sans en faire une vulnérabilité : le serveur répond **200 à un `Host` étranger** au lieu de
le rejeter (liaison IIS générique). Sans reflet, sans cookie et sans cache partagé, cet
en-tête n'ouvre ni empoisonnement de cache ni fixation de domaine.

## 5. Méthodes HTTP

| Méthode | Réponse |
|---|---|
| `TRACE` | `501 Unimplemented` |
| `OPTIONS` | `501 Unimplemented` |
| `PUT` (sans corps) | `411 Length Required`, puis `404` avec `Content-Length: 0` |
| `DELETE` | connexion coupée par le serveur (réponse vide) |

Aucune méthode d'écriture n'est acceptée : la sonde `PUT` de **longueur nulle** — la moins intrusive
possible, choisie pour ne rien créer si le serveur était permissif — renvoie la page d'erreur
applicative en 404. Pas de WebDAV, pas de dépôt anonyme.

## 6. Listage de répertoires

```
GET /pronote/FichiersExternes/   → 404
GET /pronote/Fichiers/           → 404
GET /pronote/Documents/          → 404
GET /pronote/Photos/             → 404
GET /pronote/FichiersExternes    → 404
```

Les quatre réponses sont la page d'erreur PRONOTE (2 871 octets), pas un listage IIS. Les fichiers
déposés ne sont donc pas énumérables par ce chemin ; l'accès reste conditionné au blob chiffré et à
la référence signée côté serveur (cf. [08](08-fichiers-deposes.md)).

## 7. Verbosité des erreurs de l'API

```
POST /pronote/appelfonction/3/1/1   {"                → HTTP 500, corps vide (0 octet)
POST …                              {"session":"x"…}  → HTTP 200  {"Erreur":{"G":8,"Titre":"La page a expiré ! (1)"}}
POST …                              null               → HTTP 500, corps vide
POST …                              JSON valide, nonce nul → G:8 (page expirée)
```

Aucune trace d'exécution, aucun chemin interne, aucune version de framework, aucune chaîne de
connexion : le corps des réponses 500 est **vide** et les erreurs applicatives sont des codes
génériques. *Remarque de robustesse, pas de sécurité :* un JSON syntaxiquement invalide produit un
500 plutôt qu'un 400 — sans conséquence observable.

## 8. Support du jeton de session

Sur un onglet authentifié de `0000114p` :

- `document.cookie` : **vide** ;
- `sessionStorage` : **vide** ;
- `localStorage` : une seule clé, `etatAffichageCookiesInfo_0` (préférence d'interface) ;
- `location.href` : aucun paramètre `sessionid`, `token` ou `jeton` ;
- aucune ressource tierce chargée (5 requêtes, toutes vers l'origine).

Le jeton ne transite donc **ni par l'URL, ni par un stockage lisible en JavaScript** : pas de fuite
par `Referer`, par l'historique du navigateur ou par un script de l'origine. C'est cohérent avec le
nonce à rotation décrit dans [16](16-appairage-mobile-flux-reel.md) §5, et cela **écarte** l'hypothèse
d'un jeton en clair dans `localStorage` formulée dans [15](15-appairage-mobile-code4.md).

## 9. Portée de ce constat

Ces huit contrôles ne prouvent pas l'absence de faille : ils excluent huit classes précises sur la
surface **non authentifiée**. L'axe qui reste ouvert est inchangé et connu : le service des
**ressources pédagogiques** (`.html` servi en `text/html` sans `Content-Disposition`), qui exige un
dépôt authentifié — voir [08](08-fichiers-deposes.md) et
[21](21-ecritures-autorisees-blocages.md).

Aucun de ces tests n'a modifié d'état, créé de fichier ni lu de donnée personnelle.
