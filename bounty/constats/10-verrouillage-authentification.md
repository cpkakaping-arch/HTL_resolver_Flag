# Verrouillage de compte après échecs d'authentification — et son usage en déni de service

## Résumé

La page de connexion **limite bien** les tentatives par identifiant, contrairement à l'hypothèse
initiale tirée de dix échecs restés silencieux : le verrouillage existe, il est **déclenché par
identifiant** (jamais par IP ni par session), il s'applique **aussi aux identifiants inexistants**,
il survit à un changement de session, et il coupe la session en cours.

Deux conséquences, dans deux sens opposés :

- **Point solide** : le contrôle existe et ne crée **pas d'oracle d'énumération** (un identifiant
  inexistant se comporte exactement comme un identifiant réel : même refus générique, même
  verrouillage).
- **Point faible** : le seuil est bas (4 à 5 échecs) et la durée est longue (~30 minutes). Comme
  l'identifiant est un nom de famille (donc devinable) et qu'**aucune preuve de travail ni CAPTCHA**
  n'est demandé, un tiers peut **bloquer arbitrairement l'accès d'un utilisateur**, y compris pour
  des identifiants inexistants. C'est un vecteur de déni de service par verrouillage de compte.

## Sévérité proposée

**Faible** (déni de service temporaire, réversible, sans atteinte aux données). À relever en
revanche : le verrouillage peut être déclenché par un tiers sans aucune connaissance préalable, et
la durée observée (~30 min) rend l'effet notable en période de consultation (notes, absences).

## Actifs concernés

`0000112p` (et par symétrie `0000114p`, mêmes en-têtes et même code) — espace Élèves ; le mécanisme
est commun à tous les espaces (même fonction d'authentification).

## Prérequis

Aucun. Aucune authentification nécessaire ; seule la connaissance (ou la supposition) de
l'identifiant est utile, et le mécanisme fonctionne de la même façon sur un identifiant inexistant.

## Étapes de reproduction

1. Ouvrir `https://0000112p.index-education.net/pronote/eleve.html`.
2. Soumettre **4 à 5 fois de suite** l'identifiant `FRAISSE` avec un mot de passe erroné (les
   réponses sont génériques : `{"Acces":1}` + « Votre identifiant ou votre mot de passe est
   incorrect. »).
3. À l'essai suivant, le serveur répond :

```json
{"Erreur":{"G":23,"Titre":"","Message":"Vous avez dépassé le nombre d'erreurs d'authentification autorisées.\nVeuillez patienter avant de réessayer."}}
```

La page affiche « Vous avez été déconnecté » puis ce message ; la session est coupée.
4. Tenter une **connexion correcte** (bon mot de passe) : elle est refusée pendant la durée du
   verrouillage.
5. Constater la levée : la connexion correcte aboutit de nouveau au bout d'environ **30 minutes**
   (verrouillage déclenché vers 21h24, encore actif à 21h49, levé à 21h55).

Variantes mesurées, qui établissent la portée du mécanisme :

| Variante | Observation |
|---|---|
| Identifiant **inexistant** (`zz-…`) | Échecs identiques puis **même verrouillage** → pas d'oracle d'énumération |
| **Nouvelle session** sur l'identifiant verrouillé | Verrouillage **conservé** (compteur par identifiant, pas par page) |
| **Nouvel identifiant** (jamais utilisé) sur la même session verrouillée | Refus **générique**, pas de verrouillage → le compteur n'est ni par IP ni par session |
| Autre **compte réel** (KDIAKITE) depuis la même IP pendant le verrouillage de FRAISSE | Connexion **normale** → pas d'effet collatéral |
| Mot de passe **correct** pendant le verrouillage | Refusé (`G:23`) |

## Preuve

Requête (extrait) et réponse du déclenchement, session `2576651` / `2296026` :

```
POST /pronote/appelfonction/3/<session>/<no>
{"session":<n>,"no":"<nonce>","id":"Authentification","dataSec":{"data":{"connexion":0,"challenge":"<r>","espace":3}}}

→ {"Erreur":{"G":23,"Titre":"","Message":"Vous avez dépassé le nombre d'erreurs d'authentification autorisées.\nVeuillez patienter avant de réessayer."}}
```

Refus générique des échecs précédents (aucun indice sur l'imminence du verrouillage) :

```
→ {"id":"Authentification","session":<n>,"no":"<nonce>","dataSec":{"data":{"Acces":1},"nom":"Authentification"}}
```

Toutes les vérifications ont été faites **sur les comptes de test du programme** et sur des
identifiants manifestement inexistants (`zz-…`) ; aucun compte réel n'a été visé.

## Impact

- **Déni de service** : un tiers peut bloquer l'accès d'un utilisateur (élève, parent, personnel)
  pendant ~30 minutes en émettant 4 à 5 requêtes, renouvelables. Les identifiants suivent un motif
  `NOM`/`NOM+P` (ex. `FRAISSE`, `GALLOIS`, `KDIAKITE`), donc l'attaque ne demande ni fuite ni
  énumération préalable.
- **Aucun contournement** : le mot de passe correct ne lève pas le verrouillage, ce qui est le
  comportement attendu (mais amplifie l'impact du blocage).
- Aucun impact sur la confidentialité : le verrouillage ne révèle ni l'existence ni la validité de
  l'identifiant.

## Remédiation proposée

1. Ajouter une **preuve de travail ou un délai progressif** plutôt qu'un verrouillage binaire : le
   refus temporaire doit rester proportionné (par exemple un délai croissant côté serveur, borné à
   quelques secondes, sans blocage total du compte).
2. Envisager une **fenêtre glissante de courte durée** (compteur remis à zéro après quelques
   minutes) et un plafond d'effet (ne pas dépasser p. ex. 60 secondes de blocage par compte).
3. Ne pas laisser un tiers pouvoir **prolonger** le verrouillage par de nouveaux échecs (vérifier si
   c'est le cas : non testé).
4. Journaliser et alerter sur les verrouillages répétés (détection d'abus), et proposer un déblocage
   immédiat via un autre canal (contact établissement) pour les utilisateurs légitimes.

## Annexe — Rejeu du couple challenge/réponse : résultat négatif (contrôle effectif)

Une paire valide a été capturée lors d'une connexion réussie (challenge serveur `67B6C2…`, réponse
client `b0a218…c07f`), puis rejouée dans une **nouvelle session** par réécriture en vol de la requête
`Authentification` (la réécriture a bien été constatée : le champ `challenge` envoyé était la valeur
capturée, à la place de la valeur calculée par le client). Réponse du serveur :

```
→ {"id":"Authentification",...,"dataSec":{"data":{"Acces":1}}}
```

**Refusée.** La réponse est donc liée au challenge émis par le serveur pour la session courante :
elle n'est pas rejouable. À noter aussi : le challenge serveur change à chaque appel (plusieurs
valeurs distinctes relevées), et le mot de passe ne circule jamais sur le réseau.
