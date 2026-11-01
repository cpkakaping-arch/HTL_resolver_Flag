# Contrôle d'accès — professeur (0000114p), AESH (0000112p) et fichiers servis

Journal des tests du 27/10 en soirée. Trois volets : le périmètre réel des comptes professeurs sur
`0000114p`, l'exercice du droit AESH `consulterDonneesAdministrativesAutresEleves` sur `0000112p`, et
la vérification des en-têtes de service des fichiers.

## 1. Professeur sur 0000114p — périmètre et références

### 1.1 Périmètre réel des deux comptes

Menu « Liste des élèves » (onglet 105) → fonction `listeClassesGroupes` :

| Compte | Classes retournées par le serveur |
|---|---|
| SIMON Amandine | 4A, 4B, 5A, 5B, 5D, 6B |
| JOLY Andrea | 3C, 4B, 4C, 4D, 5B (+ groupes `60#…` 3C(1), 4C(1), 4D(1)) |

Le jeu de classes est bien **calculé côté serveur** par compte : les deux professeurs ne voient pas
les mêmes classes, et l'interface ne propose que celles-là (aucune classe hors périmètre dans les
sélecteurs, y compris le filtre « Observations » qui n'expose que ces mêmes classes).

### 1.2 Les références d'objets sont signées **par utilisateur**

Même classe, deux comptes, deux références différentes :

```
4B vue par SIMON : 23#p-3RGf6q4_VnnCmSm-PG8TUAPX04672BYhH4W8ZaFcI
4B vue par JOLYA : 23#z1ejXylixvoOQCTyO8fgZVhITTfaoaq11GmXepS1cU8
```

La signature n'est donc pas globale à l'objet : elle est liée au compte (et/ou à la session). C'est
un point solide, cohérent avec l'impossibilité de forger une référence (`<numéro>#<HMAC>`).

### 1.3 Test BOLA : référence de classe étrangère → refus *fail-closed*

Méthode : **réécriture en vol** d'une requête légitime (`ListeRessources`, onglet 105) depuis la
session **SIMON**, en substituant la référence de la classe **3C** (classe de JOLYA, jamais
enseignée par SIMON). La réécriture a été tracée côté client (`classeOrigine: 4A`, envoi de la
référence 3C).

```
→ {"Erreur":{"G":20,"Titre":"La page a expiré ! (11)","Message":""}}   puis session détruite
   (« Vous avez été déconnecté »)
```

**Aucune donnée de la classe 3C n'est revenue** : le serveur refuse la référence hors périmètre et
invalide la session. Contrôle effectif — pas de rupture de contrôle d'accès vertical/horizontal sur
ce vecteur.

### 1.4 Données exposées par « Liste des élèves » (professeur)

`ListeRessources` renvoie, pour chaque élève de la classe (25 élèves en 4A) :
`nom`, `prenoms`, `neLe` (date de naissance), `sexe`, `regime`, `entree`, `option1`, `option2`,
`email`, `rattacheA`, `listeProjets`, `listeAttestations`. Les colonnes affichées comprennent
« Né(e) le », « Sexe », « Adresse », « E-mail », « Entrée », « Sortie ».

À signaler au client comme **question de paramétrage**, sans en faire une vulnérabilité : la date de
naissance et l'adresse e-mail des élèves (mineurs) sont visibles par tout enseignant sur ses classes.
Ce périmètre est cohérent avec le réglage de l'établissement — à confirmer, mais un annuaire réduit
au nom/classe suffirait à la plupart des usages pédagogiques.

### 1.5 Surfaces « établissement » visibles par un professeur (à confirmer auprès du client)

La page d'accueil professeur expose des widgets transverses : « Cours non assurés des professeurs »,
« Absences des personnels », « Exclusions et mesures conservatoires », « Liste des responsables »,
« Liste des professeurs », « Trombinoscope des personnels ». Ces blocs relèvent normalement de la vie
scolaire ; leur présence pour un compte professeur dépend de la configuration d'établissement
(onglets autorisés). **Aucune donnée nominative n'en a été extraite** : constaté sans exploitation,
à confirmer côté client avant tout rapport.

### 1.6 Charge utile stockée d'un tiers, rendue inerte

Le bandeau d'alerte de l'établissement contient un message saisi par un autre compte de test :
`<img src=x onerror=alert(1)>`. Il est affiché **en texte** dans la boîte « ALERTE INCENDIE » (aucun
élément vivant, aucune exécution) — cohérent avec le résultat déjà consigné sur les alertes. À noter
que ce champ libre reste un bon candidat pour un rendu non échappé dans un autre composant ; il n'a
pas été trouvé de composant fautif à ce stade.

## 2. AESH — le droit `consulterDonneesAdministrativesAutresEleves` ne s'exerce pas

