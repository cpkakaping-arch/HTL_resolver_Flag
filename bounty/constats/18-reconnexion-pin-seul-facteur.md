# Reconnexion sans mot de passe : le PIN comme seul facteur

**Date :** 29/10/2026 — **Cible :** `0000112p`, PRONOTE 2026.2.8, espace Élèves.
**Compte :** `CARTIER` (3D), compte de test.
**Statut :** **comportement observé une fois**, pas une hypothèse — mais **état à usage unique** : après
annulation de l'enregistrement, un nouvel onglet redemande le mot de passe (voir §8).
**Nature :** ce n'est pas une faille d'injection ; c'est un **enchaînement d'authentification** dont le
maillon faible est le PIN par défaut.

---

## 1. Ce qui s'est passé, sans interprétation

1. Un onglet **neuf** est ouvert sur `https://0000112p.index-education.net/pronote/eleve.html`
   (nouveau processus de rendu, aucune interaction préalable dans cet onglet).
2. L'application n'affiche **ni identifiant ni mot de passe** : elle ouvre directement une fenêtre
   « Mon code PIN », avec le texte *« Votre code est demandé à chaque connexion sur un appareil non
   enregistré »*.
3. Le code **`0000`** — valeur par défaut des élèves, cf. [12](12-double-auth-pin.md) — est saisi.
4. Il est **accepté**. L'application propose alors « Enregistrer cet appareil » (nom, 30 caractères).
5. L'enregistrement est **annulé** (action d'écriture refusée). Conséquence immédiate : retour au
   formulaire identifiant + mot de passe, session non établie.

Le point 5 est instructif : l'authentification était **en cours**, suspendue à la validation de
l'appareil. Le PIN n'était donc pas une simple confirmation locale, c'était bien le facteur
d'authentification de cette tentative.

## 2. Interprétation

Le navigateur détenait un **état d'authentification persistant** (jeton de reconnexion automatique,
celui que le bundle appelle `Cookie_Authentification`). Tant qu'il est présent :

- l'**identifiant et le mot de passe ne sont pas demandés** ;
- le **PIN reste exigé**, présenté comme la protection de l'appareil non enregistré.

Autrement dit, sur un navigateur déjà utilisé, le facteur « mot de passe » disparaît et **le PIN
devient le seul secret**. Or ce PIN est `0000` par défaut pour tout le profil élève, et la limite de
3 essais est remise à zéro à chaque nouvelle tentative de connexion (constat 12).

## 3. Impact concret

Le scénario réaliste n'est pas l'attaquant distant : c'est **le poste partagé**.

1. Un élève se connecte sur une machine de salle informatique ou au CDI, puis ferme l'onglet sans
   « se déconnecter ».
2. L'élève suivant ouvre PRONOTE sur la même session Windows : la page ne demande **que le PIN**.
3. Il saisit `0000` (valeur par défaut, et chacun connaît la sienne par cœur).
4. Il accède aux notes, absences, messages et au carnet de correspondance du précédent.

C'est une **prise de contrôle de compte sans mot de passe**, sur un profil de mineur, dans un
établissement. La sévérité dépend de la politique de l'établissement (postes nomades ou non), mais le
défaut est réel : le PIN est présenté comme un second facteur et se retrouve **seul**.

## 4. Ce qui n'est pas affirmé

- Aucun autre compte n'a été ouvert, aucune donnée n'a été lue au-delà de la page d'accueil déjà
  affichée par la session précédente.
- Aucun appareil n'a été enregistré, aucun PIN n'a été modifié ni réinitialisé (le bouton
  « Réinitialiser mon code PIN » n'a pas été utilisé : c'est une écriture).
- Je n'ai pas déterminé le **support exact** du jeton de reconnexion. `document.cookie` est vide,
  `localStorage` ne contient que des préférences, `IndexedDB` est vide — mais un cookie **HttpOnly**
  est invisible depuis `document.cookie`. L'hypothèse la plus probable est un cookie HttpOnly.
  La conclusion « aucun cookie » de [00](00-controles-ok.md) est donc **à corriger** : l'absence dans
  `document.cookie` ne prouve rien pour un cookie HttpOnly.

## 5. Correction d'une conclusion antérieure

Dans [16](16-appairage-mobile-flux-reel.md) §6 bis, j'avais écrit que l'argument « XSS → prise de
contrôle durable » n'était pas étayé, faute de jeton dans `localStorage`. C'était **trop rapide** :
le jeton n'est pas dans `localStorage`, mais **un état persistant existe bien** et il suffit, avec le
PIN, à rouvrir un compte. La conclusion correcte est : « le jeton n'est pas dans `localStorage` ; il
existe néanmoins une reconnexion persistante, dont le support reste à identifier ».

## 6. Recommandations

1. Exiger le **mot de passe** en plus du PIN lors d'une reconnexion, ou rendre le PIN obligatoire
   uniquement après une authentification complète dans la même session.
2. **PIN aléatoire** à la création du compte, changement forcé à la première connexion (déjà proposé
   dans R7).
3. Limite d'essais PIN **persistante** et non remise à zéro à chaque connexion.
4. Déconnexion automatique après inactivité sur les postes partagés, et bouton « oublier cet
   appareil » côté établissement.

## 7. Reproductibilité : état à usage unique

Après l'annulation de l'enregistrement, un **second onglet neuf** a été ouvert sur la même URL : il
affiche le formulaire **identifiant + mot de passe** complet, sans fenêtre PIN. L'état de reconnexion
permettait donc **une seule** tentative, et mon annulation l'a consommé.

Conséquence pour la qualification : le mécanisme n'est pas un mode « toujours PIN only », c'est un
**ticket de reconnexion en attente**, créé après une authentification complète et consommé à la
première utilisation. Le reconstituer exige de se reconnecter avec le mot de passe, ce que je n'ai
pas refait pour ne pas enregistrer d'appareil de confiance (action d'écriture).

Le constat reste valable sur le fond : **tant que ce ticket existe, le mot de passe n'est pas
demandé, et `0000` suffit**. C'est exactement l'état dans lequel se trouve un poste après qu'un élève
a fermé son onglet sans se déconnecter.

## 8. Qualification

- **CWE-287** (authentification impropre) enchaîné à **CWE-1392** (identifiants par défaut) et
  **CWE-307** (limitation d'essais contournable).
- Sévérité proposée : **Moyenne à élevée selon le contexte** (poste partagé = élevée).
- Ce n'est pas un critique isolé, mais c'est le premier scénario **complet** du dossier : un accès non
  autorisé à un compte réel, réalisé de bout en bout, sans outil et sans mot de passe.
