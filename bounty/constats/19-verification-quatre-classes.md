# Vérification des quatre classes « classiques » — IDOR, XSS, dépôt de fichier, fuite d'information

Passe du 30 octobre 2026 sur `0000112p` (PRONOTE 2026.2.8, session élève `STEPHAN`, compte de test),
complétée par les constats déjà établis. Objet : trancher, pour chaque classe de la liste, entre
**fermé**, **ouvert** et **non testable sans écriture**, et dire exactement ce qui manque.

Règle de conduite de cette passe : aucun caractère de charge utile inséré, aucun fichier déposé,
aucune charge stockée par un autre participant ouverte (pour ne pas l'exécuter dans une session
réelle). Les seules actions d'écriture sont celles de la connexion elle-même, dont l'enregistrement
d'un appareil de confiance nommé `Freebuff-test` sur le compte `STEPHAN` — nécessaire pour franchir le
dialogue PIN et à retirer via Compte → Sécurisation du compte → Appareils enregistrés.

| Classe | Verdict | Base |
|---|---|---|
| 1. IDOR / contrôle d'accès | **Fermé** sur les vecteurs testés | Constats 08 et 11, tests 3 et 7 |
| 2. XSS stockée / réfléchie | **Non démontrée** ; stockée = écriture requise | Constat 11.6 + inspection JSON du 30/10 |
| 3. Contournement de dépôt | **Partiel** ; cas décisif = écriture requise | Constat 08 |
| 4. Fuite d'information | **Deux expositions réelles**, mais de paramétrage | Constats 11.4 et 11.5 |

---

## 1. IDOR et contrôle d'accès — fermé

Trois tests indépendants, trois refus cohérents :

1. **Référence d'objet substituée entre deux comptes** (BOLA horizontal). Référence de la classe 3C
   injectée dans une requête `ListeRessources` d'un professeur qui ne l'enseigne pas :
   `{"Erreur":{"G":20,"Titre":"La page a expiré ! (11)"}}` puis destruction de session, **zéro
   donnée** retournée. Le refus est *fail-closed*.
2. **Référence forgée** (constat 08) : signature altérée, numéro incrémenté, signature absente →
   **404** dans les trois cas. Le couple `<numéro>#<HMAC>` est validé côté serveur et la signature est
   **liée au compte** : la même classe 4B porte deux signatures différentes pour deux professeurs.
3. **Élévation verticale** (constat 11.2) : fonction `ListeEleves` appelée depuis un profil AESH →
   `Signature.Erreur = true`, « Vos droits sont insuffisants », session **conservée**. Le serveur
   distingue donc refus de droits (*fail-safe*) et référence étrangère (*fail-closed*).

Ce qui n'est pas couvert et ne peut pas l'être en lecture seule : `TelechargerCopiesEleves` et
`TravauxRendus` (exigent un devoir rendu par deux comptes), et les références de l'API mobile
(`JetonAppliMobile`, qui crée un état). Aucun indice de rupture sur ces chemins, mais **non testés**.

## 2. XSS stockée et réfléchie — non démontrée

Éléments observés :

- **Charge d'un tiers rendue inerte.** Le bandeau d'alerte de l'établissement contient
  `<img src=x onerror=alert(1)>` saisi par un autre compte de test : il s'affiche **en texte** dans la
  boîte « ALERTE INCENDIE », aucun élément vivant (constat 11.6).
- **Corps d'information absent du JSON de liste.** Inspection de `PageActualites` (12 986 octets,
  14 actualités dont « TEST-HTL actu » et « TEST-HTL hook ») : **zéro** occurrence de `<`, de
  `onerror`, de `javascript:` et aucune entité HTML. La liste ne transporte que l'en-tête (titre,
  auteur, dates, référence signée, libellé d'audience personnalisé). Le corps n'est servi qu'à
  l'ouverture du détail — c'est précisément l'appel que je n'ai pas déclenché sur le contenu d'un
  autre participant.
