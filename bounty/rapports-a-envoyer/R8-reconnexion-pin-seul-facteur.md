# Rapport Yogosha — Reconnexion sans mot de passe : le code PIN devient le seul facteur

**Auteur :** cpkakaping-arch
**Programme :** Bug Bounty Pédagogique — Hack Ton Lycée 2026
**Date de la découverte :** 29 octobre 2026
**Instances concernées :** `0000112p` (espace Élèves ; mécanisme commun aux espaces)

---

## Champs à saisir dans le formulaire Yogosha

**Titre**

> Reconnexion sans mot de passe : sur un navigateur déjà authentifié, un onglet neuf n'exige que le
> code PIN, dont la valeur par défaut est `0000`

**Vulnérabilité**

`OWASP Web → Identification and Authentication Failures`
(CWE-287 — *Improper Authentication* ; chaîne avec CWE-1392 — *Use of Default Credentials* et
CWE-307 — *Improper Restriction of Excessive Authentication Attempts*)

**URL du périmètre**

`https://0000112p.index-education.net/pronote/eleve.html`

**Sévérité proposée**

**Moyenne** — l'attaque suppose l'accès au navigateur déjà utilisé (poste partagé, session Windows
laissée ouverte), mais elle aboutit alors à un **accès complet sans mot de passe**, avec un code par
défaut connu de tous. Vecteur retenu :

```
CVSS:4.0/AV:L/AC:L/AT:P/PR:N/UI:N/VC:H/VI:L/VA:N/SC:N/SI:N/SA:N
```

| Métrique | Valeur | Justification |
|---|---|---|
| Vecteur d'attaque (AV) | **Local (L)** | Nécessite l'accès au navigateur / au poste déjà authentifié. |
| Complexité (AC) | **Faible (L)** | Ouvrir l'URL suffit ; le PIN par défaut est `0000`. |
| Conditions (AT) | **Présentes (P)** | Un état de reconnexion doit être en attente (onglet fermé sans déconnexion). |
| Privilèges (PR) | **Aucun (N)** | Aucun compte, aucun mot de passe n'est nécessaire. |
| Interaction (UI) | **Aucune (N)** | Rien à faire faire à la victime au moment de l'attaque. |
| Confidentialité (VC) | **Haute (H)** | Notes, absences, messages, carnet de correspondance, documents. |
| Intégrité (VI) | **Faible (L)** | Le compte permet des écritures selon le profil. |
| Disponibilité (VA) | **Aucune (N)** | — |

*Le score chiffré est à calculer dans l'éditeur CVSS du formulaire. En établissement équipé de postes
partagés (salle informatique, CDI), la sévérité peut être argumentée à **Élevée**.*

---

## Résumé

PRONOTE conserve, après une authentification complète, un **état de reconnexion** dans le navigateur.
Tant que cet état est présent, la page de connexion ne demande **ni identifiant ni mot de passe** :
elle ouvre directement le dialogue « Mon code PIN », avec la mention *« Votre code est demandé à
chaque connexion sur un appareil non enregistré »*.

Or ce code PIN est une valeur **par défaut commune à tout un profil** (`0000` pour les élèves,
`1111` pour les responsables, `7777` pour les AED/AESH, `9999` pour les professeurs — voir R7). Il
devient donc le **seul** secret protégeant le compte, et il est public.

Le scénario réaliste n'est pas un attaquant distant : c'est **le poste partagé**. Un élève ferme son
onglet sans se déconnecter ; l'élève suivant ouvre PRONOTE, saisit `0000`, et accède au compte du
premier — sans jamais connaître son mot de passe.

## Actif concerné

`https://0000112p.index-education.net/pronote/eleve.html` — et, par symétrie de conception, les
autres espaces (`parent.html`, `professeur.html`, `accompagnant.html`, `viescolaire.html`).

## Prérequis

- Un navigateur ayant servi à une connexion PRONOTE **non suivie d'une déconnexion explicite**.
- Le code PIN resté à sa valeur de profil (`0000` pour un élève).
- Aucun identifiant, aucun mot de passe.

## Étapes de reproduction

1. Se connecter normalement (identifiant + mot de passe + PIN) sur
   `https://0000112p.index-education.net/pronote/eleve.html`, puis **fermer l'onglet** sans utiliser
   « Se déconnecter ».
2. Ouvrir un **nouvel onglet** sur la même URL.
3. La page n'affiche **ni champ identifiant ni champ mot de passe** : le dialogue « Mon code PIN »
   s'ouvre directement.

