# Rapport Yogosha — Second facteur PIN : code par défaut de profil et limite d'essais non persistante

**Auteur :** cpkakaping-arch
**Programme :** Bug Bounty Pédagogique — Hack Ton Lycée 2026
**Date de la découverte et de la reproduction :** 28 octobre 2026
**Instances concernées :** `0000112p` (mécanisme commun aux deux instances et à tous les espaces)

---

## Champs à saisir dans le formulaire Yogosha

**Titre**

> Double authentification PIN : code par défaut identique pour tout un profil et limite de 3 essais remise à zéro à chaque connexion

**Vulnérabilité**

`OWASP Web → Identification and Authentication Failures`
(CWE-307 — *Improper Restriction of Excessive Authentication Attempts* ; complément CWE-1392 —
*Use of Default Credentials*)

**URL du périmètre**

`https://0000112p.index-education.net/pronote/eleve.html`
(et `parent.html`, `professeur.html`, `accompagnant.html` : même dialogue)

**Sévérité proposée**

**Faible** — l'accès suppose la connaissance préalable du mot de passe ; le PIN est un facteur
supplémentaire censé résister à un mot de passe compromis, or il ne le fait pas. Vecteur retenu :

```
CVSS:4.0/AV:N/AC:L/AT:P/PR:L/UI:N/VC:H/VI:L/VA:N/SC:N/SI:N/SA:N
```

| Métrique | Valeur | Justification |
|---|---|---|
| Vecteur d'attaque (AV) | **Réseau (N)** | Connexion web standard, depuis n'importe où. |
| Complexité de l'attaque (AC) | **Faible (L)** | Saisie du code par défaut, ou cycles de 3 essais automatisables. |
| Conditions d'attaque (AT) | **Présentes (P)** | Le code PIN doit être resté à sa valeur par défaut (cas observé) ; sinon il faut l'énumérer. |
| Privilèges requis (PR) | **Faibles (L)** | Un mot de passe valide est nécessaire (utilisateur authentifié). |
| Interaction utilisateur (UI) | **Inexistante (N)** | Aucune interaction de la victime. |
| Confidentialité (VC) | **Haute (H)** | Accès complet aux données du compte (notes, absences, messages, documents). |
| Intégrité (VI) | **Faible (L)** | Le compte permet aussi des actions (messages, dépôts) selon le profil. |
| Disponibilité (VA) | **Inexistante (N)** | Le service reste disponible. |
| Sous-système (SC/SI/SA) | **Inexistants (N)** | Aucun autre composant atteint. |

*Le score chiffré est à calculer dans l'éditeur CVSS du formulaire. Si le client considère que les
codes PIN distribués sont des secrets (et non des valeurs de commodité), la sévérité passe à
**Moyenne** : le second facteur est alors franchi avec le seul mot de passe.*

---

## Résumé

PRONOTE a introduit une **double authentification** : après le mot de passe, un dialogue
« Mon code PIN » réclame 4 caractères sur un pavé numérique, avec la mention *« Votre code est
demandé à chaque connexion sur un appareil non enregistré »*. L'utilisateur peut ensuite enregistrer
l'appareil comme « appareil de confiance » pour ne plus saisir le code.

Deux défauts ont été mesurés :

1. **Le code par défaut est commun à tout un profil.** Le jeu de test fourni par le programme donne
   `0000` aux deux élèves, `1111` aux deux responsables, `7777` aux AED/AESH et `9999` aux
   professeurs. La saisie de `0000` est acceptée **du premier coup** pour l'élève GALLOIS, et aucun
   changement n'est imposé. Le second facteur n'a donc aucune valeur contre quelqu'un qui connaît le
   mot de passe.
2. **La limite de 3 essais n'est pas attachée au compte.** Après un code faux :
   « L'authentification a échoué — Il vous reste 2 tentatives ». Mais après **rechargement de la page
   et reconnexion** avec le même mot de passe, un nouvel essai faux réaffiche « Il vous reste
   2 tentatives » : le compteur repart de zéro à chaque tentative de connexion. Le code à 4 chiffres
   (10 000 combinaisons) est donc énumérable par cycles de 3, sans plafond cumulé (~3 334 connexions
   dans le pire cas pour un mot de passe connu).

## Actif concerné

`https://0000112p.index-education.net/pronote/` — point d'entrée commun aux espaces Élèves
(`eleve.html`), Parents (`parent.html`), Professeurs (`professeur.html`), Accompagnants
(`accompagnant.html`) et Vie scolaire (`viescolaire.html`).

## Prérequis

- Un mot de passe valide pour le compte visé.
- Pour le contournement immédiat : que le code PIN soit resté à sa valeur de profil (`0000`, `1111`,
  `7777` ou `9999`).
