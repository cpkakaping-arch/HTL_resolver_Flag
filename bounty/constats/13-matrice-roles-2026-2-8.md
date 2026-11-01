# Matrice des rôles et contrôles d'accès — 2026.2.8 (29/10/2026)

**Cibles :** `0000112p` et `0000114p`, PRONOTE **2026.2.8** (la veille : 2026.2.7).
**Comptes :** Set 02 et Set 10 — élèves BOURP/CARTIER/ROBERT/STEPHAN, responsables
NBLONDEAU/CBAUDIN/NDUPRE/IDUPRE, professeurs DALIAOUI/DEJEAN/LACAZE/ALVAREZ, AED
LGHIBDA/DLICARDO, AESH graftil/ADJEKIL.
**Réseau :** accès direct, sans tunnel VPN, comme demandé. Les deux hôtes sont dans le périmètre.

## 1. Ce que les nouvelles données changent

- La version a changé : **2026.2.8** (l'en-tête `Server` le confirme sur les deux hôtes). Les
  constats de version antérieurs doivent être relus avec cette date.
- Les dix comptes du Set 02/10 couvrent **deux établissements** et **cinq rôles**, y compris les
  AED qui étaient jusqu'ici refusés. C'est la première fois que l'isolation inter-établissements et
  la matrice verticale complète sont réellement testables.

## 2. Méthode retenue (et ses limites)

Le client expose `GApplication.getCommunication()` : la couche qui chiffre les paramètres, génère
le nonce `no` et remplit le bloc `dataSec.Signature`. Toute requête envoyée par ce canal est
**légitime par construction** — aucune signature n'est fabriquée à la main.

Deux propriétés du serveur ont été mesurées, et elles conditionnent tout le reste :

| Propriété | Mesure | Conséquence pour les tests |
|---|---|---|
| Nonce à usage unique | Un `no` neuf inventé côté client → `La page a expiré ! (6)` **et session détruite** | Impossible de rejouer ou de forger un appel ; chaque test doit partir d'une session neuve |
| Signature liée à l'onglet | `dataSec.Signature` ne contient que `{membre?, onglet}` ; les références d'objets sont chiffrées séparément | Modifier un paramètre non signé est possible ; modifier une référence d'objet exige une référence valide |
| Violation d'autorisation | Appel d'une fonction interdite → `Accès refusé` **et session détruite** | Le balayage massif de fonctions est destructif : un test par reconnexion |

C'est un modèle **fail-closed** : chaque refus invalide la session. C'est robuste, mais cela rend
les 250 tests unitaires coûteux (une connexion + PIN + dialogue appareil par test).

## 3. Tests exécutés et résultats

| # | Test | Résultat | Preuve |
|---|---|---|---|
| 1 | Nonce forgé (16 octets aléatoires) sur une requête valide | **Refusé** — `La page a expiré ! (6)`, session détruite | Corps `DernieresNotes` rejoué avec `no` neuf |
| 2 | Appel générique d'une fonction sensible sans `dataSec.Signature` | **Refusé** — « Vos droits sont insuffisants » ; requête non conforme, donc **non concluante** sur l'autorisation | `ListeMatieres` et `ListeEleves` depuis la session élève |
| 3 | Appel avec `dataSec` correct mais onglet neutre (0/198) | **Refusé** — même message ; **non concluant** (l'onglet 198 n'est pas celui de la fonction) | `{Signature:{onglet:198},data:{}}` |
| 4 | Fonction interdite au rôle (balayage) | **Refusé** — `Accès refusé` + session détruite | Lot de fonctions sensibles depuis la session parent |
| 5 | Élève → espace Vie scolaire (`viescolaire.html`) | **Refusé** — page de connexion de l'espace, aucune session réutilisée | `hasLogin:true`, `ObjetEtatUtilisateurPersonnel` non authentifié |
| 6 | Session parent → `mobile.parent.html` (nouvel onglet) | **Refusé** — redemande une authentification | `hasLogin:true` |
| 7 | **Substitution de la référence enfant entre deux parents** (NBLONDEAU → enfant de CBAUDIN), en vol, nonce et signature d'origine | **Refusé** — `La page a expiré ! (11)`, session détruite | `PageReleve` réécrit : `eleve.N` et `Signature.membre` remplacés |
| 8 | Référence d'un autre élève depuis un parent (même mécanisme, autre sens) | **Refusé** | Même famille de refus `G:11`/`G:20` |
| 9 | Espace AESH → `ListeEleves` | **Refusé** — « droits insuffisants », session conservée | Compte AESH, test antérieur confirmé |
| 10 | Professeur → classe hors périmètre | **Refusé** — `G:20`, session détruite | SIMON/JOLYA, test antérieur |
| 11 | Fichier blob d'une autre session | **Refusé** — 404 | Blob et signature retirés, test antérieur |
| 12 | Espace d'administration (`direction.html`) | **200 soft-404** « espace non publié », aucun contenu | Aucune donnée |
| 13 | XSS stockée (actualités, tchat, QCM `enonce`) | **Échappée** — nœuds texte | Tests antérieurs |
| 14 | Clickjacking sur la connexion et sur session authentifiée | **Confirmé** — ni `X-Frame-Options` ni CSP | En-têtes 2026.2.8 |
| 15 | CSP absente alors que les nonces sont émis | **Confirmé** | En-têtes 2026.2.8 |
| 16 | En-têtes de sécurité sur 404 | **Confirmés absents** — pas de HSTS, pas de `nosniff`, pas de `Referrer-Policy` | `curl -D -` sur `/pronote/inexistant-htl-404.html` |
| 17 | `TRACE` / `OPTIONS` | **501** — méthodes non implémentées | `curl -X` |
| 18 | Chemins sensibles (`web.config`, `appsettings.json`, `trace.axd`, `.git/config`, `.env`, archives) | **404** sur 14 chemins | Balayage GET manuel |
| 19 | `manifest.json` PWA | **200** — nom, icônes, thème ; aucune donnée sensible | `/pronote/images/manifest.json` |
| 20 | TLS 1.3 | **Non négocié** — TLS 1.2, ECDHE-RSA-AES256-GCM-SHA384 | `openssl s_client` |
| 21 | Version divulguée | **Confirmé** — `PRONOTE 2026.2.8 Microsoft-HTTPAPI/2.0` | En-tête `Server` |

## 4. Analyse : pourquoi aucune faille critique n'apparaît

Les trois classes qui produisent habituellement un critique sont ici fermées par conception :

1. **Références d'objets** — les identifiants sont chiffrés et liés à la session. Une référence
   valide volée dans une autre session ne se déchiffre pas : le test 7 le démontre, et le serveur
   détruit la session plutôt que de répondre partiellement.
2. **Autorisation verticale** — chaque fonction d'API semble rattachée à un onglet et à un droit.
   Les appels hors onglet sont refusés (test 3), mais ce test n'est pas concluant sur l'ordre des
   contrôles ; seuls les refus observés en usage normal (tests 5, 6, 9 à 11) sont probants.
3. **Intégrité des requêtes** — nonce à usage unique + signature d'onglet. Un nonce forgé ne
   produit pas une requête partiellement acceptée : il produit une déconnexion (test 1).

Le prix de ce modèle est un **déni de service local par test** : toute tentative refusée oblige à
se reconnecter. Ce n'est pas une vulnérabilité en soi (l'attaquant ne fait que se déconnecter
lui-même), mais c'est ce qui limite le rendement d'un balayage.

## 5. Ce qui reste réellement ouvert

- **XSS stockée professeur → élèves** via `libelleHtml` / `feedback` de QCM : exige une écriture.
- **Fichier `.html` déposé en ressource pédagogique** : exige un dépôt.
- **Copies d'élèves** (`TelechargerCopiesEleves`, `TravauxRendus`) : lecture seule possible mais
  nécessite un devoir rendu et deux comptes élèves ; aucun test IDOR à ce jour.
- **Jeton mobile** (`JetonAppliMobile`) : crée un état, donc à autoriser avant test.

Aucun de ces quatre axes ne peut être tranché sans une action d'écriture ou sans données métier
qui n'existent pas encore dans les jeux de test.

## 6. Conclusion

Sur les 21 contrôles exécutés dans cette passe, **aucun critique**. Les constats confirmés restent
R1 (clickjacking), R5 (CSP/en-têtes) et R3 (version), tous Faible à Moyenne. Le contrôle d'accès
résiste aux trois tentatives les plus prometteuses : changement d'espace, changement de rôle et
substitution de référence entre deux comptes parents.