```
Mon code PIN
Votre code est demandé à chaque connexion sur un appareil non enregistré
Mon code : [pavé numérique mélangé]
Réinitialiser mon code PIN
Annuler
```

4. Saisir `0000`. Le code est **accepté** et l'application enchaîne sur :

```
Enregistrer cet appareil
Cet appareil n'a pas encore été enregistré.
[x] Il s'agit d'un appareil de confiance
Enregistrer sous le nom : __________ (30 caractères maximum)
Annuler            Valider
```

5. À ce stade l'authentification est **réussie** : l'application ne demande plus que le nom de
   l'appareil. (L'enregistrement n'a **pas** été effectué : « Annuler » a été utilisé, ce qui ramène
   au formulaire identifiant + mot de passe et consomme l'état de reconnexion.)

## Preuve

Contenu textuel de la page au pas 3, relevé dans un onglet neuf (aucune interaction préalable) :

```
Mon code PIN
Votre code est demandé à chaque connexion sur un appareil non enregistré
Mon code :
0 7 8 6 2 5 3 4 9 1
Réinitialiser mon code PIN
Annuler
```

Après saisie de `0000`, contenu de la page :

```
Enregistrer cet appareil
Cet appareil n'a pas encore été enregistré.
Il s'agit d'un appareil de confiance
Enregistrer sous le nom :
30 caractères maximum
Annuler   Valider
```

Après « Annuler », retour au formulaire complet :

```
Espace Élèves
* champs obligatoires
Identifiant
Mot de passe
Se connecter
```

Aucun appareil n'a été enregistré, aucun PIN n'a été modifié ni réinitialisé, aucun mot de passe
n'a été changé. Aucune donnée n'a été lue au-delà de la page d'accueil déjà affichée par la session
précédente.

## Impact

- **Contournement du mot de passe** : sur un navigateur déjà utilisé, le facteur « mot de passe »
  n'est plus demandé.
- **PIN par défaut** : `0000` pour tout le profil élève, donc connu de tous les élèves de
  l'établissement.
- **Poste partagé** : salle informatique, CDI, vie scolaire — le compte précédent reste accessible
  sans effort et sans trace d'échec d'authentification.
- **Données exposées** : notes, évaluations, absences et retards, carnet de correspondance,
  messagerie, documents administratifs selon le profil.
- **Aggravation** : le mécanisme permet aussi l'enregistrement d'un « appareil de confiance », qui
  supprime ensuite toute demande de PIN (constat R7).

## Remédiation proposée

1. **Exiger le mot de passe** lors d'une reconnexion, ou ne demander que le PIN **dans la même
   session** que l'authentification complète (jamais dans un nouvel onglet).
2. **PIN aléatoire par utilisateur**, changement imposé à la première connexion (déjà demandé en R7).
3. **Expiration courte** de l'état de reconnexion (quelques minutes) et invalidation à la fermeture
   du navigateur.
4. Déconnexion automatique après inactivité, avec bannière explicite sur les postes partagés.
5. Journaliser et alerter les connexions par PIN seul, sans mot de passe, depuis un appareil non
   enregistré.

## Limites de ce rapport (à assumer devant le triage)

- Le comportement a été observé **une fois** ; l'état de reconnexion est **à usage unique** et a été
  consommé par l'annulation de l'enregistrement. Le reconstituer exige une authentification complète,
  qui n'a pas été refaite pour ne pas enregistrer d'appareil de confiance (action d'écriture).
- Le **support exact** de l'état persistant n'a pas été identifié : ni cookie visible
  (`document.cookie` vide), ni `localStorage`, ni `sessionStorage`, ni IndexedDB. Un cookie
  **HttpOnly** est l'hypothèse la plus probable.
- Aucune exploitation au-delà de la preuve : pas d'accès aux données, pas d'enregistrement d'appareil,
  pas de réinitialisation de PIN.

## Annexes

- Constat détaillé : [`../constats/18-reconnexion-pin-seul-facteur.md`](../constats/18-reconnexion-pin-seul-facteur.md)
- Constat voisin (PIN par défaut et limite d'essais) : [`R7-double-auth-pin.md`](R7-double-auth-pin.md)
- Correction de méthode associée : [`../constats/00-controles-ok.md`](../constats/00-controles-ok.md)
  (la ligne « aucun cookie » était trop affirmative).
