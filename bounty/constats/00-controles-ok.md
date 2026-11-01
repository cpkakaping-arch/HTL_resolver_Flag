# Contrôles testés sans succès — ne pas re-tester

Journal des vérifications effectuées sur `0000112p` et `0000114p` (résultats identiques sauf
mention). Objectif : éviter de refaire le travail et garder une trace des points solides.

## Authentification

| Test | Résultat |
|---|---|
| Mot de passe transmis en clair | **Non** — flux challenge/réponse : `Identification` envoie l'identifiant, `Authentification` envoie un `challenge` de 96 hex ; le mot de passe n'apparaît dans aucune requête |
| Message d'erreur différenciant identifiant inconnu / mauvais mot de passe | **Non** — message générique « Votre identifiant ou votre mot de passe est incorrect » |
| Jeton anti-CSRF `no` sur `appelfonction` | **Validé** — jeton nul ⇒ `{"Erreur":{"G":14,"Titre":"La page a expiré ! (7)"}}` |
| Cookie de session HTTP | **`document.cookie` vide** — session côté SPA (id numérique dans l'URL, `localStorage._idNavIndex_`). ⚠️ **Correction du 29/10** : cela ne prouve pas l'absence de cookie **HttpOnly**, invisible depuis JS. Un état persistant de reconnexion existe (voir [18](18-reconnexion-pin-seul-facteur.md)) et son support n'est pas identifié. Ne pas conclure « aucun cookie ». |
| JWT / jeton porteur | **Aucun** — pas de motif `eyJ…`, pas de `Bearer` dans les bundles publics |
| Base64 opaque | Seulement des images `data:` ; les identifiants techniques sont en hexadécimal |

## Configuration

| Test | Résultat |
|---|---|
| `TRACE` / `OPTIONS` | 501 (méthodes non autorisées) |
| `web.config`, `appsettings.json`, `.git/config` | 404 |
| Traversal `..`, `%2e%2e`, `..%5c` sur `images/` | 404 (normalisation IIS correcte) |
| `fichierurlpublique?param=` altéré d'un caractère | 404 générique, aucune erreur de déchiffrement (pas d'oracle) |
| `fichierurlpublique/<nom>` avec un `param` valide | **Le nom est ignoré** : `logo.png`, `xyz123.bin` et `images/favicon-32x32.png` renvoient le **même** JPEG (md5 identique). Le `param` désigne seul le fichier — bon modèle de capacité |
| `fichierurlpublique/../../pronote/eleve.html?param=<valide>` | **Identique octet pour octet** (md5 `8a03c3fd…`, 2258 o) à `GET /pronote/eleve.html` : la normalisation retombe sur la page publique, **pas de traversée** |
| Même `param` rejoué sur `0000114p` | 200, **même fichier** (md5 identique) : capacité non cloisonnée par établissement, sans impact car le fichier est public (logo) |
| Types MIME des fichiers publics | **Incohérent** : JPEG servi en `image/png`, avec `cache-control: private, max-age=31536000` (un an) |
| CORS | Aucun en-tête `Access-Control-Allow-Origin` même avec `Origin: https://exemple.invalid` |
| HTTP en clair (port 80) | Fermé — pas de downgrade possible |
| **SSRF** : fonctions prenant une URL (`SaisieURLPartenaire`, `SaisieURLPartenaireCDI`, `URLSignataire`, `GenerationURLRecherchePartenaire`) | **Pas de récupération serveur identifiée** : le client envoie une **référence** (signataire, portail) et le serveur renvoie une URL **déjà construite** (`urlSSO`, `urlRecherche`, `aJSON.url`). `TransformationFlux` n'est pas un fetch : c'est la compression/retraitement d'image **côté client** avant dépôt. Aucun paramètre « URL libre » n'a été trouvé dans les 284 fonctions. |
| HSTS | `max-age=31536000; includeSubDomains` |
| `X-Content-Type-Options` | `nosniff` présent |
| `Referrer-Policy` | `strict-origin-when-cross-origin` présent |
| TLS 1.0 / 1.1 | Refusés |
| TLS 1.2 | Accepté (`ECDHE-RSA-AES256-GCM-SHA384`) |
| TLS 1.3 | Non négocié (à durcir, sans impact pratique) |

## À faire quand les comptes de test seront disponibles

- Contrôle d'accès par ressource (IDOR) entre élève / parent / prof / AED / AESH.
- Cookie de session après connexion : `Secure`, `HttpOnly`, `SameSite`, rotation à la déconnexion.
- XSS stockée dans les champs libres, CSRF sur les actions d'écriture.
- Fuite d'identifiants entre responsables rattachés à la même ligne.
- Vérifier si le challenge d'authentification est réutilisable (rejeu) et sa durée de vie.

## Injection SQL — sonde bénigne (27/10)

Deux tentatives enchaînées sur une session fraîche de `0000112p` (espace élèves), sans contournement
et sans extraction :

