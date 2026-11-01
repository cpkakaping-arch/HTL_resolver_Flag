# Security Misconfiguration — constat consolidé (27/10/2026)

Méthode : requêtes ciblées et justifiées une par une (aucun balayage automatisé), sur les deux
instances du périmètre. Traces : [recon/misconfig-02.txt](../recon/misconfig-02.txt).

## 1. Une CSP prévue mais jamais envoyée (constat principal)

Les pages des **cinq espaces** portent des attributs `nonce` sur leurs balises de script :

```html
<script nonce="B79E9413E5FB5C46AEBB3A5E7F79C511">
 <script nonce="B79E9413E5FB5C46AEBB3A5E7F79C511">(function(){
```

| Espace | attributs `nonce` | `Content-Security-Policy` |
|---|---|---|
| `eleve.html` | 2 | **0** |
| `parent.html` | 2 | **0** |
| `professeur.html` | 2 | **0** |
| `accompagnant.html` | 2 | **0** |
| `viescolaire.html` | 2 | **0** |
| `mobile.*.html` | 2 chacun | **0** |

Un attribut `nonce` n'a de sens qu'associé à une politique `script-src 'nonce-…'`. Ici, **aucune
politique n'est transmise**, ni en en-tête HTTP ni en balise `meta` : vérifié sur les sept pages.

- Le nonce est bien **aléatoire à chaque réponse** (`6B328798…` puis `8A8EB5E8…`) : le mécanisme
  fonctionne. Si la politique était envoyée, elle serait robuste.
- Ce n'est donc pas un oubli de développement mais une **politique désactivée ou non déployée** :
  l'application se croit protégée sans l'être.

Conséquence directe : aucune protection `frame-ancestors` (→ clickjacking, constat R1) et aucune
défense en profondeur contre l'XSS : si une injection est trouvée un jour, rien ne l'arrête.

## 2. En-têtes de sécurité appliqués seulement sur les réponses 200

Relevé par code de statut, sur `0000112p` :

| Réponse | HSTS | `X-Content-Type-Options` | `Referrer-Policy` |
|---|---|---|---|
| 200 page applicative | présent | présent | présent |
| **404 applicatif (page PRONOTE)** | **absent** | **absent** | **absent** |
| **500 (corps non désérialisable)** | **absent** | **absent** | **absent** |
| 404 / 400 http.sys (racine du domaine) | absent | absent | absent |
| **HEAD 200** (même URL, même code) | **absent** | présent | présent |

La présence des en-têtes dépend donc du chemin de code qui produit la réponse, et non d'une couche
unique. Une réponse d'erreur est exactement le moment où `nosniff` compte : c'est un défaut de
durcissement réel, même si l'impact pratique reste faible.

**Ajout du 29/10 — la méthode HTTP change aussi le résultat.** Sur `GET /pronote/eleve.html`, HSTS
est présent ; sur `HEAD` de la **même** URL, il disparaît (vérifié : 1 occurrence en GET, 0 en HEAD,
les deux en 200). Les autres en-têtes restent. C'est le signe que HSTS est ajouté dans un module
applicatif après le traitement du corps, et non par un middleware de réponse : toute réponse
produite par un autre chemin (HEAD, 404, 500) en est dépourvue. Un en-tête de sécurité ne doit pas
dépendre de la méthode ni du statut.

## 2 bis. TLS : 1.3 absent, mais configuration saine

| Élément | Valeur observée |
|---|---|
| Version négociée | **TLS 1.2** (`ECDHE-RSA-AES256-GCM-SHA384`) ; **TLS 1.3 refuse le handshake** |
| Compression TLS | `NONE` (pas de CRIME) |
| Certificat | `CN=*.index-education.net`, RSA **3072 bits**, `sha256WithRSAEncryption`, Actalis DV G3 |
| Validité | jusqu'au **30/12/2026**, chaîne vérifiée (`Verify return code: 0`) |
| 1.0 / 1.1 | refusés (déjà consigné dans [00](00-controles-ok.md)) |

TLS 1.3 n'étant pas supporté en 2026, c'est un point de **durcissement** (pas une vulnérabilité) :
les suites 1.2 négociées restent fortes et la compression est désactivée.

## 3. Exception non gérée sur un corps de requête non conforme

`POST /pronote/appelfonction/<v>/<s>/<no>` avec un corps qui n'est pas un objet JSON :

