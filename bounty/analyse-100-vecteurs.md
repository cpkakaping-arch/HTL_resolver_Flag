# 100 vecteurs critiques analysés dans le contexte PRONOTE

**Date :** 28 octobre 2026 — **Cibles :** `0000112p` et `0000114p`, PRONOTE 2026.2.7
**Comptes :** élève GALLOIS (0000112p), responsable KDIAKITE (0000112p), professeur SIMON (0000114p),
AESH BOUVIER (0000112p) — AED inopérant.
**Méthode :** chaque vecteur est confronté à la surface réellement observée (284 fonctions d'API,
5 espaces web, fichiers servis, PIN, bundles). Aucun test n'est inventé : une case « À » signifie
« faisable sans écriture, pas encore fait ».

## Légende

| État | Signification |
|---|---|
| **T+** | Testé, **positif** → constat existant (R1 à R7) |
| **T−** | Testé, **négatif** — le contrôle résiste, ne pas re-tester |
| **T±** | Testé partiellement : un chemin résiste, un autre reste ouvert |
| **À** | Faisable en lecture seule, **pas encore testé** — priorité |
| **É** | Exige une **écriture** (dépôt, envoi, modification) : accord préalable |
| **HS** | Hors périmètre, interdit par les règles, ou non testable sans risque |

Gravité : **C** critique, **É** élevée, **M** moyenne, **F** faible — *potentielle* quand le vecteur
n'est pas encore testé.

> **À lire avant les tableaux.** 100 vecteurs ne font pas 100 vulnérabilités. **Sept** sont
> confirmés (R1–R7). Les autres sont des hypothèses classées par rendement : la colonne « suite »
> dit quoi faire, pas ce qui est vrai.

---

## Partie A — 50 vulnérabilités critiques « classiques »

### A1. Authentification et session (1–10)

