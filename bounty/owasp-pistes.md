# Chasse par catégorie OWASP — état au 27/10/2026

Le formulaire Yogosha propose cinq listes : **Web**, **API**, **Mobile**, **Infrastructure**, **LLM**.
Ce document passe chacune en revue sur le périmètre réel (`0000112p`, `0000114p`), en distinguant ce
qui a été vérifié sans compte, ce qui reste à tester avec les comptes de test, et ce qui est
inéligible par les règles du programme.

Méthode : requêtes bénignes uniquement, aucune exploitation, aucun test de charge, aucun envoi de
formulaire. Traces brutes dans [recon/](recon) (`misconfig-01.txt`, `crypto-01.txt`,
`composants-01.txt`, `xss-01.txt`, `acces-01.txt`, `acces-02.txt`).

---

## 1. OWASP Web

| Catégorie | Vérifié le 27/10 | État |
|---|---|---|
| **Broken Access Control** | Pages d'espaces non authentifiées : `eleve.html`, `parent.html`, `professeur.html`, `mobile.eleve.html` → `200` mais **coquilles de 2,2 Ko** sans contenu (formulaire construit en JS). `GEST.html`, `administration.html`, `vie_scolaire.html` → `404`. Aucun contenu métier servi sans session. | Contrôle en place. Terrain réel testé le 27/10 avec les comptes : voir API → Broken Object Level Authorization. |
| **Cryptographic Failures** | TLS 1.0/1.1 refusés ; TLS 1.2 limité à `ECDHE-RSA-AES256-GCM-SHA384` — `AES128-SHA` (CBC), `AES128-GCM-SHA256` (RSA statique) et `DES-CBC3-SHA` **refusés** ; TLS 1.3 **non activé** ; certificat wildcard `*.index-education.net` (Actalis, valide jusqu'au 30/12/2026) ; HSTS 1 an sans `preload`. | Rien d'exploitable au niveau transport. TLS 1.3 absent = durcissement mineur. Reste à tester : durée de vie et rejeu du `challenge`. |
| **Injection** | SQLi : sonde bénigne → réponse identique à la référence, aucun indice. XSS réfléchie : 4 paramètres (`xss`, `a`, `Login`, `fd`) → **marqueur jamais reflété**. Pas de requête SQL côté client (tout passe par `appelfonction`). Un sink DOM (`getTextNodesDUneChaineHTML`) reste à confirmer avec un compte enseignant. | Réfléchie : négatif. Stockée / DOM : à tester avec comptes. |
| **Insecure Design** | Authentification par challenge/réponse (le mot de passe ne circule pas) : bon design. Point faible de conception : le flux `tokenSAV` accepte une instruction d'authentification de n'importe quelle origine (voir R2). | Un constat (R2). |
| **Security Misconfiguration** | **Aucune CSP** (`frame-ancestors` absente) et **aucun `X-Frame-Options`** ; pas de listing de répertoires ; `OPTIONS`/`TRACE`/`PATCH`/`PROPFIND` → `501` ; `PUT` → **411** (verbe non rejeté au bord, aucun corps envoyé ; non testé en écriture) ; `robots.txt` et `.well-known/security.txt` absents ; erreur http.sys générique **sans version d'IIS** ; `HSTS`, `nosniff`, `Referrer-Policy` présents. | **Un constat (R1)** — c'est la catégorie du clickjacking. |
| **Vulnerable and Outdated Components** | PRONOTE `2026.2.7` (seule CVE publique corrigée avant cette version), pile HTTP.sys sans build Windows, bibliothèques JS (Lottie, webpack, forge) sans numéro de version exposé. | **Inéligible en l'état** : le programme exclut « bibliothèque vulnérable sans preuve d'exploitabilité ». À ne rapporter qu'avec un exploit. |
| **Identification and Authentication Failures** | Identifiant inconnu et mot de passe erroné → **message identique** (pas d'énumération) ; jeton anti-CSRF `no` validé ; aucun cookie, aucun JWT. **Limitation des tentatives : présente** — verrouillage au 4-5ᵉ échec par identifiant, ~30 min, conservé entre les sessions, appliqué aussi aux **identifiants inexistants** ; **challenge non rejouable** (réponse liée au challenge serveur). Effet de bord : le verrouillage est déclenchable par un tiers → **déni de service** (R6). | **Traité le 27/10 (soirée)** : [constats/10](constats/10-verrouillage-authentification.md) → rapport [R6](rapports-a-envoyer/R6-verrouillage-dos.md). **Ajout du 28/10** : la double authentification PIN utilise un code par défaut commun à tout un profil (`0000` élèves, `1111` responsables, `7777` AED/AESH, `9999` professeurs) et sa limite de 3 essais est **remise à zéro à chaque connexion** → [constats/12](constats/12-double-auth-pin.md) → rapport [R7](rapports-a-envoyer/R7-double-auth-pin.md). |
| **Software and Data Integrity Failures** | Tous les scripts sont servis en **même origine** (chemins relatifs `E_3_C_<hash>_L_1036/…`), donc aucune dépendance CDN à protéger par SRI ; aucune occurrence d'`integrity=` n'est nécessaire ici. Seule référence externe : un lien `href` vers `swie.index-education.com/redirect.php` (navigation, pas ressource chargée). | Rien à rapporter. |
| **Security Logging and Monitoring Failures** | Non observable depuis l'extérieur — par nature. | À interroger auprès du client, pas un constat. |
| **Server-Side Request Forgery (SSRF)** | Aucune fonction non authentifiée n'accepte d'URL distante. Le paramètre de `fichierurlpublique` est chiffré côté serveur (non forgeable côté client). | À tester avec comptes (imports, génération de documents). |
| **Cross Site Scripting (XSS)** | Réfléchie : négative. **Stockée testée** (tchat, alertes, QCM, champs libres) → **échappée** : 0 élément vivant, charges rendues en nœuds texte. Puits `data-tooltip-html` réel mais **sans source** identifiée. | Traité ; reste la piste 3 (fonction d'écriture, à qualifier). |
| **Cross Site Request Forgery (CSRF)** | Jeton `no` validé côté serveur (jeton nul → `G:14`) : les actions d'écriture sont protégées. En revanche le flux `tokenSAV` ne l'est pas (R2), et le clickjacking permet un login CSRF (R1). | **Un constat (R2)**. |
| **Insecure Direct Object Reference** | Paramètre de fichier public altéré d'un caractère → `404` générique, aucun oracle de déchiffrement. Aucun identifiant séquentiel exposé sur la surface publique. **Avec comptes** : références `<id>#<signature>` signées **par utilisateur**, substitution refusée (`G:20`, session détruite). | **Testé le 27/10**, contrôle effectif. |

## 2. OWASP API

| Catégorie | Vérifié le 27/10 | État |
|---|---|---|
| **Broken Object Level Authorization** | Refus **fail-closed** : référence d'un élève non rattaché (espace Accompagnants) ou d'une classe non enseignée (professeur `0000114p`) → `G:20` « La page a expiré ! (11) » + **session détruite**. Les références sont **signées par utilisateur** : la même classe 4B porte deux signatures différentes pour SIMON et JOLYA. | **Testé le 27/10** ; aucune rupture. Détail : [constats/11](constats/11-controle-acces-114p-aesh-fichiers.md). |
| **Broken Authentication** | Voir Web → Identification. | Partiel. |
| **Broken Object Property Level Authorization** | Non éprouvé spécifiquement : le programme n'autorise pas les écritures, et toutes les réponses observées respectent le périmètre du compte (aucun champ réservé aperçu). | Sans objet en lecture ; à réévaluer si une écriture doit être testée. |
| **Unrestricted Resource Consumption** | Mesuré **sans saturation** (aucune charge envoyée) : la limitation d'authentification existe et devient elle-même un **déni de service** déclenchable par un tiers (verrouillage ~30 min par lots de 4-5 requêtes). | **Constat R6**. |
| **Broken Function Level Authorization** | `POST /pronote/appelfonction/…` sans jeton → `{"Erreur":{"G":8,"Titre":"La page a expiré ! (1)"}}` ; jeton nul → `G:14`. **Rejoué par réécriture en vol d'une requête légitime** : `ListeEleves` depuis un compte élève puis depuis le compte AESH → « Vos droits sont insuffisants pour effectuer cette opération. » (session conservée). | **Contrôle présent**, testé de façon fiable le 27/10. |
| **Unrestricted Access to Sensitive Business Flows** | Le flux SAV (`tokenSAV`) est déclenchable depuis n'importe quelle origine. | **C'est le rattachement API du constat R2.** |
| **Server Side Request Forgery** | Voir Web. | Avec comptes. |
| **Security Misconfiguration** | Aucun en-tête `Access-Control-Allow-Origin`, même avec `Origin` forgé ; erreurs JSON normalisées (`G:x`). | Rien à rapporter. |
| **Improper Inventory Management** | `sav.html` → `404` ; endpoints `mobile.*` présents et servis (`mobile.eleve.html` → `200`). | Cartographie à compléter avec comptes. |
| **Unsafe Consumption of APIs** | Sans objet côté navigateur. | — |

## 3. OWASP Mobile

Aucune application mobile dans le périmètre : les pages `mobile.eleve.html` sont des coquilles web,
traitées dans Web → Broken Access Control. **Catégorie sans objet pour ce programme.**

## 4. OWASP Infrastructure

| Catégorie | Vérifié le 27/10 | État |
|---|---|---|
| **Outdated Software** | PRONOTE `2026.2.7` : aucune CVE publique applicable ; TLS 1.3 non activé ; build Windows non divulgué. | Veille — voir [constats/04-cve-versions.md](constats/04-cve-versions.md). |
| **Insufficient Threat Detection** | Non testable sans comportement intrusif. | Non évaluable. |
| **Insecure Configurations** | En-têtes de sécurité (R1) ; méthodes exotiques refusées ; pas de listing ; erreur 400 générique sans version d'IIS. | **Constat R1.** |
| **Insecure Resource and User Management** | Hors de la surface accessible. | Non évaluable. |
| **Insecure Use of Cryptography** | Transport solide (ECDHE-GCM uniquement) ; certificat valide ; TLS 1.3 absent. | Pas de constat. |
| **Insecure Network Access Management** | Port 80 fermé (pas de downgrade), pas de TLS faible accepté. | Pas de constat. |
| **Insecure Authentication Methods and Default Credentials** | Aucun identifiant par défaut testé (les deviner serait hors règles) ; message d'erreur générique. | Pas de constat. |
| **Information Leakage** | Version et pile dans l'en-tête `Server`, dans le titre et dans le pied de page. À noter sans en faire un rapport : `DELETE` provoque une **coupure de connexion** (pas une réponse) — comportement à confirmer côté client, sans impact démontré. | **Constat R3** (annexe informative). |
| **Insecure Access to Resources and Management Components** | `GEST.html`, `administration.html` → `404` : pas d'interface d'administration exposée. | Pas de constat. |
| **Insufficient Asset Management and Documentation** | Sans objet (concerne l'organisation, pas le service). | — |

## 5. OWASP LLM

Aucun composant d'IA dans le périmètre (l'application est un service de vie scolaire).
**Catégorie sans objet.** À noter : les cinq catégories LLM ne doivent être utilisées que si une
fonction d'IA est découverte dans un espace authentifié (aucun indice en ce sens dans les bundles
publics analysés).

---

## Pistes les plus prometteuses, par ordre de rendement

1. **Ressources pédagogiques servies en `text/html` sans `Content-Disposition`** — la seule piste qui
   pourrait encore donner une sévérité moyenne (**XSS stockée à la lecture**). Elle exige le dépôt
   d'un fichier `.html` : action d'écriture, à mener avec l'accord de l'organisateur. Voir
   [constats/08](constats/08-fichiers-deposes.md) (complément).
2. **Fonctions administratives élève** (`FicheEleve`, `DocumentsEleve`, `DetailsPIEleve`) — non
   testées faute de référence d'élève signée pour la session AESH ; la méthode fiable (réécriture en
   vol d'une requête légitime) est en place.
3. **XSS stockée via un champ libre rendu par un composant non échappé** — le puits existe
   (`data-tooltip-html`), aucune source trouvée à ce jour ; alertes, informations et messages
   échappent tous.
4. **CSRF des actions d'écriture** — le jeton `no` est validé côté serveur (jeton nul → `G:14`),
   mais sa liaison réelle à l'action n'a pas été éprouvée sur une écriture (test à mener sur une
   action réversible uniquement).
5. **Qualification du verrouillage** — seuil exact (4 vs 5 échecs) et prolongation éventuelle par
   des échecs pendant le verrouillage : non mesurés (faible valeur ajoutée).
6. **SSRF** — aucune fonction n'accepte d'URL distante dans la surface observée ; reste possible
   côté imports de professeur.
7. **Vues « classe » de l'AESH après publication des bulletins** (23/11/26) — les écrans existent
   au menu mais sont vides aujourd'hui ; vérifier qu'ils ne livrent pas les notes nominatives des
   autres élèves à un profil d'accompagnement. Voir [constats/11](constats/11-controle-acces-114p-aesh-fichiers.md) §4.
8. **Minimisation des données de la fiche AESH** — la fiche de l'élève accompagné expose aussi les
   noms, adresses et téléphones des deux parents ; question de paramétrage à arbitrer avec le client
   (pas une rupture d'accès).

## Ce qui est déjà fermé (ne pas y revenir)

Clickjacking (constaté), `postMessage` (constaté), fuite de version (constatée), SQLi sur le login,
XSS réfléchie, listing de répertoires, méthode HTTP dangereuse, traversal, CORS, lire un fichier de
configuration, accéder à un espace sans session, appeler l'API sans jeton, suites TLS faibles,
**rejeu d'un couple challenge/réponse** (refusé), **substitution de référence d'objet** (élève ou
classe : refusée et session détruite), **`ListeEleves` depuis un profil non habilité** (refus
 explicite de droits), **énumération de comptes par le verrouillage** (aucune différence entre
identifiant réel et inexistant), **tentatives répétées sans limite** (le verrouillage existe), **confiance d'appareil partagée entre
comptes** (elle est propre au compte : un autre compte du même navigateur reçoit le PIN),
**annulation du dialogue PIN** (elle ferme bien l'accès, aucune session).
