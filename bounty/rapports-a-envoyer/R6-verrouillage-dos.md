# Rapport Yogosha — Verrouillage de compte déclenchable par un tiers (déni de service)

**Auteur :** cpkakaping-arch
**Programme :** Bug Bounty Pédagogique — Hack Ton Lycée 2026
**Date de la découverte et de la reproduction :** 27 octobre 2026
**Instances concernées :** `0000112p` (mécanisme commun à tous les espaces et aux deux instances)

---

## Champs à saisir dans le formulaire Yogosha

**Titre**

> Déni de service par verrouillage de compte : 4 à 5 tentatives erronées bloquent l'accès d'un utilisateur pendant ~30 minutes

**Vulnérabilité**

`OWASP Web → Identification and Authentication Failures`
(CWE-799 — *Improper Control of Interaction Frequency*)

**URL du périmètre**

`https://0000112p.index-education.net/pronote/eleve.html`

**Sévérité proposée**

**Faible** — l'impact est un déni de service temporaire, réversible, sans atteinte à la
confidentialité ni à l'intégrité des données. Vecteur retenu :

```
CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:L/SC:N/SI:N/SA:N
```

| Métrique | Valeur | Justification |
|---|---|---|
| Vecteur d'attaque (AV) | **Réseau (N)** | Quelques requêtes HTTP suffisent, depuis n'importe où. |
| Complexité de l'attaque (AC) | **Faible (L)** | Aucune condition : 4 à 5 envois de formulaire. |
| Conditions d'attaque (AT) | **Inexistante (N)** | Aucun prérequis. |
| Privilèges requis (PR) | **Inexistant (N)** | Utilisateur non authentifié. |
| Interaction utilisateur (UI) | **Inexistante (N)** | Aucune interaction de la victime n'est nécessaire. |
| Confidentialité (VC) | **Inexistante (N)** | Aucune donnée n'est lue. |
| Intégrité (VI) | **Inexistante (N)** | Aucune donnée n'est modifiée. |
| Disponibilité (VA) | **Faible (L)** | L'accès de l'utilisateur visé est refusé ~30 min, renouvelable. |
| Sous-système (SC/SI/SA) | **Inexistants (N)** | Aucun autre composant atteint. |

*Le score chiffré est à calculer dans l'éditeur CVSS du formulaire ; l'échelle v4.0 classe ce
vecteur en sévérité moyenne, mais l'effet observé (un compte bloqué temporairement, sans perte de
données) justifie de le présenter en **Faible**.*

---

## Résumé

La page de connexion limite les tentatives par identifiant — c'est une bonne pratique — mais la
mesure est **binaire et durable** : au 5ᵉ échec environ, l'identifiant est verrouillé pour environ
30 minutes, sans CAPTCHA, sans preuve de travail et sans délai intermédiaire. Or :

- le verrouillage est **déclenché par identifiant** : n'importe quel tiers peut le provoquer sans
  compte ni authentification ;
- il s'applique **aussi aux identifiants inexistants**, ce qui empêche toute énumération (très bien)
  mais permet de bloquer des comptes **sans avoir à vérifier qu'ils existent** ;
- il **résiste à la reconnexion** et **refuse même les identifiants corrects** pendant sa durée.

Les identifiants suivent un motif `NOM` (ou `NOM` + initiale), immédiatement devinable. Un tiers peut
donc bloquer tout ou partie d'un établissement (élèves, parents, personnels) par lots de quelques
requêtes, notamment en période de consultation des notes ou des absences.

## Actif concerné

`https://0000112p.index-education.net/pronote/` — point d'entrée commun à tous les espaces
(`eleve.html`, `parent.html`, `professeur.html`, `viescolaire.html`, `accompagnant.html`).

## Prérequis

Aucun. Le mécanisme fonctionne indistinctement sur un identifiant réel et sur un identifiant
inexistant.

## Étapes de reproduction

1. Ouvrir la page de connexion (`/pronote/eleve.html`).
2. Soumettre 4 à 5 fois l'identifiant visé (par exemple `FRAISSE`, compte de test) avec un mot de
   passe erroné. Chaque réponse est générique : `{"Acces":1}` et « Votre identifiant ou votre mot de
   passe est incorrect. » — rien n'annonce le verrouillage.
3. À l'essai suivant, le serveur renvoie :

```json
{"Erreur":{"G":23,"Titre":"","Message":"Vous avez dépassé le nombre d'erreurs d'authentification autorisées.\nVeuillez patienter avant de réessayer."}}
```

4. Vérifier qu'une connexion **avec le bon mot de passe** est également refusée pendant ce délai.
5. Constater la levée au bout d'environ 30 minutes (mesuré : verrouillage déclenché à 21h24, encore
   actif à 21h49, levé à 21h55).

**Portée vérifiée du mécanisme :**

| Variante | Observation |
|---|---|
| Identifiant inexistant (`zz-…`) | Même refus générique puis **même verrouillage** → pas d'énumération |
| Nouvelle session (nouvelle page) sur l'identifiant verrouillé | Verrouillage conservé |
| Identifiant jamais utilisé sur la même session | Refus générique, **pas** de verrouillage → compteur par identifiant, pas par IP |
| Autre compte légitime pendant le verrouillage | Connexion normale (pas d'effet collatéral) |

## Preuve

Réponse de refus générique des tentatives erronées (extrait) :

```
POST /pronote/appelfonction/3/<session>/<nonce>
{"session":<n>,"no":"<nonce>","id":"Authentification","dataSec":{"data":{"connexion":0,"challenge":"<réponse au challenge>","espace":3}}}

→ {"id":"Authentification","session":<n>,"no":"<nonce>","dataSec":{"data":{"Acces":1},"nom":"Authentification"}}
```

Réponse de verrouillage :

```
→ {"Erreur":{"G":23,"Titre":"","Message":"Vous avez dépassé le nombre d'erreurs d'authentification autorisées.\nVeuillez patienter avant de réessayer."}}
```

La page affiche alors « Vous avez été déconnecté » et le message ; la session en cours est coupée.
Toutes les mesures ont été faites sur les **comptes de test du programme** et sur des identifiants
manifestement inexistants, sans viser aucun compte réel.

## Impact

- **Déni de service** pour un utilisateur donné pendant environ 30 minutes, renouvelable à volonté.
- Effet possible à l'échelle d'un établissement (blocage massif par lots d'identifiants devinables).
- Pas d'impact sur la confidentialité ni sur l'intégrité : aucune donnée n'est exposée ou modifiée,
  et le mécanisme ne révèle pas si un identifiant existe.

## Remédiation proposée

1. Remplacer le verrouillage binaire par un **délai progressif borné** (par exemple 1 s, 2 s, 4 s…,
   plafonné à quelques secondes), appliqué à l'identifiant **et** à l'adresse d'origine.
2. Ramener la durée de blocage à un maximum court (moins d'une minute) et remettre le compteur à
   zéro après une fenêtre glissante.
3. Vérifier qu'un échec pendant le verrouillage **ne prolonge pas** la durée (comportement non testé).
4. Mettre en place une détection (nombre de verrouillages par identifiant et par plage d'adresses) et
   un déblocage rapide pour les utilisateurs légitimes.

## Annexes

- Constat détaillé : [`../constats/10-verrouillage-authentification.md`](../constats/10-verrouillage-authentification.md)
- Vérification liée, résultat négatif (point solide) : le couple *challenge/réponse* capturé lors
  d'une connexion réussie **n'est pas rejouable** dans une nouvelle session (réponse `Acces:1`) ; le
  mot de passe ne circule jamais sur le réseau.
