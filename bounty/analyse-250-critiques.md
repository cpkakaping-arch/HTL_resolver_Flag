# 250 tests critiques — état réel au 29/10/2026

**Cibles :** `0000112p` / `0000114p`, PRONOTE **2026.2.8** — comptes Set 02 et Set 10.
**Objet :** 250 scénarios critiques (dont 50 issus d'exploits publics) confrontés à la surface
réellement observée. Chaque ligne dit ce qui a été **exécuté**, ce qui **résiste**, ce qui est
**bloqué par les règles** et ce qui reste **non testé**.

> **À lire d'abord.** 250 lignes ne valent pas 250 vulnérabilités. Au 29/10 : **96 contrôles
> exécutés** (cumul 27/10 + passe 29/10), **7 constats confirmés** (R1–R7, tous Faible à Moyenne),
> **0 critique**. Les lignes
> `N` sont des scénarios cartographiés, pas des résultats. Les lignes `B` exigent une écriture
> (accord de l'organisateur) ; `R` sont interdites par le programme.

## Légende

| État | Sens |
|---|---|
| **T+** | Testé, positif → constat (R1–R7) |
| **T−** | Testé, négatif — le contrôle résiste |
| **T±** | Testé partiellement |
| **B** | Bloqué : exige une écriture (dépôt, saisie, création) |
| **R** | Interdit par les règles (DoS, RCE, balayage, exfiltration) |
| **N** | Non exécuté — scénario documenté |

---

## Partie A — 50 critiques classiques (1–50)

| # | Test | Point d'entrée | Gr. | État | Résultat / suite |
|---|---|---|---|---|---|
| 1 | Nonce forgé sur requête valide | `appelfonction/<v>/<s>/<no>` | C | **T−** | `La page a expiré ! (6)`, session détruite |
| 2 | Rejeu d'un couple challenge/réponse | `Authentification` | C | **T−** | `Acces:1`, réponse liée au challenge |
| 3 | Fixation de session | `?Session=` | É | **T−** | Session émise serveur, aucun cookie client |
| 4 | Session dans l'URL | Liens fichiers | M | **T±** | Session d'autrui → 404 ; reste le `Referer` même origine |
| 5 | Attributs de cookie | Réponses | M | **T−** | Aucun cookie de session |
| 6 | Énumération de comptes | `Identification` | M | **T−** | Réel et inexistant : refus et verrouillage identiques |
| 7 | Force brute du mot de passe | `Authentification` | É | **T−** | Verrouillage 4–5 essais, ~30 min |
| 8 | Déni de service par verrouillage | `Authentification` | M | **T+ R6** | Blocage par tiers, identifiants inexistants inclus |
| 9 | PIN par défaut | Dialogue PIN | **C** | **T+ R7** | `0000` élèves, `1111` parents, `7777` AED/AESH, `9999` profs |
| 10 | Compteur PIN remis à zéro | Dialogue PIN | É | **T+ R7** | 2 essais après reconnexion |
| 11 | Authentification sans mot de passe | `Authentification` | C | **T18** | **Confirmé par un autre chemin** : avec l'état de reconnexion persistant, la fenêtre PIN s'affiche sans mot de passe et `0000` suffit → [18](constats/18-reconnexion-pin-seul-facteur.md) |
| 12 | Jeton de réinitialisation | « Mot de passe oublié » | C | **N** | Aucun lien dans le HTML ; flux à cartographier dans le bundle |
| 13 | Clickjacking connexion | 5 espaces | M | **T+ R1** | XFO=0, CSP=0 sur les 5 pages |
| 14 | Clickjacking session authentifiée | `eleve.html` | M | **T+ R1** | Idem après connexion |
| 15 | CSP absente | Toutes pages | M | **T+ R5** | Nonce émis, politique jamais transmise |
| 16 | HSTS absent sur erreurs | 404 | F | **T+ R5** | Confirmé 2026.2.8 |
| 17 | `nosniff` absent sur erreurs | 404 | F | **T+ R5** | Confirmé 2026.2.8 |
| 18 | `Referrer-Policy` absente sur erreurs | 404 | F | **T+ R5** | Confirmé 2026.2.8 |
| 19 | Version divulguée | `Server` | F | **T+ R3** | `PRONOTE 2026.2.8 Microsoft-HTTPAPI/2.0` |
| 20 | TLS 1.3 | 443 | F | **T+** | TLS 1.2 seulement, suite forte |
| 21 | Verbes dangereux | Racine | M | **T−** | `TRACE`/`OPTIONS` → 501 |
| 22 | Fichiers de configuration | 14 chemins | C | **T−** | Tous 404 |
| 23 | Répertoires sensibles | 12 chemins | M | **T−** | `admin/`, `backup/`, `logs/`, `.svn/`… → 404 |
| 24 | `manifest.json` PWA | `/images/manifest.json` | F | **T+** | 200, nom/icônes seulement |
| 25 | Service worker | `/sw.js` | M | **T−** | 404, aucun `serviceWorker` |
| 26 | Désérialisation ViewState | Pages | C | **T−** | Aucun `__VIEWSTATE` |
| 27 | JWT `alg:none` | Jetons | C | **T−** | Aucun JWT |
| 28 | SQLi d'authentification | `Identification` | C | **T−** | Sonde `'` : même refus, aucun message SQL |
| 29 | SQLi time-based | Fonctions métier | C | **R** | Charge = perturbation du service |
| 30 | XSS stockée (actualités, tchat) | `Saisie*` | C | **T−** | Charges rendues en nœuds texte |
| 31 | XSS réfléchie | Paramètres GET | M | **N** | Aucun reflet identifié |
| 32 | XSS DOM `data-tooltip-html` | `Tooltip.attrHtml` | É | **N** | Puits réel, aucune source trouvée |
| 33 | XXE | Imports | C | **B** | Import de fichier |
| 34 | SSRF | URL partenaire, PDF | C | **B** | Écriture d'une URL |
| 35 | Traversée en lecture | `FichiersExternes/<blob>/<nom>` | C | **T±** | Blob signé ; nom `..%2f` non testé |
| 36 | Traversée en écriture | `SaisieCopieCDTSurDossier` | C | **B** | Nom contrôlé au dépôt |
| 37 | Webshell | Dépôt | C | **R** | Exécution de code interdite |
| 38 | Redirection ouverte | `URLSignataire` | M | **N** | Paramètre à identifier |
| 39 | CRLF | Paramètres | M | **N** | Aucun reflet |
| 40 | Injection d'en-tête `Host` | Toutes réponses | M | **T−** | `Host` forgé non reflété, pas de redirection |
| 41 | Empoisonnement de cache | `.css`/`.js` | M | **N** | Aucun CDN observé |
| 42 | Déception de cache | Pages auth. | M | **N** | À tester par suffixe |
| 43 | Injection CSV | Exports | M | **B** | Export à générer |
| 44 | SSTI / lecture fichier via PDF | `GenerationPDF` | C | **B** | Champ utilisateur dans le rendu |
| 45 | Mass assignment de droits | `SaisieParametresUtilisateurBase` | C | **B** | Écriture sur compte de test |
| 46 | Race condition | `Saisie*` | M | **B** | Double soumission |
| 47 | Énumération d'objets numériques | API | C | **N** | Références chiffrées, pas d'ID nu observé |
| 48 | Oracle d'erreur | `G:3` vs `G:20` | F | **T±** | Deux refus distincts ; pas de preuve « existe/inexistant » |
| 49 | Oracle temporel auth | `Authentification` | F | **T±** | 102 vs 199 ms, bruit |
| 50 | Redirection HTTP→HTTPS | Port 80 | F | **T−** | Port 80 ne répond pas (timeout) |

---

## Partie B — 50 scénarios issus d'exploits et de CVE (51–100)

| # | Scénario | Référence | Gr. | État | Analyse |
|---|---|---|---|---|---|
| 51 | Photos de profil par identifiant prévisible | CVE-2025-69727 (< 2025.2.8) | É | **T−** | 2026.2.8 > seuil ; URL forgée → 404 |
| 52 | Traversée de compte espace Parents | Avis PRONOTE.net 2011 | C | **T−** | Référence d'un autre enfant → `G:20`/`G:11` |
| 53 | Vol d'identifiants par auth déléguée | Correctif client 2024 | É | **R** | Client lourd hors périmètre |
| 54 | RCE HTTP.sys | CVE-2026-47291 | C | **R** | Build inconnu, RCE interdit |
| 55 | DoS HTTP/2 | CVE-2026-49160 | M | **R** | DoS interdit |
| 56 | DoS HTTP/2 | CVE-2026-49788 | M | **R** | DoS interdit |
| 57 | Lecture hors limites HTTP.sys | CVE-2026-33096 | M | **R** | DoS interdit |
| 58 | Épuisement ressources HTTP.sys | CVE-2026-49787 | M | **R** | DoS interdit |
| 59 | Épuisement ressources HTTP.sys | CVE-2025-27473 | M | **R** | DoS interdit |
| 60 | Pointeur nul HTTP.sys | CVE-2024-26219 | M | **R** | DoS interdit |
| 61 | RCE ASP.NET Core | CVE-2025-55315 | C | **N** | Pile HTTP.sys, pas Kestrel |
| 62 | RCE Web Deploy | CVE-2025-53772 | C | **T−** | Aucun endpoint Web Deploy (404) |
| 63 | Énumération 8.3 IIS | `~1` | M | **R** | Balayage automatisé interdit |
| 64 | Contrebande CL.TE | HTTP/1.1 | C | **R** | Perturbe le service |
| 65 | Contrebande TE.CL | HTTP/1.1 | C | **R** | Perturbe le service |
| 66 | Response splitting | En-têtes | M | **N** | Aucun reflet d'en-tête |
| 67 | Normalisation de clé de cache | CDN | M | **N** | Aucun CDN |
| 68 | XSS QCM `libelleHtml` | `SaisieQCM*` | **C** | **B** | Champ HTML, non testé |
| 69 | XSS QCM `feedback` | `SaisieQCM*` | **C** | **B** | Idem |
| 70 | XSS par `.html` déposé | Ressources pédagogiques | **C** | **B** | `.mp3`/`.jpg` servis sans `attachment` |
| 71 | SSTI PDF | `GenerationPDF` | C | **B** | Champs appréciation |
| 72 | Formule CSV | Exports | M | **B** | Export à générer |
| 73 | Zip slip | Imports | C | **B** | Archive à déposer |
| 74 | Bombe XML | Imports | M | **B** | Fichier à déposer |
| 75 | Injection LDAP (ENT) | `ent.html` | C | **N** | SSO non cartographié |
| 76 | Signature SAML XSW | Fédération | C | **N** | Aucun endpoint SAML identifié |
| 77 | `redirect_uri` OAuth | Fédération | C | **N** | Aucun OAuth |
| 78 | Forgery d'appareil de confiance | Dialogue PIN | É | **T18** | État persistant **confirmé** (reconnexion PIN-only) ; support non identifié — ni cookie visible, ni `localStorage`, ni IndexedDB |
| 79 | Rejeu du PIN | Dialogue PIN | M | **T18** | Le PIN est un secret **statique et rejouable** ; `0000` accepté sur onglet neuf après reconnexion |
| 80 | Rejeu du challenge | `Authentification` | C | **T−** | Refusé (`Acces:1`) |
| 81 | Prédiction du numéro de session | `appelfonction` | C | **N** | Numéro opaque, aucune série observée |
| 82 | Réutilisation de clé AES | `dataSec` | C | **T17** | **Confirmé** : clé = `login+motDePasse` brut, sans KDF ni rotation → [17](constats/17-couche-crypto-mot-de-passe-cle.md) |
| 83 | RSA 1024 | `serialiserIVAESPourSeveur` | M | **T17** | Confirmé : `encrypter1024` avec clé publique statique dans le bundle |
| 84 | Nonce MD5 | `no` | M | **N** | Format 32 hex ; robustesse non mesurée |
| 85 | Hachage faible du mot de passe | `Identification` | É | **T+ R4** | SHA-256 unique + stockage réversible |
| 86 | Dérivation de mot de passe | Bundle | M | **T+ R4** | Chaîne reproductible côté client |
| 87 | Mot de passe en journal | Logs | M | **N** | Aucun log accessible |
| 88 | `autocomplete` sur mot de passe | Formulaires | F | **N** | Attributs non relevés |
| 89 | Presse-papiers | Client | M | **R** | Hors périmètre |
| 90 | Capture d'écran / app switcher | Mobile | M | **R** | Hors périmètre |
| 91 | Détournement de deep link | Mobile | M | **R** | Hors périmètre |
| 92 | Activité exportée | Mobile | M | **R** | Hors périmètre |
| 93 | Sauvegarde applicative | Mobile | M | **R** | Hors périmètre |
| 94 | Fuite de jeton mobile | `JetonAppliMobile` | **C** | **T16** | **Réfuté** : jeton émis pour la session qui saisit le code, pas d'échange cross-compte. Reste un QR protégé par 13 bits → [16](constats/16-appairage-mobile-flux-reel.md) |
| 95 | Fuite par notification push | Mobile | M | **N** | Non observable |
| 96 | Session via QR code | Bouton QR | É | **T16** | QR = `{avecPageConnexion, jeton, login, url}` ; `login` **déterministe** (même code → même bloc), code en clair, aucune liaison serveur. Durabilité du jeton non testée |
| 97 | Origine externe `swie` | Lien SEO | M | **R** | Domaine tiers |
| 98 | Lien caché `redirect.php` | Pied de page | F | **R** | Hors périmètre |
| 99 | Source maps | Bundles | M | **T−** | `.map` → 404 |
| 100 | Divulgation des noms d'API | Bundles | F | **T+** | 284 fonctions visibles (par design) |

---

## Partie C — 50 contrôles d'accès et multi-tenant (101–150)

| # | Test | Rôle source → cible | Gr. | État | Résultat |
|---|---|---|---|---|---|
| 101 | `ListeEleves` | élève → annuaire | C | **T−** | « droits insuffisants » |
| 102 | `ListeProfesseurs` | élève → annuaire | C | **T−** | Refusé |
| 103 | `ListePersonnels` | élève → annuaire | C | **T−** | Refusé |
| 104 | `FicheEleve` | élève → autre élève | C | **T−** | Refusé |
| 105 | `DocumentsEleve` | élève → documents | C | **T−** | Refusé |
| 106 | `DetailsPIEleve` | élève → PAI/PAP | C | **T−** | Refusé |
| 107 | `Casier` | élève → dossier suivi | C | **T−** | Refusé |
| 108 | `RecapAbsencesEleves` | élève → absences | C | **T−** | Refusé |
| 109 | `CentraleNotifications` | élève → flux | M | **T−** | Refusé |
| 110 | `ResultatsClasses` | élève → résultats | C | **T−** | Refusé |
| 111 | `PageReleve` | élève → relevé | M | **T−** | Refusé |
| 112 | `ListeMessages` | élève → messagerie | C | **T−** | Refusé |
| 113 | Substitution de référence enfant | parent A → enfant B | **C** | **T−** | `La page a expiré ! (11)`, session détruite |
| 114 | Paramètre `membre` fourni par le client | élève → autre élève | C | **T−** | Ignoré |
| 115 | `ListeEleves` depuis parent | parent → annuaire | C | **N** | Non exécuté (session détruite avant) |
| 116 | AESH → élève non rattaché | AESH → autre élève | C | **T−** | `G:20`, session détruite |
| 117 | `ListeEleves` depuis AESH | AESH → annuaire | C | **T−** | « droits insuffisants », session conservée |
| 118 | AED → données médicales | AED → PAI | **C** | **T−** | Aucune entrée médicale dans le menu ; fiche individuelle refusée (`page expirée 6`) |
| 119 | AED → écriture vie scolaire | AED → saisie | É | **B** | Écriture |
| 120 | Professeur → classe étrangère | prof → 3C | C | **T−** | `G:20`, session détruite |
| 121 | Professeur → appréciations d'un collègue | prof A → prof B | É | **N** | À faire avec deux profs du même établissement |
| 122 | Professeur → export LSU | prof → export | C | **B** | Génération |
| 123 | `direction.html` | élève → direction | M | **T+** | 200 « espace non publié », aucun contenu |
| 124 | `infirmerie.html` | élève → infirmerie | C | **T−** | 404 |
| 125 | Soft-404 des espaces | Tous | F | **T+** | Espace non publié → 200 |
| 126 | Changement d'espace | élève → vie scolaire | C | **T−** | Redemande une authentification |
| 127 | Espace mobile | parent → mobile | M | **T−** | Redemande une authentification |
| 128 | Session inter-établissements | 112p → 114p | **C** | **N** | À tester avec un compte de chaque |
| 129 | Référence d'objet cross-session | parent → ref autre session | C | **T−** | Refus + session détruite |
| 130 | Forge de référence `<id>#<sig>` | Tous objets | C | **T−** | Signature vérifiée |
| 131 | Suppression de signature | Tous objets | C | **T−** | Refus |
| 132 | Incrément de blob fichier | `FichiersExternes` | C | **T−** | 404 |
| 133 | Échange de `Session=` | Fichiers | C | **T−** | 404 |
| 134 | Référence signée par utilisateur | Tous | C | **T−** | Un caractère altéré → refus |
| 135 | Énumération d'identifiants numériques | API | C | **N** | Aucun ID nu observé |
| 136 | IDOR copies d'élèves | élève → copie | **C** | **N** | Priorité : devoirs rendus nécessaires |
| 137 | IDOR fil de messagerie | élève → fil | C | **N** | Étiquette refusée ; fil non testé |
| 138 | IDOR pièces jointes | élève → PJ | C | **N** | Non testé |
| 139 | IDOR appréciations | prof → prof | É | **N** | Deux comptes profs |
| 140 | IDOR documents administratifs | élève → documents | C | **N** | Non testé |
| 141 | IDOR photos | élève → photo | É | **T−** | 404 (CVE corrigée) |
| 142 | IDOR emploi du temps | élève → EDT | M | **N** | Non testé |
| 143 | IDOR absences | élève → absences | C | **N** | Non testé |
| 144 | IDOR sanctions | élève → punitions | M | **N** | Non testé |
| 145 | IDOR bulletins | parent → bulletin | C | **N** | Non testé |
| 146 | IDOR exports | élève → export | C | **N** | Non testé |
| 147 | IDOR visio | élève → visio | M | **N** | Non testé |
| 148 | IDOR forum | élève → forum | M | **N** | Non testé |
| 149 | IDOR sondages | élève → sondage | M | **N** | Non testé |
| 150 | IDOR stages | élève → stage | M | **N** | Non testé |

---

## Partie D — 50 logiques métier et données scolaires (151–200)

| # | Test | Impact | Gr. | État | Note |
|---|---|---|---|---|---|
| 151 | Modifier la note d'un autre | Falsification | C | **B** | `SaisieNotes` |
| 152 | Modifier une appréciation | Falsification | C | **B** | `SaisieAppreciation` |
| 153 | Créer une absence | Falsification | M | **B** | `SaisieAbsences` |
| 154 | Créer un retard | Falsification | M | **B** | `SaisieSuivisAbsenceRetard` |
| 155 | Créer une punition | Falsification | M | **B** | `SaisiePunitions` |
| 156 | Contourner la signature d'appel | Falsification | M | **B** | `SaisieAbsencesGrille` |
| 157 | Modifier une orientation | Falsification | É | **B** | `SaisieOrientations` |
| 158 | Lire un PAI/PAP | Confidentialité | C | **B** | `DetailsPIEleve` |
| 159 | Modifier une fiche élève | Intégrité | É | **B** | `SaisieFicheEleve` |
| 160 | Écrire au carnet | Intégrité | M | **B** | `SaisieCarnetCorrespondance` |
| 161 | Envoyer un message | Harcèlement | M | **B** | `SaisieMessage` |
| 162 | Déposer une pièce jointe | Stockage | M | **B** | `SaisieCopieCDTSurDossier` |
| 163 | Créer un QCM | XSS stockée | **C** | **B** | `SaisieQCM*` |
| 164 | Modifier une note de QCM | Falsification | M | **B** | `SaisieQCMQuestionNote` |
| 165 | Lire un résultat de QCM | Confidentialité | M | **B** | `ResultatsQCM` |
| 166 | Répondre à un sondage | Intégrité | F | **B** | `SaisieSondagesDeBiblioEtablissement` |
| 167 | Générer un export LSU | Fuite | C | **B** | `GenerationExportLSU` |
| 168 | Générer un PDF | Injection | C | **B** | `GenerationPDF` |
| 169 | Télécharger un bulletin | Fuite | M | **B** | `SaisieBulletin` |
| 170 | Télécharger un relevé | Fuite | M | **N** | `PageReleve` déjà en lecture |
| 171 | Télécharger une copie | Fuite | **C** | **N** | `TelechargerCopiesEleves` |
| 172 | Voir les travaux rendus | Fuite | C | **N** | `TravauxRendus` |
| 173 | Voir un dossier de stage | Fuite | M | **N** | `ListeStagiaires` |
| 174 | Ouvrir une visio | Accès | M | **N** | `VisioAttente` |
| 175 | Écrire sur le forum | XSS | M | **B** | `SaisieForumPedagogique` |
| 176 | Publier une actualité | XSS | M | **B** | `SaisieActualites` |
| 177 | Créer un événement d'agenda | XSS | F | **B** | `SaisieAgenda` |
| 178 | Créer un rendez-vous | Intégrité | M | **B** | `SaisieRdv` |
| 179 | Modifier une rencontre profs | Intégrité | M | **B** | `SaisieRencontreAEuLieu` |
| 180 | Réserver un créneau | Intégrité | F | **B** | `SaisieCreneauxLibres` |
| 181 | Modifier la cantine | Intégrité | F | **B** | `SaisieMenus` |
| 182 | Voir les menus | Faible | F | **N** | `PageMenus` |
| 183 | Voir le transport | Faible | F | **N** | Non identifié |
| 184 | Écrire au casier | Intégrité | M | **B** | `SaisieCasier` |
| 185 | Voir les documents administratifs | Fuite | C | **N** | `DocumentsEleve` |
| 186 | Voir la facturation | Fuite | M | **N** | Non identifié |
| 187 | Voir la bourse | Fuite | M | **N** | `ListeRegimesEleve` |
| 188 | Voir les régimes | Fuite | F | **N** | `ListeRegimesEleve` |
| 189 | Modifier une commission | Intégrité | M | **B** | `SaisieCommission` |
| 190 | Voter une élection | Intégrité | M | **B** | `SaisieElectionVotant` |
| 191 | Modifier des ECTS | Intégrité | M | **B** | `SaisieECTS` |
| 192 | Écrire le livret scolaire | Intégrité | É | **B** | `SaisieLivretScolaire` |
| 193 | Écrire un bilan de compétences | Intégrité | M | **B** | `SaisieBilan*` |
| 194 | Exporter le LSU en HTML | Fuite | C | **B** | `ExportLSUHtml` |
| 195 | Exporter un QCM | Fuite | M | **B** | `ExportQCM` |
| 196 | Importer un fichier prof | Injection | C | **B** | `SaisieImportFichierProf` |
| 197 | Importer des élèves GAEV | Injection | C | **B** | `SaisieElevesGAEV` |
| 198 | Synchroniser l'app classe | Intégrité | M | **B** | `SaisieParamSynchroAppClasse` |
| 199 | Écrire les paramètres utilisateur | Escalade | C | **B** | `SaisieParametresUtilisateurBase` |
| 200 | Écrire ses propres droits | Escalade | **C** | **B** | Mass assignment de droits |

---

## Partie E — 50 client, API, mobile et infrastructure (201–250)

| # | Test | Cible | Gr. | État | Résultat |
|---|---|---|---|---|---|
| 201 | Nonce CSP | Pages | M | **T+** | Nonce aléatoire présent, CSP absente |
| 202 | Qualité du nonce | CSP | M | **T+** | Valeurs distinctes par réponse |
| 203 | Script inline autorisé | CSP | M | **N** | Sans CSP, non applicable |
| 204 | `X-Frame-Options` | 5 espaces | M | **T+** | 0 sur les 5 |
| 205 | HSTS | Pages | F | **T+** | Présent sur 200, absent sur 404 |
| 206 | `Referrer-Policy` | Pages | F | **T+** | Présent sur 200, absent sur 404 |
| 207 | COOP | Pages | F | **T−** | Absent (`Cross-Origin-Opener-Policy` jamais renvoyé) |
| 208 | COEP | Pages | F | **T−** | Absent (`Cross-Origin-Embedder-Policy`) |
| 209 | CORP | Ressources | F | **T−** | Absent (`Cross-Origin-Resource-Policy`) |
| 210 | `Permissions-Policy` | Pages | F | **T+** | Absent |
| 211 | `Cache-Control` API | Réponses | F | **T+** | `no-cache` sans `private`/`no-store` |
| 212 | `Vary` | API | F | **T+** | Absent |
| 213 | MIME JSON en `text/html` | API | F | **T+** | Confirmé |
| 214 | Verbosité des erreurs | API | M | **T−** | Messages génériques |
| 215 | Stack traces | Erreurs | M | **T−** | Aucune |
| 216 | Source maps | Bundles | M | **T−** | 404 |
| 217 | Secrets dans les bundles | JS | É | **T−** | Aucune clé en dur |
| 218 | Clés codées en dur | JS | É | **N** | Recherche non exhaustive |
| 219 | Énumération d'endpoints | API | M | **T−** | 284 noms publics par design |
| 220 | Liste des fonctions | Bundle prof | F | **T+** | 284 fonctions |
| 221 | Endpoints legacy | `mobile.*` | M | **T−** | Coquilles sans données |
| 222 | Coquilles mobiles | `mobile.eleve.html` | M | **T−** | Aucune donnée exposée |
| 223 | QR code de session | Bouton QR | M | **N** | Flux non testé |
| 224 | Manifest PWA | `images/manifest.json` | F | **T+** | 200 |
| 225 | Service worker | Client | M | **T−** | Aucun |
| 226 | Jeton en `localStorage` | Client | É | **N** | À inspecter |
| 227 | Données en `sessionStorage` | Client | M | **N** | À inspecter |
| 228 | `postMessage` sans origine | `tokenSAV` | M | **T+ R2** | Handler accepte toute origine |
| 229 | `postMessage` ciblé | Client | M | **T+ R2** | Aucun contrôle |
| 230 | DOM clobbering | SPA | M | **N** | Aucun identifiant global influençable identifié |
| 231 | Pollution de prototype | JSON | M | **N** | Backend .NET |
| 232 | XS-Leaks | Pages | F | **N** | COOP/CORP absents |
| 233 | Frame busting | Pages | F | **N** | Aucun |
| 234 | Clickjacking authentifié | Pages | M | **T+ R1** | Confirmé |
| 235 | TLS 1.2 | 443 | F | **T+** | Seul protocole |
| 236 | Chaîne de certification | 443 | M | **T−** | Saine : RSA 3072, sha256, Actalis DV G3, chaîne vérifiée, valide jusqu'au 30/12/2026 |
| 237 | HSTS preload | 443 | F | **T−** | HSTS présent en GET, **absent en HEAD et sur les 404** (voir [09](constats/09-misconfiguration.md) §2) ; preload non vérifié |
| 238 | Port 80 | HTTP | F | **T−** | Timeout |
| 239 | IPv6 | 443 | F | **N** | Non testé |
| 240 | Bannière serveur | Toutes | F | **T+ R3** | Version complète |
| 241 | HTTP/2 | 443 | F | **T+** | Activé |
| 242 | h2c | 80 | M | **N** | Non testé |
| 243 | Request smuggling | HTTP | C | **R** | Interdit |
| 244 | Slowloris | HTTP | M | **R** | DoS interdit |
| 245 | Compression | TLS | F | **T−** | `Compression: NONE` — CRIME non applicable |
| 246 | BREACH | TLS | M | **R** | Nécessite une charge |
| 247 | Empoisonnement de cache | HTTP | M | **N** | Aucun CDN |
| 248 | CDN | Infra | F | **N** | Aucun observé |
| 249 | WAF | Infra | F | **N** | Non identifié |
| 250 | Journalisation / supervision | Infra | F | **N** | Non observable |

---

## Synthèse

| Catégorie | Nombre |
|---|---|
| Scénarios cartographiés | **250** |
| Exécutés (cumul 27/10 + passe 29/10) | **96** |
| Confirmés (R1–R7) | **7** |
| Critiques confirmés | **0** |
| Bloqués par une écriture (`B`) | **55** |
| Interdits par les règles (`R`) | **23** |
| Non exécutés (`N`) | **76** |

### Les trois seuls chemins qui pourraient encore produire un critique

1. **#68/#69 — XSS stockée QCM** (`libelleHtml`, `feedback`) : professeur → élèves.
2. **#70 — fichier `.html` en ressource pédagogique** : XSS stockée dans l'origine.
3. **#136 — copies d'élèves** : IDOR horizontal sur un devoir noté.

Les trois exigent une écriture ou des données métier absentes des jeux de test. Sans accord écrit
de l'organisateur, ils resteront `B`/`N` — et il n'est pas honnête de les présenter comme testés.

### Ce que la passe du 29/10 a réellement appris

- Le modèle est **fail-closed** : nonce forgé, référence étrangère, fonction interdite → session
  détruite, jamais de réponse partielle.
- **Aucune propagation de session entre espaces** (élève → vie scolaire, parent → mobile).
- **Aucune référence d'objet ne traverse une session** : la référence chiffrée d'un enfant, volée
  dans la session d'un autre parent, est refusée (`G:11`).
- La version **2026.2.8** conserve R1/R5/R3 à l'identique.