Le compte AESH (BOUVIER, rattaché à BLONDEAU Victoire, 3D) dispose d'un menu étendu mais **aucun
écran ne liste d'élèves** (pas de « Liste des élèves », pas d'annuaire nominatif). L'onglet
« Compte » (49)renvoie `PageInfosPerso` sur **le compte lui-même** (« BOUVIER Arnaud »), pas sur l'élève.

Test direct : depuis la session AESH, une requête légitime (`Navigation`) a été réécrite en vol pour
appeler la fonction `ListeEleves` (celle-là même qui avait reçu un refus douteux par injection
directe le matin) :

```
→ {"id":"ListeEleves",...,"dataSec":{"data":{},"nom":"ListeEleves",
   "Signature":{"Erreur":true,"MessageErreur":"Vos droits sont insuffisants pour effectuer cette opération."}}}
```

**Refusé avec un message de droits explicite**, et cette fois la session **n'est pas** coupée : le
serveur distingue « droits insuffisants » (fail-safe) de « référence étrangère » (fail-closed).
Conclusion : le droit `consulterDonneesAdministrativesAutresEleves` chargé dans le profil AESH ne se
traduit par **aucun accès** aux autres élèves via les fonctions testées. Point à re-tester si une
fonction dédiée aux données administratives est identifiée (`FicheEleve`, `DocumentsEleve`), ce qui
supposerait de disposer d'une référence d'élève signée pour la session AESH.

## 3. Fichiers servis : `nosniff` présent, disposition variable selon le point de service

Vérification directe des en-têtes des ressources pédagogiques (session élève FRAISSE, `0000112p`) :

| Fichier | Statut | `Content-Type` | `Content-Disposition` | `X-Content-Type-Options` |
|---|---|---|---|---|
| `bodack.mp3` | 200 | `audio/mpeg` | **absente** | `nosniff` |
| `9c1f_0yd9_210607.jpg` | 200 | `image/jpeg` | **absente** | `nosniff` |

Comparé au dépôt de document (`2222222.html`, volet « Casier numérique », relevé précédemment) qui
renvoyait `Content-Type: text/html` **avec** `Content-Disposition: attachment`.

Deux points de service, deux politiques : le casier protège par `attachment`, les ressources
pédagogiques non. `nosniff` est présent dans les deux cas (il ne protège pas contre un
`text/html` déclaré comme tel ; il empêche seulement la déduction du type).

**Question ouverte, à traiter en priorité si un dépôt est possible** : un fichier `.html` déposé
comme *ressource pédagogique* serait-il servi en `text/html` **sans** `attachment`, donc exécutable
dans l'origine de l'application (XSS stockée à la lecture) ? Le dépôt de ressource exige le profil
enseignant ; le test n'a pas été mené (il nécessite un dépôt de fichier, action d'écriture). À
programmer avec l'accord de l'organisateur, ou à signaler tel quel comme piste à qualifier.

## 4. AESH (suite du 28/10) — vues de classe non publiées, fiche de renseignements ouverte

- **Vues de classe** : les entrées « Bulletin de la classe » et « Bilan périodique de la classe »
  existent bien au menu du compte AESH (BOUVIER, rattaché à BLONDEAU Victoire, 3D), mais les deux
  écrans renvoient :

```
Bulletin de la classe          → « Le bulletin de la classe sera publié à partir du 23/11/26. »
Bilan périodique de la classe  → « Le bulletin de compétences sera publié à partir du 23/11/26. »
```

  **Aucune donnée d'autre élève n'est exposée à ce jour.** Le contrôle restera à revérifier après le
  23/11, date de publication des bulletins, pour vérifier que la vue « classe » ne livre pas les
  notes nominatives des autres élèves à un profil d'accompagnement.

- **Fiche de renseignements** : le bouton « Voir la fiche de renseignements » (près du nom de
  l'élève) ouvre une fiche complète : identité, sexe, autorisation de sortie, INE, date et lieu de
  naissance, adresse, téléphone, e-mail, autorisations de communication, et un onglet
  **« Responsables »** listant les **deux parents** avec nom, adresse, téléphone fixe et mobile.
  L'élève est bien dans le périmètre du compte : ce n'est pas une rupture d'accès, mais une
  **exposition de champs au-delà du strict besoin d'un accompagnant** (les coordonnées des parents
  ne sont pas nécessaires à l'accompagnement en classe). À arbitrer avec le client comme question de
  paramétrage / minimisation, sans en faire un rapport.

- **Précision sur le jeu de comptes** : le responsable KDIAKITE est rattaché à **DIAKITE Adama (4A)**,
  distinct des deux élèves du set (FRAISSE, GALLOIS). Un test croisé « famille » n'est donc pas
  possible avec ce jeu ; le contrôle des références signées par utilisateur (déjà vérifié : `G:20`
  + session détruite) reste la preuve du cloisonnement.

## Règle de conduite respectée

Aucune donnée réelle copiée : les extraits se limitent aux identifiants techniques et aux schémas.
Toutes les sessions utilisées sont celles des comptes de test du programme. Les seules écritures sont
celles des connexions (appareils de confiance) et des tests déjà consignés.
