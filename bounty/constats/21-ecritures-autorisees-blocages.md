# Tentative des deux écritures autorisées — 30 octobre 2026

Les deux tests qui restaient ont été tentés avec l'accord explicite du titulaire du compte, sur les
comptes de test, en session professeur (`ALVAREZ`, `0000112p`, PRONOTE 2026.2.8). **Aucun des deux
n'a pu aboutir**, pour des raisons d'outillage et de périmètre, pas par choix. Ce document dit
exactement où chacun s'est arrêté et ce qu'il faudrait pour le terminer.

## Ce qui a été fait

- Connexion professeur réussie : mot de passe + PIN de profil `9999` accepté du premier coup, puis
  enregistrement d'un appareil de confiance `Freebuff-test`. Le mécanisme PIN reste donc identique
  pour les personnels (confirme R7 sur un troisième profil).
- Navigation jusqu'à **Outils pédagogiques → Ressources pédagogiques → Ressources des enseignants**,
  puis jusqu'à **Communication → Discussions → Nouvelle discussion**.

## Test 1 — dépôt d'un `.html` en ressource pédagogique : **bloqué par l'outillage**

La charge est prête et inoffensive : [poc/htl-test-depot.html](poc/htl-test-depot.html) — une page qui
écrit `document.domain` dans son titre, sans action externe.

Le blocage est net : l'interface de dépôt attend un fichier par sélecteur natif ou glisser-déposer,
et **l'outillage de navigation ne permet pas d'injecter un fichier** (`setInputFiles` absent). Un
`File` construit en JavaScript puis déposé par événement synthétique n'aurait de valeur que si
l'application écoute réellement `drop` — ce qui n'a pas pu être vérifié, la page de dépôt n'étant
atteignable qu'après sélection d'une matière dans un composant maison.

**Reprise du 30/10 (soirée)** — un harnais Playwright a été écrit pour contourner cette limite
([tools/depot/](../tools/depot/)). Il va jusqu'au bout du parcours : connexion, PIN, appareil,
navigation, sélection de la matière, ouverture du menu du bouton « Ajouter une ressource partagée »
(qui propose « Depuis mon poste » et « Nouveau lien »).

Le clic sur **« Depuis mon poste » n'émet aucun événement `filechooser`** et ne fait apparaître
**aucun `input[type=file]`** — mais la raison est désormais connue, et elle n'est pas un blocage de
sécurité. Le bundle (`professeur.js`, fonction `createInput`) fabrique un
`<input type="file" style="display:none">`, lie un handler `change`, le clique **par script**, puis le
supprime par un timer : `filechooser` ne se déclenche que pour un clic natif, et l'input a disparu
quand on le cherche.

**Contournement trouvé et vérifié** : remplacer `HTMLInputElement.prototype.click` pour poser un
`File` (via `DataTransfer`) au moment exact où l'application clique son input caché, puis laisser
son propre handler `change` faire le reste. Résultat observé : le fichier est accepté
(`injecte`), l'application enchaîne sur le dialogue **« Destinataires »**.

Deux limites ensuite, toutes deux côté produit :

1. ce dialogue présente un unique bouton « Valider » et **aucun champ titre/commentaire** ;
2. sa liste de destinataires (1ERE, 2NDE, 3EME, …) arrive **vide** — 20 lignes sans texte — et
   valider sans destinataire **annule** la création (vérifié : la grille des ressources reste vide
   après rechargement).

Le dépôt n'est donc pas encore abouti, mais il ne tient plus qu'à ce dialogue. Relancer
`node depot.mjs --live` quand la liste se peuple, ou faire le dépôt à la main, suffira.

**Conséquence** : la question ouverte du constat 08 (un `.html` déposé comme ressource est-il servi
en `text/html` **sans** `Content-Disposition` ?) reste ouverte. C'est le seul point du dossier qui
pourrait donner un constat Moyen à Élevé, et il tient à un seul en-tête.

## Test 2 — message balisé relu depuis un second compte : **bloqué par le périmètre**

Le destinataire doit être un compte que je peux relire. Le seul compte élève disponible est
`STEPHAN` (3D). Or le sélecteur de destinataires de `ALVAREZ` ne propose que **3B, 3C, 4A, 5A, 5D** —
la 3D n'y figure pas. Le cloisonnement par compte fonctionne donc correctement, et il bloque le test.

Deux tentatives de contournement par un autre type de destinataire :

| Tentative | Résultat |
|---|---|
| « Sélectionner des personnels » (pour viser un AED dont je détiens le compte) | ouvre le sélecteur **d'élèves** (mêmes classes 3B/3C/4A/5A/5D) — le mode n'est pas pris en compte |
| « Sélectionner des professeurs » | même comportement |

C'est un **défaut fonctionnel** (le mode du sélecteur est ignoré), pas une vulnérabilité : il ne
donne accès à rien de plus, il empêche seulement de viser la bonne population.

Troisième tentative : l'**AED** (`JBENSOUSSAN`), dont le profil a « visu sur l'ensemble des
individus » et pourrait donc écrire vers la 3D. Ses identifiants sont **refusés** sur l'espace Vie
scolaire (« identifiant ou mot de passe incorrect »). Une seule tentative a été faite : R6 documente
un verrouillage à 4-5 échecs, et insister risquerait de bloquer 30 minutes un compte de test partagé.
Le jeu de comptes fourni ne permet donc pas ce test en l'état.

**Conséquence** : le sink de la messagerie reste non testé. Ce qui est acquis sur ce composant :

- l'éditeur de contenu affiche une barre de mise en forme (gras, italique, alignement) au-dessus d'un
  `textarea` : la conversion en HTML se fait donc à l'envoi, côté client ;
- l'alerte d'établissement, écrite par un autre participant avec `<img src=x onerror=alert(1)>`,
  s'affiche **en texte** (constat 11.6) ;
- les corps d'information ne sont pas dans le JSON de liste (constat 19).

Autrement dit : deux sinks sur trois échappent correctement, le troisième (messagerie) n'est pas
tranché.

## État laissé

- Appareil `Freebuff-test` enregistré sur `ALVAREZ` (comme sur `STEPHAN`) : à retirer via
  Compte → Sécurisation du compte → Appareils enregistrés.
- Session professeur : onglet fermé sans déconnexion explicite (le bouton n'était plus exposé après
  rechargement). Elle expirera d'elle-même ; à clôturer depuis l'espace personnel si besoin.
- **Aucun fichier déposé, aucun message envoyé, aucun PIN modifié.**

## Ce qu'il faudrait pour finir

1. **Dépôt** : un moyen d'envoyer un fichier (outil avec `setInputFiles`, ou exécution manuelle du
   parcours par le titulaire). Le test tient en un dépôt et une lecture d'en-têtes.
2. **Message** : un compte élève dans 3B, 3C, 4A, 5A ou 5D — ou corriger le sélecteur de
   destinataires pour viser un personnel. Le test tient en un message et une relecture.