- **Pas de SRI.** Les cinq scripts de l'espace élève sont chargés sans attribut `integrity`
  (`recon/composants-01.txt`). Ce n'est pas une XSS, mais c'est un durcissement manquant : une
  compromission du CDN ou du domaine de ressources permettrait d'injecter du script sans détection.
  À classer en **Information / Faible**, pas en XSS.

Conclusion : la XSS stockée n'est **démontrable qu'en écrivant** dans un champ rendu (messagerie,
`libelleHtml`/`feedback` de QCM, corps d'actualité, forum pédagogique). Aucune preuve à ce jour, et
l'unique échantillon disponible est échappé.

## 3. Dépôt de fichier — partiel, cas décisif non testé

Acquis (constat 08, `0000114p` et `0000112p`) :

- Un fichier `.html` déposé au casier numérique est **stocké tel quel** et resservi en
  `Content-Type: text/html`, protégé par `Content-Disposition: attachment`.
- Les **ressources pédagogiques** passent par le même mécanisme de fichier
  (`FichiersExternes/<blob>/<nom>?Session=…`) mais sont servies **sans `Content-Disposition`**, avec
  `X-Content-Type-Options: nosniff` (constat 11.3).

Il manque une seule mesure : le type MIME servi pour un `.html` déposé **comme ressource
pédagogique**. Si `attachment` est décidé par point de service et non par type, ce fichier serait
rendu en `text/html` dans l'origine de l'application — XSS stockée à la lecture. Si `attachment` est
décidé par type, la protection tient. Le test exige un dépôt (profil enseignant) : **écriture à
autoriser**, ou question à poser directement au client.

## 4. Fuite d'information — deux expositions réelles, aucune rupture d'accès

- **Liste des élèves (professeur)** : `ListeRessources` renvoie pour 25 élèves de 4A `nom`, `prenoms`,
  `neLe`, `sexe`, `email`, `regime`, `entree`, options. Colonnes « Adresse » et « E-mail » affichées.
  Périmètre cohérent avec le droit de l'enseignant sur ses classes, mais la **date de naissance et
  l'e-mail de mineurs** vont au-delà du nécessaire pédagogique : question de minimisation.
- **Fiche de renseignements (AESH)** : identité, INE, adresse, téléphone, e-mail de l'élève suivi, et
  onglet « Responsables » avec les **deux parents** (adresse, fixe, mobile). L'élève est dans le
  périmètre du compte — pas de rupture, mais des coordonnées sans rapport avec l'accompagnement.
- **Inspection JSON (30/10)** : aucun champ personnel caché dans `PageActualites`. Les références
  (auteur, audience) sont signées et non réversibles. `prenom` et `public` correspondent au
  destinataire lui-même.

Ces deux points se rapportent comme **paramétrage / minimisation**, pas comme vulnérabilité.

---

## Ce qui ferait changer un verdict

| Test | Classe | Prérequis |
|---|---|---|
| Déposer un `.html` comme ressource pédagogique, relever `Content-Type` et `Content-Disposition` | 3 → 2 | 1 dépôt, compte professeur |
| Saisir un texte balisé dans un message, le relire depuis un **second** compte | 2 | 1 message, 2 comptes |
| Ouvrir le détail d'une actualité dont le corps contient un balisage | 2 | contenu d'un tiers (ne pas exécuter) |
| Appeler `TelechargerCopiesEleves` avec la référence d'un autre élève | 1 | 2 comptes, 1 devoir rendu |
| Émettre un jeton `JetonAppliMobile` puis rejouer une référence entre deux comptes | 1 | 1 émission de jeton |

Tant que ces cinq tests ne sont pas autorisés, le dossier reste sur ses **six rapports déjà rédigés**
(R1 clickjacking, R3 version, R5 en-têtes/CSP, R6 verrouillage, R7 PIN, R8 reconnexion PIN) et
**deux classes fermées** (IDOR, fuite d'information au sens strict — les deux expositions relevées
relèvent du paramétrage).