| Corps envoyé | Réponse |
|---|---|
| `ceci nest pas du json` | **HTTP 500**, `content-length: 0`, aucune trace |
| `[]` (tableau) | **HTTP 500** |
| `"abc"` (chaîne) | **HTTP 500** |
| `{"session":1,"no":"x","id":"Navigation"}` | 200, `{"Erreur":{"G":8,…}}` |

Un corps syntaxiquement valide mais de type inattendu fait échouer la désérialisation : **le type est
supposé, jamais validé**. Un 400 serait la réponse correcte. Aucune trace ni chemin n'est divulgué
(corps vide), donc pas de fuite d'information — c'est un défaut de robustesse et de validation
d'entrée (CWE-20 / CWE-388).

## 4. Incohérence de type MIME sur les réponses JSON

Les réponses de l'API sont du JSON :

```
{"Erreur":{"G":8,"Titre":"La page a expir\u00e9 ! (1)","Message":""}}
```

et sont servies avec `content-type: text/html; charset=UTF-8`. `nosniff` est présent sur ces
réponses, ce qui limite l'impact navigateur ; il reste qu'un client qui se fie au type MIME
interprétera du JSON comme du HTML (CWE-436).

## 5. Politique de cache incomplète sur des réponses personnalisées

```
cache-control: no-cache
pragma: no-cache
```

Ni `private`, ni `no-store`, et **aucun en-tête `Vary`**. `no-cache` impose une revalidation avant
réutilisation, ce qui empêche en pratique un cache intermédiaire de resservir la réponse à un autre
utilisateur ; mais la recommandation pour une réponse contenant des données personnelles reste
`no-store` (ou au minimum `private, no-cache`). Dans une architecture où la session n'est portée ni
par cookie ni par en-tête, l'absence de `Vary` et de `private` mérite d'être signalée.

## 5 bis. Inventaire des espaces : un soft-404 qui les énumère

Test de 12 noms d'espaces (curaté, un par nom) :

| Nom | Statut | Nature |
|---|---|---|
| `direction.html` | **200** | page « L'Espace auquel vous voulez accéder n'est pas publié par l'établissement. » (1 970 octets) |
| `secretaire.html`, `intendant.html`, `infirmerie.html`, `cdi.html`, `gestion.html`, `GEST.html`, `personnel.html`, `documentation.html` | 404 | nom inconnu |
| `viescolaire.html`, `accompagnant.html`, `mobile.*.html` | 200 | espaces publiés |

Un espace **existant mais non publié** répond 200 (soft-404) là où un nom inexistant répond 404 : la
différence permet d'**énumérer les noms d'espaces du produit**. Impact faible, mais c'est une
incohérence d'inventaire (statut 200 pour une ressource qui n'est pas servie) qui trompe aussi les
outils de supervision.

## 6. Bonus : la détection de navigateur se contourne par un paramètre

Sans `User-Agent` moderne, la page renvoie « Votre navigateur est incompatible avec ce site ».
`eleve.html?fd=1` sert directement l'application complète (bundles inclus) au même client. La
détection de navigateur n'est donc pas un contrôle, seulement un confort — à noter, sans impact.

## Points solides vérifiés dans la même passe (à ne pas re-tester)

| Test | Résultat |
|---|---|
| Source maps des bundles | `eleve_ext.js.map`, `eleve.js.map` → **404**. Aucune source exposée. |
| Fichiers de configuration | `web.config`, `appsettings.json` → **404** |
| Sauvegardes, journaux, temporaires | `backup/`, `sauvegarde/`, `logs/`, `temp/`, `obj/`, `bin/`, `parametres/`, `administration/` → **404** (10 chemins) |
| Listing de répertoire | Aucun (`/pronote/`, `/pronote/images/`) |
| Redirection `/pronote` → `/pronote/` | 301 vers le même hôte, **aucune redirection ouverte** |
| Version d'IIS | Non divulguée (`Microsoft-HTTPAPI/2.0` seul, sans build) |
| `X-Powered-By`, `X-AspNet-Version` | Absents |
| En-têtes du endpoint `fichierurlpublique` | `cache-control: private`, `nosniff`, type correct |
| Nonce | Aléatoire à chaque réponse (le mécanisme est sain) |
| Fichier utilisateur sans session ou avec une autre session | **404** : le paramètre chiffré est lié à sa session et la signature est validée |

## Sévérité proposée

**Faible** pour l'ensemble (informatif pour les points 4 à 6). Le point 1 se rattache au rapport R1
(clickjacking) dont il renforce l'argumentation : la CSP n'est pas absente par omission mais
**présente dans le code et non déployée**. Le point 3 est une robustesse à corriger, sans impact
démontrable en l'état.
