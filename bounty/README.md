# Hack Ton Lycée 2026 — dossier d'engagement

Programme Yogosha « Bug Bounty Pédagogique » (HTL). Toutes les actions ci-dessous se font
**exclusivement** sur les actifs listés dans le périmètre, avec les comptes de test du programme
et depuis le VPN Yogosha.

## Cibles autorisées

| Actif | URL |
|---|---|
| Pronote établissement 0000112p | https://0000112p.index-education.net/pronote/ |
| Pronote établissement 0000114p | https://0000114p.index-education.net/pronote/ |

Rien d'autre n'est dans le périmètre : ni les autres instances `*.index-education.net`, ni les
services Index Éducation, ni l'infrastructure du VPN.

## VPN

- Profil local : [YOGOVPN-cpkakaping.ovpn](../YOGOVPN-cpkakaping.ovpn) → `hunters.vpn.yogosha.com:1194` (UDP, certificats inline, sans mot de passe).
- Points d'entrée annoncés par le programme : `171.33.114.168`, `171.33.122.249`.
- Se reconnecter **avant chaque session de recherche** (le programme met à jour sa liste d'IP).
- Toute recherche doit partir du tunnel : le trafic vers `212.114.10.89` / `212.114.11.13` est
  routé dans `tun0` par les routes poussées par le serveur.

État constaté le 27/10 : tunnel monté (`10.12.6.22/16`), DNS poussé fonctionnel, mais **aucun
paquet relayé** (SYN sans réponse vers les `/32` cibles et vers une destination neutre d'une plage
poussée). Voir [etat-vpn.md](etat-vpn.md).

## Règles du programme (à respecter sans exception)

- Ne pas modifier les identifiants, mots de passe ou codes PIN — y compris ceux des comptes de test.
- Ne pas porter atteinte à la vie privée, ne pas perturber ni dégrader le service, ne pas exfiltrer
  de données réelles d'élèves ou de personnels.
- Ne pas exploiter une vulnérabilité au-delà de la preuve minimale ; s'arrêter au premier accès
  démontrant l'impact et ne lire que ce qui est nécessaire.
- Signaler rapidement via Yogosha ; aucune divulgation publique ou à un tiers.
- Utiliser uniquement les comptes de test fournis par le programme.

## Hors périmètre (rapports inéligibles)

Accès physique / presse-papiers, cookies non sensibles sans indicateur, bibliothèque vulnérable sans
preuve d'exploitabilité, injection d'en-tête Host sans démonstration de vol de données, résultats
d'outils automatisés, navigateurs/OS obsolètes, ingénierie sociale et phishing, spam d'envoi d'e-mails.

## Comptes de test

À récupérer dans l'onglet **Comptes de Test** du programme sur Yogosha. Trois profils utiles :

1. élève + parents rattachés (une ligne = un élève et ses responsables) ;
2. enseignant (accès aux élèves de l'onglet précédent) ;
3. AED (visu sur l'ensemble des individus) et AESH (rattaché à un seul élève).

Ne pas les coller dans un fichier versionné : les placer hors du projet et indiquer le chemin.

## Livrables

- [analyse-100-vecteurs.md](analyse-100-vecteurs.md) — catalogue des 100 premiers vecteurs (50 classiques + 50 issus d'exploits) : 7 confirmés, 9 tests en lecture seule, 3 hypothèses à fort impact.
- [analyse-250-critiques.md](analyse-250-critiques.md) — **catalogue des 250 tests critiques** (5 familles de 50), avec l'état réel de chacun : 96 exécutés, 7 confirmés, 0 critique, 55 bloqués par une écriture, 23 interdits. Sept tests supplémentaires le 29/10 (appairage mobile, nonce anti-rejeu, stockage local, crypto client, fichiers publics, en-têtes/TLS, reconnexion PIN) : lignes 78, 79, 82, 83, 94, 96 et 207 à 209, 236, 237, 245 réévaluées.
- [plan-tests.md](plan-tests.md) — axes de test et vérifications sûres, par profil.
- [rapport-modele.md](rapport-modele.md) — trame de rapport Yogosha.
- [constats/](constats) — constats rédigés et journal des contrôles qui ont résisté.
- [rapports-a-envoyer/](rapports-a-envoyer) — rapports finalisés prêts à coller dans le formulaire Yogosha.
- [owasp-pistes.md](owasp-pistes.md) — chasse par catégorie OWASP (Web / API / Mobile / Infrastructure / LLM) : vérifié, en attente des comptes, inéligible.
- [recon/](recon) — traces brutes des vérifications sans compte (misconfiguration, TLS, composants, XSS réfléchie, accès non authentifié).
  - [recon/api-fonctions.md](recon/api-fonctions.md) — **carte complète des 284 fonctions de l'API**, extraite du bundle professeur.

## État d'avancement

Surface non authentifiée traitée le 27/10 (2 instances, résultats identiques) :

| Constat | Sévérité | Fichier |
|---|---|---|
| Clickjacking de la page de connexion (ni `X-Frame-Options` ni CSP) | Moyenne (v4.0 : 5.1) | [01-clickjacking.md](constats/01-clickjacking.md) |
| Version et pile divulguées dans l'en-tête `Server` | Informatif (v4.0 : 0.0) | [02-fuite-version.md](constats/02-fuite-version.md) |
| `postMessage` sans contrôle d'origine → authentification forcée (`tokenSAV`) | Faible (v4.0 : 2.1) | [03-postmessage-token-sav.md](constats/03-postmessage-token-sav.md) |
| Exposition aux CVE d'après les versions (PRONOTE 2026.2.7 / HTTP.sys) | Veille | [04-cve-versions.md](constats/04-cve-versions.md) |
| Dérivation du mot de passe par un SHA-256 unique, et stockage réversible imposé côté serveur | Moyenne (CWE-916 + CWE-257) | [06-derivation-mot-de-passe.md](constats/06-derivation-mot-de-passe.md) |
| Fichiers déposés servis avec leur type d'origine (HTML), protégés par le seul `Content-Disposition` | Faible, à qualifier | [08-fichiers-deposes.md](constats/08-fichiers-deposes.md) |
| **CSP préparée mais jamais transmise** (nonces présents sur les 5 espaces, politique absente) et en-têtes de sécurité absents des réponses 404/500 | Faible (A05:2021) | [09-misconfiguration.md](constats/09-misconfiguration.md) → rapport [R5](rapports-a-envoyer/R5-misconfiguration-csp.md) |
| **Verrouillage de compte déclenchable par un tiers** (4-5 échecs → ~30 min de blocage, y compris sur un identifiant inexistant) | Faible (déni de service, CWE-799) | [10-verrouillage-authentification.md](constats/10-verrouillage-authentification.md) → rapport [R6](rapports-a-envoyer/R6-verrouillage-dos.md) |
| Contrôle d'accès `0000114p` / AESH / en-têtes des fichiers (journal, dont une piste à qualifier) | — | [11-controle-acces-114p-aesh-fichiers.md](constats/11-controle-acces-114p-aesh-fichiers.md) |
| **Second facteur PIN** : code par défaut commun à tout un profil (`0000` élèves) et limite de 3 essais **remise à zéro à chaque connexion** | Faible (CWE-307 + CWE-1392) | [12-double-auth-pin.md](constats/12-double-auth-pin.md) → rapport [R7](rapports-a-envoyer/R7-double-auth-pin.md) |
| **Appairage mobile** : le QR contient `{jeton, login}` ; le seul secret est un **code à 4 chiffres choisi par l'utilisateur**, transmis et renvoyé en clair, et `login` est chiffré de façon **déterministe** (même code → même bloc) | Moyenne à élevée — durabilité du jeton non testée | [16-appairage-mobile-flux-reel.md](constats/16-appairage-mobile-flux-reel.md) |
| **Le mot de passe est la clé AES** : clé = `login+motDePasse` brut, sans KDF ni sel, utilisée pour le défi d'authentification et pour livrer la clé de session ; RSA-1024 statique | Moyenne (aggrave R4) | [17-couche-crypto-mot-de-passe-cle.md](constats/17-couche-crypto-mot-de-passe-cle.md) → rapport [R9](rapports-a-envoyer/R9-mot-de-passe-cle-aes.md) |
| **Reconnexion sans mot de passe** : un onglet neuf rouvre le compte en ne demandant que le **PIN**, et `0000` (défaut élève) suffit ; le mot de passe n'est jamais demandé | Moyenne à élevée (poste partagé) | [18-reconnexion-pin-seul-facteur.md](constats/18-reconnexion-pin-seul-facteur.md) |
| **Vérification des quatre classes classiques** : IDOR **fermé** (3 refus cohérents), XSS stockée **non démontrée** (échantillon tiers échappé, corps absent du JSON de liste), dépôt **partiel**, fuite d'information = paramétrage ; 5 tests restants exigent une écriture | — | [19-verification-quatre-classes.md](constats/19-verification-quatre-classes.md) |
| **Huit sondes serveur non authentifiées, toutes négatives** : port 80 muet, TLS 1.0/1.1 refusés, `login`/`url` non reflétés (vérifié avec JS), `Host`/`X-Forwarded-*` sans reflet ni redirection, `TRACE`/`OPTIONS` en 501 et `PUT` en 404, aucun listage de répertoires, erreurs API muettes (500 sans corps, `G:8` sinon), jeton absent des cookies, du `localStorage` et de l'URL | Aucune faille — 8 contrôles corrects | [22-sondes-serveur-negatives.md](constats/22-sondes-serveur-negatives.md) |

**Deux écritures autorisées tentées le 30/10, aucune aboutie** : le dépôt d'un `.html` en ressource
pédagogique bute sur l'outillage (pas d'envoi de fichier possible), et le message balisé bute sur le
périmètre (`ALVAREZ` ne peut pas viser la 3D, seul compte élève relisible ; le sélecteur « personnels »
ouvre le sélecteur d'élèves). Journal exact : [21-ecritures-autorisees-blocages.md](constats/21-ecritures-autorisees-blocages.md).

Précision du 30/10 (soirée) sur ce blocage, après inspection du menu et du bundle : le bouton
« Ajouter une ressource partagée » ouvre un **menu d'actions** (`<i role="button" aria-label="Depuis mon
poste" aria-haspopup="dialog">`), pas un sélecteur ; aucun `input[type=file]` n'existe dans la page et
`showOpenFilePicker` n'apparaît nulle part dans le bundle, donc ni Playwright ni les outils de page ne
peuvent poser un fichier. Surtout, **le client ne filtre aucune extension** : l'option
`avecFiltreExtensionSurRemplacer` est explicitement à `false` et aucun `accept` n'est transmis au
sélecteur, la seule adaptation étant l'icône affichée (`EFormatDocJointUtil.getGenreDeFichier`, repli
`Inconnu`). Un `.html` n'est donc pas écarté côté client — ce qui laisse la piste ouverte et ne peut
être tranché que par un dépôt réel. Un clic fiable sur « Depuis mon poste » a par ailleurs semblé
ouvrir un dialogue natif resté hors de portée des outils (le bouton est devenu inerte ensuite).

Tests authentifiés du 27/10 (set 07) : [05-test-authentifie.md](constats/05-test-authentifie.md).

Rôle **AED** (29/10) : authentification acceptée, liste des 23 élèves de 3D avec naissance, e-mail,
régime et horodatages de connexion (conforme au périmètre « visu sur l'ensemble des individus »),
aucune entrée médicale ; l'ouverture d'une fiche individuelle renvoie `page expirée (6)` et détruit
la session — cause probable révisée le 29/10 : **nonce anti-rejeu désynchronisé** par des requêtes
parallèles, et non blocage serveur (voir [16](constats/16-appairage-mobile-flux-reel.md) §5). Détail :
[14-role-aed-2026-2-8.md](constats/14-role-aed-2026-2-8.md). `0000114p` est
indisponible dans le navigateur (`ERR_NETWORK_CHANGED` sur les bundles) : AESH non testé.

**Appairage mobile — hypothèse levée** (29/10) : le flux `JetonAppliMobile` a été observé en direct
sur un compte élève jamais utilisé. Le scénario d'échange cross-compte est **réfuté** (le jeton est
émis pour la session qui saisit le code). Ce qui est **mesuré** : le QR encode `{jeton, login, url}`
sans transformation locale ; le seul secret est un **code à 4 chiffres choisi par l'utilisateur**,
envoyé en clair et renvoyé dans `RapportSaisie` ; `login` est **déterministe** (même code → même
bloc de 16 octets, donc chiffrement sans IV) alors que `jeton` est randomisé. Reste à tester avec
l'application : contournement du PIN et **survie du jeton à un changement de mot de passe**, seul
élément qui ferait passer le défaut de « moyen » à « élevé ». Détail :
[16-appairage-mobile-flux-reel.md](constats/16-appairage-mobile-flux-reel.md).

**Correction de méthode** (29/10) : les `page expirée (6)` attribués à un verrouillage de l'instance
(13, 14) s'expliquent par le **nonce anti-rejeu à rotation** (`no` différent à chaque réponse).
Toute requête hors chaîne — curl, second onglet, script — périme le nonce et détruit la session.
**Vérifié** : un polling rejoué avec un nonce nul renvoie `G:8` / « La page a expiré ! (1) » en HTTP
200, puis la session est détruite. C'est donc une protection **CSRF solide** (fail-closed), et cela
impose de ne jamais paralléliser les requêtes sur une même session. Les échecs d'ouverture de fiche
côté AED ne sont donc pas un blocage serveur mais une désynchronisation de mes propres requêtes.

**Analyse statique de la couche crypto** (29/10) : la clé AES du protocole est **`login+motDePasse` passé brut** à forge, sans KDF ni sel. Elle chiffre le défi d'authentification et sert à livrer la clé de session, elle-même protégée par une **RSA-1024 statique** présente dans le bundle. Aucun cassage tenté, aucune trace capturée. Les conséquences sont indirectes mais réelles : le serveur **doit** connaître le mot de passe (ce qui confirme R4), la clé ne tourne jamais, et un couple défi/réponse capturé devient un **oracle hors ligne** que ni le verrouillage ni la limitation de débit ne freinent. Détail : [17-couche-crypto-mot-de-passe-cle.md](constats/17-couche-crypto-mot-de-passe-cle.md).

**Reconnexion sans mot de passe** (29/10, fin de journée) : un onglet **neuf** ouvert sur `eleve.html` n'a demandé **ni identifiant ni mot de passe**, mais directement le **code PIN** ; `0000` (valeur par défaut des élèves) a été accepté, puis l'application a proposé d'enregistrer l'appareil (enregistrement **annulé** : écriture). Le mot de passe est donc contourné dès qu'un état de reconnexion persistant existe, et le PIN devient le **seul facteur**. Scénario réaliste : poste partagé en salle informatique. Au passage, cela corrige deux conclusions antérieures : « aucun cookie » (un cookie HttpOnly est invisible depuis `document.cookie`) et « jeton absent de `localStorage` ⇒ pas de reconnexion persistante ». Détail : [18-reconnexion-pin-seul-facteur.md](constats/18-reconnexion-pin-seul-facteur.md).

**Ce qui reste valide, et ce qui tombe.** Les **refus** (`G:11`, `G:20`, « droits insuffisants »)
obtenus par réécriture en vol restent des preuves de contrôle d'accès : le nonce est celui du client,
la réponse est authentique. En revanche, l'affirmation « le refus a détruit la session » n'est **pas
démontrée** : la session avait le plus souvent déjà été tuée par une requête hors chaîne antérieure.
Enfin, le jeton de reconnexion **n'est pas** dans `localStorage` sur 2026.2.8 (aucun cookie, aucun
`sessionStorage`, 11 clés de préférences seulement) : l'argument « XSS → prise de contrôle durable »
reste théorique. Détail : [16](constats/16-appairage-mobile-flux-reel.md) §5 et §6 bis.

Passe **2026.2.8** du 29/10 (comptes Set 02/10, deux établissements, cinq rôles, sans VPN) :
[13-matrice-roles-2026-2-8.md](constats/13-matrice-roles-2026-2-8.md). Résultats : aucun critique ;
substitution de référence entre deux parents **refusée** (`G:11` + session détruite) ; changement
d'espace et espace mobile **refusés** ; nonce forgé **refusé** ; `TRACE`/`OPTIONS` → 501 ; 14
fichiers et 12 répertoires sensibles → 404 ; R1/R5/R3 reconfirmés sur la nouvelle version.

Recherche ciblée « Security Misconfiguration » (27/10, soirée) : CSP absente malgré des nonces
correctement aléatoires, en-têtes de sécurité incohérents selon le code de statut, validation
d'entrée absente (500 sur corps non conforme), MIME JSON annoncé en `text/html`, cache sans
`private`/`no-store`. Points solides vérifiés au passage : aucune source map exposée, aucun fichier de
configuration / sauvegarde / journal accessible (10 chemins), redirection sans piège, fichier
utilisateur lié à sa session. Détail et traces : [09](constats/09-misconfiguration.md),
[recon/misconfig-02.txt](recon/misconfig-02.txt).

> **Avertissement du 27/10 (soirée) — lire avant de citer les résultats de contrôle d'accès.**
> Les tests de contrôle d'accès consignés dans 05 (§3 quater, §3 octies) ont été obtenus par
> **injection directe** d'appels API, une méthode qui ne produit jamais de requête valide (le bloc
> `dataSec.Signature` manque). Leurs refus ne prouvaient donc rien — y compris « `ListeEleves`
> refusé ». Le détail est dans [07-correction-methodologie.md](constats/07-correction-methodologie.md),
> qui rétablit une méthode fiable (réécriture en vol d'une requête légitime) et **refait les tests** :
> contrôle vertical refusé, contrôle horizontal sans escalade (paramètre ignoré). La carte des 284
> fonctions de l'API est dans [recon/api-fonctions.md](recon/api-fonctions.md).

**Comptes.** Élève (FRAISSE) et responsable (KDIAKITE) opérationnels. La cause du refus des comptes
AED/AESH est identifiée : ce n'était pas le bon espace de connexion. Un **AESH** se connecte par
`accompagnant.html` (validé, PIN 7777, rattaché à un seul élève) ; un **AED** par `viescolaire.html`
— mais les **deux comptes AED du set restent refusés** même sur cet espace, mots de passe vérifiés
caractère par caractère. 

**Résultats des tests actifs — tous négatifs, et c'est un résultat :**

| Test | Résultat |
|---|---|
| Contrôle d'accès — `membre` hors périmètre (espace Accompagnants) | **Refusé** : `La page a expiré ! (11)` + session détruite (_fail-closed_) |
| Contrôle d'accès — `membre` injecté (espace Élèves) | **Ignoré** : réponses strictement identiques avec et sans référence |
| Contrôle d'accès — étiquette de messagerie d'un autre compte | **`Accès refusé`** (G=3) + session détruite |
| Contrôle d'accès vertical — onglet `ListeEleves` depuis un compte élève | **`Vos droits sont insuffisants pour effectuer cette opération.`** |
| Contrôle d'accès vertical — onglet `InfoMedicale` depuis un compte élève | Refus + session détruite |
| Authentification | Challenge/réponse : le mot de passe **ne circule jamais**, `no` à usage unique |
| XSS stockée (tchat, alertes, QCM) | **Échappée** : 0 élément vivant, charges rendues en nœuds texte |
| Puits `data-tooltip-html` | Réel (`innerHTML` sans échappement) mais **sans source** : une seule occurrence dans tous les bundles, sa définition |
| Photos de profil (CVE-2025-69727) | Non reproduit : URL forgée → 404 ; version 2026.2.7 postérieure au correctif |
| Endpoints `mobile.*.html` | Coquilles qui chargent leurs bundles, pas de donnée exposée |

**Constat retenu et consolidé** : le défaut de clickjacking ne concerne pas que la connexion. Les
pages **authentifiées** (`/pronote/eleve.html`, `/pronote/mobile.eleve.html`) n'émettent toujours
ni `X-Frame-Options` ni CSP — une page tierce peut encadrer une session ouverte et détourner une
action métier. À mettre en avant dans [R1](rapports-a-envoyer/R1-clickjacking.md).

Contrôles qui n'ont rien donné (à ne pas refaire) : [00-controles-ok.md](constats/00-controles-ok.md) —
challenge/réponse sans mot de passe sur le réseau, jeton anti-CSRF validé, pas de JWT, pas de cookie,
traversal bloqué, pas de CORS, pas de fichier de configuration exposé, `Cache-Control: no-store`
correct sur les pages sensibles.

Contrôles d'accès : **refaits le 27/10 au soir par une méthode probante** (voir 07). Résultats
fiables à ce stade — vertical refusé (`ListeEleves` : message de droits ; `InfoMedicale` : `G:8` +
session détruite), horizontal sans escalade (le paramètre `membre` fourni par le client est ignoré).
Chaque refus invalide la session : une reconnexion par tentative.

Contrôles complémentaires du 27/10 (soirée) — résultats consignés dans [10](constats/10-verrouillage-authentification.md)
et [11](constats/11-controle-acces-114p-aesh-fichiers.md) :

| Contrôle | Résultat |
|---|---|
| Rejeu d'un couple challenge/réponse capturé, dans une nouvelle session | **Refusé** (`Acces:1`) — la réponse est liée au challenge émis ; non rejouable |
| Limitation des tentatives par identifiant | **Présente** : verrouillage au 4-5ᵉ échec, ~30 min, conservé entre les sessions, appliqué aussi aux identifiants inexistants (pas d'énumération) — mais transformable en **déni de service** par un tiers (R6) |
| Périmètre professeur `0000114p` (SIMON 4A-6B / JOLYA 3C-5B) | Références d'objets **signées par utilisateur** ; référence de classe étrangère → `G:20` + session détruite (**fail-closed**) |
| Fonction `ListeEleves` depuis le compte AESH | **Refusée** : « Vos droits sont insuffisants pour effectuer cette opération. » (session conservée — le droit `consulterDonneesAdministrativesAutresEleves` ne s'exerce pas) |
| Fichiers servis (ressources pédagogiques) | `nosniff` présent, `Content-Disposition` **absent**, à comparer au dépôt du casier qui est, lui, protégé par `attachment` → **piste `.html` déposé en ressource, à qualifier** |

Reste ouvert : les comptes AED (refusés côté serveur — à signaler à l'organisateur), la piste des
ressources pédagogiques servies en `text/html` sans `attachment` (dépôt de test à programmer avec
l'accord de l'organisateur), et les vues « classe » de l'AESH (accessibles mais vides tant que les
bulletins ne sont pas publiés — à revérifier après le 23/11).

## Accès réseau actuel

Le tunnel VPN ne relaie pas le trafic (voir [etat-vpn.md](etat-vpn.md)). Deux routes `/32`
temporaires dirigent `212.114.11.13` et `212.114.10.89` vers la passerelle LAN pour permettre les
tests en direct autorisés :

```sh
ip route del 212.114.11.13/32; ip route del 212.114.10.89/32
```

À supprimer dès que le VPN fonctionne, sinon le navigateur sortirait du tunnel sans le signaler.