| Tentative | `Identification` | `Authentification` | Réponse |
|---|---|---|---|
| Référence `htl-test-inexistant` | 200, 102 ms | 200, 40 ms | `{"Acces":1}` |
| Sonde `htl-test'` | 200, 199 ms | 200, 37 ms | `{"Acces":1}` |

Aucun message d'erreur SQL, aucun code HTTP différent, structure JSON identique. **Aucun indice
d'injection**, ce qui ne prouve pas l'absence : un test time-based ou booléen serait nécessaire, et
il n'a pas sa place sur une instance de production sans comptes de test. À noter qu'une requête sur
une session trop ancienne est rejetée avant tout traitement (`La page a expiré ! (1)`), donc toute
mesure doit se faire sur une page fraîchement chargée.

## Analyse statique des bundles (version 2026.2.7)

- Aucune requête SQL côté client : les échanges sont des actions JSON `appelfonction`.
- `eval` / `new Function` : uniquement du code de bibliothèque (expressions Lottie, wrapper webpack,
  forge), pas d'évaluation de données serveur.
- `innerHTML` : majoritairement de la construction DOM (identifiants, tailles). Un sink mérite un
test avec un compte enseignant : `getTextNodesDUneChaineHTML` affecte du HTML de questionnaire à
un `div` détaché (synthèse vocale), ce qui déclencherait un `onerror` d'image si le contenu n'est
pas assaini en amont.
- `localStorage` : `jetonConnexionAuto` (jeton de reconnexion, **pas** le mot de passe),
  `_idNavIndex_` (identifiant de navigateur, 96 hex), options d'interface.
- Aucune clé ou secret en dur dans les bundles ; le paramètre de `fichierurlpublique` n'est pas
  produit côté client (donc généré côté serveur, non forgeable sans secret).
- Handler `messageTokenSAV` : voir [03-postmessage-token-sav.md](03-postmessage-token-sav.md).

## Contrôles éprouvés le 27/10 (soirée) — résultats négatifs, ne pas re-tester

| Contrôle | Méthode fiable utilisée | Résultat |
|---|---|---|
| Rejeu d'un couple challenge/réponse capturé | Réécriture en vol de la requête `Authentification` (valeur de remplacement tracée) | **Refusé** (`Acces:1`) — la réponse est liée au challenge émis par le serveur |
| Substitution d'une référence de classe (professeur `0000114p`) | `ListeRessources` légitime réécrite (classe 4A → référence de 3C, classe de l'autre professeur) | **`G:20` « La page a expiré ! (11) » + session détruite** |
| Substitution d'une référence d'élève (espace Accompagnants) | idem (test du 27/10 après-midi, reproduit) | **Refusé, session détruite** |
| Signature d'objet : globalité | Comparaison des références de la **même classe 4B** vues par SIMON et par JOLYA | **Signatures différentes** → liées à l'utilisateur (non partageables) |
| `ListeEleves` depuis un compte AESH | Requête légitime (`Navigation`) réécrite en vol (`id` → `ListeEleves`), nonce valide | **« Vos droits sont insuffisants »**, session **conservée** |
| Fonction inexistante / droits sur une écriture | idem | Voir [10](10-verrouillage-authentification.md) et [11](11-controle-acces-114p-aesh-fichiers.md) |
| Limitation des tentatives | 4-5 échecs par identifiant | **Verrouillage présent** (~30 min, par identifiant, y compris identifiants inexistants) — voir R6 |
| Énumération de comptes | Comparaison identifiant réel / inexistant (refus et verrouillage) | **Aucune différence observable** |
| En-têtes des fichiers servis | Récupération directe de deux ressources (`.mp3`, `.jpg`) | `X-Content-Type-Options: nosniff` **présent** ; `Content-Disposition` **absent** sur les ressources (piste `.html`, voir [08](08-fichiers-deposes.md)) |

## Contrôles éprouvés le 30/10 — couche réseau (ne pas re-tester)

Détail et commandes : [20-passe-reseau-30-10.md](20-passe-reseau-30-10.md).

| Contrôle | Résultat |
|---|---|
| `robots.txt`, `sitemap.xml`, `.well-known/security.txt`, `.git/HEAD` sur les deux instances | **404 uniforme** (315 o) — rien d'exposé |
| Port 80 en clair | **connexion refusée** |
| `OPTIONS /pronote/` | **501** |
| TLS 1.0 et 1.1 (`SECLEVEL=0` côté client) | **refusés par le serveur** (`New, (NONE)`) ; 1.2 minimum, 1.3 disponible |
| HSTS | **présent**, `max-age=31536000; includeSubDomains` |
| Cookie avant authentification | **aucun** `Set-Cookie` |

Piège consigné : `openssl s_client -tls1` sans `-cipher DEFAULT@SECLEVEL=0` renvoie
`no protocols available` (**erreur du client**) et peut faire croire à une acceptation de TLS 1.0.

Rappel de méthode : tous les tests de contrôle d'accès ci-dessus utilisent la **réécriture en vol
d'une requête légitime** (le nonce reste valide), jamais l'injection directe — voir
[07-correction-methodologie.md](07-correction-methodologie.md).