| # | Vecteur | Gr. | Point d'entrée | État | Preuve / suite |
|---|---|---|---|---|---|
| 1 | Injection SQL d'authentification | C | `Identification` | T− | Sonde `htl-test'` : même `Acces:1`, même structure, aucun message SQL. Non exhaustif (pas de time-based sur production). |
| 2 | Rejeu du couple challenge/réponse | C | `Authentification` | T− | Réponse liée au challenge de la session ; rejeu en vol refusé (`Acces:1`). |
| 3 | Fixation de session | É | `appelfonction/<v>/<session>/<no>` | T− | Session émise par le serveur, `no` chiffré AES avec clé négociée ; aucun cookie accepté du client. |
| 4 | Vol de session par l'URL | M | `?Session=` (fichiers), chemin d'API | T± | Le numéro de session d'un autre utilisateur ne suffit pas (404). Reste : journalisation proxy et `Referer` même-origine. |
| 5 | Énumération de comptes | M | `Identification` | T− | Identifiant réel et inexistant : refus identique, verrouillage identique. |
| 6 | Force brute du mot de passe | É | `Authentification` | T− | Verrouillage ~30 min après 4–5 échecs, y compris identifiants inexistants. Effet de bord : R6. |
| 7 | Second facteur contournable (PIN par défaut) | **C** | Dialogue « Mon code PIN » | **T+ R7** | `0000` accepté pour GALLOIS ; codes identiques par profil (1111/7777/9999). |
| 8 | Limite d'essais du PIN non persistante | É | Dialogue PIN | **T+ R7** | Compteur remis à 2 après rechargement + reconnexion. |
| 9 | Réinitialisation de mot de passe (jeton, énumération, empoisonnement) | C | Flux « mot de passe oublié » | À | Cartographier la page d'oubli en GET, sans soumettre d'adresse ; vérifier l'existence d'un jeton et sa durée. |
| 10 | Jeton de reconnexion automatique réutilisable | É | `localStorage.jetonConnexionAuto` | À | Vérifier sa durée, sa révocation à la déconnexion et s'il permet une connexion depuis un autre appareil. |

### A2. Contrôle d'accès (11–22)

| # | Vecteur | Gr. | Point d'entrée | État | Preuve / suite |
|---|---|---|---|---|---|
| 11 | BOLA sur la référence `membre` | C | `DernieresNotes`, `PageNotes` | T− | Référence d'un autre élève → `G:20` + session détruite ; `membre` ignoré côté élève. |
| 12 | BOLA sur une classe (professeur) | C | `ListeRessources` | T− | Classe 3C depuis SIMON → `G:20` + session détruite. |
| 13 | Forge d'une référence signée `<id>#<sig>` | C | Tous les objets | T− | Signature HMAC par utilisateur ; un caractère altéré → refus. |
| 14 | IDOR sur les fichiers (`FichiersExternes`) | É | Blob AES + `Session` | T− | Blob forgé/incrémenté, signature retirée → 404 ; autre session → 404. |
| 15 | IDOR sur les copies d'élèves | C | `TelechargerCopiesEleves`, `TravauxRendus`, `RecapDevoirRendu` | **À priorité** | Aucun test : récupérer deux copies de deux élèves (comptes de test) et substituer la référence en vol. Impact : copie notée d'autrui. |
| 16 | IDOR sur la messagerie (fil d'un autre) | C | `ListeMessages`, `ListeMessagerie`, `PreferenceMessagerie` | T± | Étiquette d'autrui → `G:3 Accès refusé` + session détruite. Le **fil** et les pièces jointes ne sont pas testés. |
| 17 | IDOR sur les appréciations d'un autre professeur | É | `ListeAvisProfesseurs`, `ListeAppreciations` | À | Un professeur peut-il lire/écrire l'appréciation d'un collègue ? Vérifier avec SIMON et JOLYA sur 4B. |
| 18 | Escalade verticale élève → fonctions du personnel | C | 284 fonctions | T− | `ListeEleves` → « droits insuffisants » ; `InfoMedicale` → session détruite. |
| 19 | AESH → élève non rattaché | C | `DernieresNotes` | T− | Référence d'un élève hors rattachement → `G:20` + session détruite. |
| 20 | AESH → annuaire nominatif | C | `ListeEleves` | T− | « Vos droits sont insuffisants », session conservée. |
| 21 | Escalade via le compte AED | C | `viescolaire.html` | HS | Compte refusé sur les deux instances : à signaler à l'organisateur, pas exploitable. |
| 22 | Accès direct aux espaces non publiés | M | `direction.html`, `infirmerie.html` | T+ **F** | `direction.html` → 200 « espace non publié » sans contenu (soft-404) ; les autres → 404. Aucune donnée. |

### A3. Injection et rendu (23–32)

| # | Vecteur | Gr. | Point d'entrée | État | Preuve / suite |
|---|---|---|---|---|---|
| 23 | XSS stockée (alertes, tchat, actualités) | C | `SaisieActualites`, messagerie | T− | Charges `<script>`, `<img onerror>`, CSS `@import` rendues en **nœuds texte**. |
| 24 | XSS stockée par le professeur vers les élèves (QCM) | **C** | `enonce`, `libelleHtml`, `feedback` de `SaisieQCM*` | **É priorité** | `enonce` échappé (`IE.jsx.str`) ; **`libelleHtml` et `feedback` n'ont pas été testés** et sont les seuls champs de QCM à visée HTML. |
| 25 | XSS DOM via `data-tooltip-html` | É | `Tooltip.attrHtml` (`innerHTML` sans échappement) | À | Puits réel, **aucune source trouvée** dans les bundles. Chercher une source : `AideContextuelleDyn`, aide en ligne, `SaisieURLPartenaire`. |
| 26 | XSS par fichier HTML déposé | **C** | Ressources pédagogiques (`FichiersExternes`) | **É priorité** | Le casier envoie `attachment` ; les ressources pédagogiques **non** (`.mp3`, `.jpg` sans `Content-Disposition`). Un `.html` déposé serait servi en `text/html` sans `attachment`. |
| 27 | XSS par URL partenaire (`javascript:`) | É | `SaisieURLPartenaire`, `SaisieURLPartenaireCDI` | É | Stockage d'un lien affiché aux élèves ; vérifier le schéma accepté. |
| 28 | Injection d'en-tête via nom de fichier | M | `Content-Disposition` | É | Nom contenant `"` ou CRLF ; nécessite un dépôt. |
| 29 | Injection HTML dans les e-mails | M | `SaisieMessage` (notification) | É | Le corps du message part-il en HTML non échappé dans l'e-mail ? |
| 30 | SSTI / lecture de fichier via PDF | C | `GenerationPDF`, `ExportLSUHtml`, `GenerationExportLSU` | É | Le moteur HTML→PDF reçoit des champs utilisateur (appréciations). Tester un champ `{{7*7}}` puis une balise `<iframe src=file://…>` avec accord. |
| 31 | Injection de formules (CSV/Excel) | M | Exports `ListeEleves`, `ExportQCM` | É | Un nom commençant par `=`/`+`/`@` s'exécute-t-il à l'ouverture de l'export ? |
| 32 | Injection SQL sur les fonctions métier | C | `appelfonction` | HS/À | Non testée en production : un time-based impose une charge. Probabilité faible (requêtes paramétrées, pas d'indice). |

### A4. Fichiers, désérialisation, SSRF (33–40)

| # | Vecteur | Gr. | Point d'entrée | État | Preuve / suite |
|---|---|---|---|---|---|
| 33 | Traversée de répertoire en lecture | C | `FichiersExternes/<blob>/<nom>` | T± | Blob et signature validés ; le **nom** n'a pas été testé (`..%2f`, `%00`). Test en lecture seule possible sur une URL légitime. |
| 34 | Traversée de répertoire en écriture | C | `SaisieCopieCDTSurDossier` | É | Nom de fichier contrôlé lors du dépôt. |
| 35 | Dépôt de webshell | C | Tout dépôt de fichier | HS | Interdit par le programme (exécution de code). |
| 36 | XXE sur les imports | É | `SaisieImportFichierProf`, `SaisieElevesGAEV` | É | Import CSV/XML : une entité externe est-elle résolue ? |
| 37 | Désérialisation .NET / ViewState | C | Pages ASP.NET | T− | **Aucun `__VIEWSTATE`** dans les pages ; SPA HTML/JS custom. Vecteur écarté. |
| 38 | SSRF (URL partenaire, PDF, import) | C | `SaisieURLPartenaire`, `GenerationPDF` | É | Faire résoudre une URL interne par le serveur. |
| 39 | Redirection ouverte | M | `URLSignataire`, `GenerationURLRecherchePartenaire` | À | Tester un paramètre d'URL en GET, sans suivre la redirection vers un domaine tiers. |
| 40 | Zip slip / archive malveillante | É | Imports | É | Nombreux imports de fichiers ; aucun test. |

### A5. Configuration, transport, cryptographie (41–50)

| # | Vecteur | Gr. | Point d'entrée | État | Preuve / suite |
|---|---|---|---|---|---|
| 41 | Clickjacking | M | Toutes les pages | **T+ R1** | Aucun `X-Frame-Options`, aucune CSP `frame-ancestors`. |
| 42 | CSP absente alors que les nonces sont émis | M | 7 pages | **T+ R5** | Nonce aléatoire présent, politique jamais transmise. |
| 43 | En-têtes de sécurité absents sur 404/500 | F | Réponses d'erreur | **T+ R5** | HSTS, `nosniff`, `Referrer-Policy` absents. |
| 44 | JSON servi en `text/html` | F | API | **T+** | `content-type: text/html` sur du JSON ; `nosniff` limite l'impact. |
| 45 | Cache de réponses personnalisées | F | API | **T+** | `no-cache` sans `private`/`no-store`, aucun `Vary`. |
| 46 | Divulgation de version | F | `server` | **T+ R3** | `PRONOTE 2026.2.7 Microsoft-HTTPAPI/2.0`. |
| 47 | TLS 1.3 non négocié | F | 443 | **T+** | TLS 1.2 seulement, suites fortes ; pas d'impact pratique. |
| 48 | Verbes HTTP dangereux | M | Racine / WebDAV | T± | `PUT` → **411** (et non 405) : le verbe n'est pas rejeté au bord. Aucun test avec corps (écriture). `DELETE` → 000. |
| 49 | COOP/COEP/CORP/`Permissions-Policy` absents | F | Toutes réponses | **T+** | Facilite XS-Leaks ; aucun impact démontré. |
| 50 | Inventaire des espaces par soft-404 | F | `*.html` | **T+** | Espace existant non publié → 200 ; nom inconnu → 404. |

---

## Partie B — 50 vecteurs issus d'exploits et de campagnes réelles

### B1. CVE et avis publiés (51–60)

| # | Vecteur | Gr. | Référence | État | Analyse dans notre contexte |
|---|---|---|---|---|---|
| 51 | Photos de profil accessibles sans autorisation | É | CVE-2025-69727 (PRONOTE < 2025.2.8) | T− | Version 2026.2.7 > seuil corrigé ; construction d'URL testée → 404. Non concerné. |
| 52 | Traversée de compte dans l'espace Parents | C | Avis PRONOTE.net 2011 | T− | Classe de défaut reproduite : référence d'un autre enfant → `G:20` + session détruite. |
| 53 | Vol d'identifiants par délégation d'authentification | É | Correctif client lourd, juin 2024 | HS | Client lourd hors périmètre web ; aucun mécanisme délégué observé. |
| 54 | RCE HTTP.sys (noyau) | C | CVE-2026-47291 | HS | Build Windows inconnu ; test interdit (RCE). |
| 55 | Déni de service HTTP/2 | M | CVE-2026-49160, -49788, -33096, -49787, CVE-2025-27473, CVE-2024-26219 | HS | HTTP/2 exposé, mais tout test = déni de service. Veille seulement. |
| 56 | RCE ASP.NET Core / Kestrel | C | CVE-2025-55315 | HS | La pile observée est HTTP.sys, pas Kestrel. |
| 57 | RCE Web Deploy | C | CVE-2025-53772 | HS | Aucun endpoint Web Deploy détecté (404). |
| 58 | Énumération de noms courts IIS (8.3) | M | Technique `~1` | HS | Balayage automatisé interdit ; aucune preuve manuelle. |
| 59 | Contrebande de requêtes HTTP | C | CL.TE / TE.CL | HS | Perturbe le service ; hors règles. |
| 60 | Empoisonnement / déception de cache | M | Chemins `.css`/`.js` sur pages authentifiées | À | Aucun CDN observé, mais tester `eleve.html/x.css` en GET et regarder le `Content-Type`/cache. |

### B2. Techniques d'exploitation web réelles (61–72)

| # | Vecteur | Gr. | Point d'entrée | État | Analyse |
|---|---|---|---|---|---|
| 61 | Injection d'en-tête `Host` | M | Toutes réponses | T− | `Host` forgé non reflété, pas de redirection ; resterait le flux « mot de passe oublié » (non testé). |
| 62 | Injection CRLF | M | Paramètres GET | À | `%0d%0a` dans un paramètre réfléchi ; aucun reflet connu à ce jour. |
| 63 | Redirection ouverte | M | Paramètre d'URL | À | Voir #39. |
| 64 | SSRF | C | URL partenaire, PDF | É | Voir #38. |
| 65 | XXE / signature SAML (ENT, GAR) | C | `ent.html`, `cas.html`, `saml.html` | À | **Endpoints SSO non cartographiés** : à tester en GET. Aucun SSO observé sur les pages publiques. |
| 66 | Contournement de signature SAML (XSW) | C | Fédération | HS | Pas d'endpoint SAML identifié ; hors périmètre si hébergé par un tiers. |
| 67 | `redirect_uri` OAuth | C | Fédération | HS | Aucun OAuth observé. |
| 68 | `alg:none` / `kid` sur JWT | C | Jetons | T− | Aucun JWT : ni cookie, ni `Bearer`, ni motif `eyJ`. |
| 69 | Introspection GraphQL | M | — | HS | Aucun endpoint GraphQL. |
| 70 | Pollution de prototype (`__proto__`) | M | Corps JSON `appelfonction` | À | Envoyer `__proto__` dans un appel `Navigation` et vérifier la réponse ; backend .NET, probabilité faible. |
| 71 | Affectation de masse de droits | C | `SaisieParametresUtilisateurBase` | É | Un professeur peut-il écrire ses propres drapeaux de droits ? Test avec accord, sur compte de test. |
| 72 | Race condition sur validation | M | `Saisie*` | É | Double soumission d'une même action ; impact métier, pas données. |

### B3. Logique métier et oracles (73–82)

| # | Vecteur | Gr. | Point d'entrée | État | Analyse |
|---|---|---|---|---|---|
| 73 | Orientation d'un autre élève | É | `SaisieOrientations` | É | Référence signée probablement vérifiée, à prouver. |
| 74 | Modification de notes d'un autre professeur | C | `SaisieNotes`, `SaisieAppreciation` | É | Interdit sans accord (atteinte aux données). |
| 75 | Absences/retards frauduleux | M | `SaisieAbsences` | É | Idem. |
| 76 | Contournement de la signature d'appel | M | `SaisieAbsencesGrille` | É | Idem. |
| 77 | Oracle par message d'erreur | F | `G:3` vs `G:20` | T± | Deux refus distincts observés (objet d'autrui / référence invalide) ; **aucune preuve** qu'ils distinguent « existe » de « inexistant ». |
| 78 | Oracle temporel sur l'authentification | F | `Authentification` | T± | 102 ms vs 199 ms sur deux requêtes, non concluant (bruit). |
| 79 | Rejeu du nonce `no` | M | `appelfonction` | À | Rejouer une requête identique et observer : `no` annoncé à usage unique, non vérifié formellement. |
| 80 | Déni de service par verrouillage | M | `Authentification` | **T+ R6** | 4–5 échecs bloquent ~30 min, par identifiant, sans CAPTCHA. |
| 81 | Déni de service par requête coûteuse | M | `GenerationPDF`, `ExportLSU` | É/HS | Interdit (charge). |
| 82 | Remplissage de stockage | F | Dépôts | HS | Interdit (dégradation). |

### B4. Chaînes et post-exploitation (83–92)

| # | Vecteur | Gr. | Chaîne | État | Analyse |
|---|---|---|---|---|---|
| 83 | Clickjacking → action métier | M | R1 | **T+ R1** | La session authentifiée est encadrable ; impact = action non consentie. |
| 84 | `tokenSAV` sans origine → login CSRF | M | R2 | **T+ R2** | `postMessage` accepté sans contrôle d'origine. |
| 85 | Mot de passe + PIN par défaut | **C** | R7 | **T+ R7** | Le second facteur n'ajoute rien si le PIN est resté au code de profil. |
| 86 | Persistance par appareil de confiance | É | R7 | **T+ R7** | Une fois le PIN franchi, l'attaquant enregistre son appareil. |
| 87 | Persistance par jeton mobile | C | `JetonAppliMobile` | À | Émettre un jeton depuis une session de test, vérifier sa durée et ses droits. |
| 88 | Vol de session par XSS | C | Si XSS trouvée | Conditionnel | Aucune XSS confirmée à ce jour (R7 excepté, sans lien). |
| 89 | Exfiltration via l'origine `swie` | M | Lien SEO `redirect.php` | HS | Domaine tiers, simple lien caché ; hors périmètre. |
| 90 | Mouvement latéral réseau | C | Hébergement | HS | Hors périmètre applicatif. |
| 91 | Accès aux exports LSU / sauvegardes | C | `ExportLSUHtml`, `GenerationExportLSU` | É | Vérifier qu'un élève ne peut pas déclencher un export complet. |
| 92 | Déchiffrement des blobs de fichiers | M | `getChaineChiffreeAES` | T− | Clé négociée par session ; blob lié à la session et à la signature serveur. |

### B5. SPA, client et techniques modernes (93–100)

| # | Vecteur | Gr. | Point d'entrée | État | Analyse |
|---|---|---|---|---|---|
| 93 | Secrets ou source maps dans les bundles | M | `/pronote/*.js` | T− | `.map` → 404 ; aucune clé en dur ; API names publiques (par design). |
| 94 | `postMessage` sans contrôle d'origine | M | R2 | **T+ R2** | Handler `messageTokenSAV`. |
| 95 | DOM clobbering | M | SPA | À | Aucun identifiant global influençable identifié ; à chercher dans le routeur. |
| 96 | XS-Leaks (COOP/CORP absents) | F | Toutes pages | À | Mesurer un oracle cross-site (présence de session) ; impact faible. |
| 97 | Service worker / cache empoisonné | M | Client | T− | **Aucun `serviceWorker`** dans les pages servies. |
| 98 | Clickjacking sur session ouverte | M | R1 extension | **T+ R1** | En-têtes absents aussi sur `eleve.html` authentifié et `mobile.eleve.html`. |
| 99 | Dépendance JS vulnérable | M | forge/lottie | HS | « Bibliothèque vulnérable sans preuve d'exploitabilité » = hors périmètre du programme. |
| 100 | Fuite de session par `Referer` | M | URL avec `Session=` | À | `Referrer-Policy: strict-origin-when-cross-origin` protège le cross-origin ; même origine = URL complète dans les journaux. |

---

## Synthèse : ce que le catalogue change

### Les 7 constats confirmés

| Réf. | Constat | Sévérité |
|---|---|---|
| R1 | Clickjacking (connexion + session authentifiée) | Moyenne |
| R2 | `postMessage` sans origine → `tokenSAV` | Faible |
| R3 | Version divulguée | Informatif |
| R4 | Dérivation SHA-256 unique + stockage réversible | Moyenne |
| R5 | CSP jamais transmise, en-têtes absents sur erreurs | Faible |
| R6 | Verrouillage de compte = déni de service | Faible |
| R7 | PIN par défaut + limite d'essais non persistante | Faible à Moyenne |

### Les 3 hypothèses qui pourraient dépasser tout le reste

1. **#24 — XSS stockée du professeur vers les élèves** via `libelleHtml` / `feedback` de QCM.
   C'est le seul chemin où un compte « de confiance » écrit du HTML destiné à être rendu chez des
   mineurs. Le champ `enonce`, lui, est échappé : la différence entre les deux traitements est
   précisément ce qu'il faut vérifier. **Nécessite une écriture** (créer un QCM de test).
2. **#26 — fichier `.html` servi sans `attachment`** comme ressource pédagogique. Si le dépôt
   l'accepte, c'est une XSS stockée dans l'origine de l'application, lue par tous les élèves de la
   classe. Le comportement est déjà prouvé pour les `.mp3`/`.jpg` ; il manque le dépôt `.html`.
   **Nécessite une écriture.**
3. **#15 — copies d'élèves** (`TelechargerCopiesEleves`). Une copie est un devoir noté : l'accès
   horizontal serait une atteinte directe aux données scolaires. **Lecture seule possible**, donc à
   faire en premier.

### Les 9 tests en lecture seule à faire maintenant

| # | Test | Pourquoi c'est sûr |
|---|---|---|
| 9 | Ouvrir la page « mot de passe oublié » | Aucune soumission, aucune adresse envoyée |
| 10 | Inspecter `jetonConnexionAuto` (durée, révocation) | Lecture du stockage local |
| 15 | Substituer une référence de copie entre deux élèves de test | Requête légitime réécrite, refus attendu |
| 16 | Ouvrir un fil de messagerie avec une référence d'autrui | Idem |
| 17 | Comparer les appréciations de SIMON et JOLYA sur 4B | Idem |
| 33 | Tester `..%2f` dans le **nom** d'une URL de fichier légitime | Lecture |
| 39 | Paramètre de redirection sur `URLSignataire` | Lecture, sans suivre |
| 65 | Chercher `ent.html`, `cas.html`, `saml.html` | GET seul |
| 79 | Rejouer une requête `Navigation` à l'identique | Deux octets identiques, aucune écriture |
| 87 | Appeler `JetonAppliMobile` | À valider : peut **créer** un jeton, donc à classer en écriture |

### Ce que les 100 vecteurs ne prouvent pas

- Aucun vecteur **C** n'est confirmé : les constats R1–R7 sont M/F. Le programme n'a pas encore livré
  de faille critique, et c'est une conclusion honnête, pas un échec de méthode.
- Les vecteurs **É** (24, 26, 34, 36, 38, 71, 73–76) sont les seuls susceptibles de changer la
  sévérité ; ils exigent une autorisation écrite de l'organisateur, car ils modifient des données.
- Les vecteurs **HS** (54–59, 66, 81, 82, 90) ne doivent **pas** être testés : ils violent les règles
  du programme (déni de service, exécution de code, balayage automatisé).
- La pile HTTP.sys ne peut pas être évaluée sans le build Windows ; aucune CVE n'est déclarable
  applicable à PRONOTE 2026.2.7 en l'état des publications connues.