- Aucune interaction de la victime, aucun accès à son appareil.

## Étapes de reproduction

### A. Code PIN par défaut accepté

1. Ouvrir `https://0000112p.index-education.net/pronote/eleve.html`.
2. Se connecter avec l'identifiant `GALLOIS` et le mot de passe du jeu de test.
3. Le dialogue « Mon code PIN » s'ouvre (4 caractères, pavé numérique mélangé à chaque affichage).
4. Saisir `0000`.
5. Le code est **accepté** ; le dialogue « Enregistrer cet appareil » s'ouvre immédiatement, sans
   demande de changement de code.

```
Mon code PIN
Votre code est demandé à chaque connexion sur un appareil non enregistré
Mon code : [pavé 0-9 mélangé]
Réinitialiser mon code PIN
Annuler
```

### B. Limite d'essais remise à zéro

1. Se déconnecter, puis se reconnecter avec l'identifiant `DDIAKITE` et le bon mot de passe
   (compte jamais utilisé dans ce navigateur : le PIN est bien demandé).
2. Saisir un code faux (`1234`).
3. Alerte : « Information — L'authentification a échoué — **Il vous reste 2 tentatives** ».
4. **Recharger la page**, se reconnecter avec le même identifiant et le même mot de passe.
5. Le dialogue PIN s'ouvre **sans compteur**. Saisir de nouveau un code faux.
6. Alerte : « L'authentification a échoué — **Il vous reste 2 tentatives** ».

Le compteur ne décroît pas d'une connexion à l'autre : la limite est **par flux d'authentification**,
pas par compte.

## Preuve

Capture d'écran : [`../preuves/r7-pin-tentatives.png`](../preuves/r7-pin-tentatives.png) — dialogue
« Mon code PIN » avec l'alerte « L'authentification a échoué — Il vous reste 2 tentatives ».

Captures textuelles des deux flux (identiques après rechargement) :

```
Flux 1 → Information : « L'authentification a échoué »
                        « Il vous reste 2 tentatives »
Flux 2 → Information : « L'authentification a échoué »
                        « Il vous reste 2 tentatives »
```

Enregistrement de l'appareil après un PIN valide (l'appareil apparaît ensuite dans
Compte → Sécurisation du compte → Appareils enregistrés) :

```
Enregistrer cet appareil
Cet appareil n'a pas encore été enregistré.
[x] Il s'agit d'un appareil de confiance
Enregistrer sous le nom : Freebuff-test
```

Toutes les manipulations ont été effectuées sur les **comptes de test du programme**. Aucun code PIN
n'a été modifié, aucun mot de passe n'a été changé.

## Impact

- **Second facteur neutralisé** quand le PIN est resté à sa valeur de profil : le mot de passe suffit.
- **Énumération du PIN** sinon : 3 essais par connexion, sans compteur cumulé ; ~3 334 connexions
  suffisent à couvrir les 10 000 combinaisons d'un code à 4 chiffres.
- **Persistance** : après le PIN, l'attaquant peut enregistrer son appareil comme « de confiance » et
  revenir sans code, ce qui rend la compromission durable et silencieuse.
- Aucun impact sur la disponibilité ; l'atteinte est la prise de contrôle du compte (notes, absences,
  messagerie, documents selon le profil).

## Remédiation proposée

1. **Compter les échecs de PIN par compte** (et par appareil) avec un verrouillage ou un délai
   progressif qui **survit** à la fermeture de la page et à une nouvelle connexion.
2. **Imposer un changement de PIN** à la première utilisation, avec une valeur **aléatoire par
   utilisateur** (6 chiffres minimum, séquences triviales interdites) ; ne jamais livrer un PIN
   identique pour tout un profil.
3. Exiger une **preuve supplémentaire** (mot de passe ressaisi ou code hors bande) avant
   l'enregistrement d'un nouvel appareil de confiance, et afficher la liste des appareils avec la
   date de dernier usage.
4. Alerter l'utilisateur (e-mail / notification) à chaque nouvel enregistrement d'appareil.
5. Journaliser et détecter les échecs de PIN répétés par compte et par adresse d'origine.

## Annexes

- Constat détaillé : [`../constats/12-double-auth-pin.md`](../constats/12-double-auth-pin.md)
- Vérifications négatives associées (à ne pas rapporter) : « Annuler » ferme bien l'accès sans
  session ; la confiance d'appareil est propre au compte (un autre compte du même navigateur reçoit
  le PIN) ; la réinitialisation passe par un flux hors bande, aucun contournement observé.
- Constat voisin : verrouillage du mot de passe exploitable en déni de service —
  [`R6-verrouillage-dos.md`](R6-verrouillage-dos.md).
