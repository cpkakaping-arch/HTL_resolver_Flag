# Rapport Yogosha — Dérivation du mot de passe par SHA-256 en une passe et stockage réversible côté serveur

**Auteur :** cpkakaping-arch
**Programme :** Bug Bounty Pédagogique — Hack Ton Lycée 2026
**Date de l'analyse :** 27 octobre 2026
**Instances concernées :** `0000112p` et `0000114p` (comportement identique, même version 2026.2.7)

---

## Champs à saisir dans le formulaire Yogosha

**Titre**

> Dérivation du mot de passe par un SHA-256 unique et stockage réversible imposé côté serveur (authentification PRONOTE)

**Vulnérabilité**

`Cryptographic Issues → Insufficient Computational Effort` (CWE-916), complété par
`Storing Passwords in a Recoverable Format` (CWE-257). Si la liste déroulante n'expose que des
entrées OWASP Web, l'entrée la plus proche est `Sensitive Data Exposure` ou
`Security Misconfiguration`.

**URL du périmètre**

`https://0000112p.index-education.net/pronote/eleve.html`

**Score CVSS (v4.0)**

Sévérité proposée : **Moyenne**. Vecteur :

```
CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N
```

Métriques à cocher dans l'éditeur CVSS du formulaire :

| Métrique | Valeur | Justification |
|---|---|---|
| Vecteur d'attaque (AV) | **Réseau (N)** | L'exploitation se fait à distance, sur la base ou une trace d'authentification. |
| Complexité de l'attaque (AC) | **Faible (L)** | Le hash se casse par dictionnaire avec des outils publics. |
| Conditions d'attaque (AT) | **Présent (P)** | Un prérequis est nécessaire : accès à la base/sauvegarde **ou** interception d'une session. C'est le prérequis qui fait la différence entre Moyenne et Élevée. |
| Privilèges requis (PR) | **Aucun (N)** | L'attaquant n'a pas besoin d'un compte sur la plateforme. |
| Interaction utilisateur (UI) | **Aucune (N)** | Aucune action de la victime n'est nécessaire. |
| Confidentialité système vulnérable (VC) | **Élevée (H)** | Les mots de passe en clair de tous les comptes de l'établissement. |
| Intégrité système vulnérable (VI) | **Inexistante (N)** | Le constat porte sur la confidentialité. |
| Disponibilité système vulnérable (VA) | **Inexistante (N)** | — |
| Sous-système (SC / SI / SA) | **N / N / N** | Impact limité au service lui-même. |

Note de transparence sur le score : le résultat dépend entièrement de la métrique `AT`. Si le client
considère que l'accès à la base est une condition déjà couverte par la métrique `PR` et retire `AT:P`,
le score monte d'environ deux points (Élevée). Nous avons retenu `AT:P` parce que l'accès à la base ou
à une trace d'authentification est un prérequis réel, non un privilège d'utilisateur.

---

## Description

Le mécanisme d'authentification de PRONOTE ne se contente pas d'un mot de passe envoyé au serveur :
le client calcule une réponse à un challenge. L'analyse du code exécuté par le navigateur montre
**comment** ce calcul est fait — et ce que ce choix impose au serveur.

Le client :

1. reçoit du serveur un aléa (`alea`) et un `challenge` ;
2. transforme le mot de passe par **un seul SHA-256** : `SHA256(alea ‖ motDePasse)` ;
3. construit une clé AES par **simple concaténation** : `clé = login + hash` ;
4. renvoie `AES(challenge, clé)`.

Le mot de passe lui-même ne circule pas en clair : c'est une bonne intention, et nous ne la contestons
pas. Le problème est ailleurs, à deux niveaux.

**Premier niveau — le hash est « rapide ».** Un unique SHA-256 ne coûte rien à calculer : aucune
itération, aucune exigence mémoire. Un attaquant qui obtient `SHA256(alea ‖ motDePasse)` teste les
candidats à plusieurs milliards d'essais par seconde sur une carte graphique. Une bibliothèque
publique de mots de passe suffit à retrouver, en quelques minutes, les mots de passe courts ou
courants — ce que sont précisément ceux d'un grand nombre d'élèves.

**Second niveau — le serveur doit conserver le mot de passe sous forme réversible.** C'est le point le
plus important, et il se déduit du protocole lui-même. Pour valider la réponse, le serveur doit
recalculer `clé = login + SHA256(alea ‖ motDePasse)` avec **l'aléa du moment**, aléa qui est
**différent à chaque tentative**. Or SHA-256 n'est pas inversible : un serveur qui ne stockerait que
`SHA256(motDePasse)` serait **incapable** de produire `SHA256(alea ‖ motDePasse)`. Il n'a donc d'autre
choix que de détenir le mot de passe sous une forme **réversible**.

La conséquence est simple à énoncer : une fuite de base de données, d'une sauvegarde ou d'un accès
administrateur expose les mots de passe **en clair** de tous les comptes de l'établissement. Et comme
les mots de passe sont réutilisés ailleurs, l'impact dépasse largement PRONOTE.

## Exemple concret

Extrait du bundle `eleve.js` servi à tout navigateur (code public, visible par « Afficher le code
source » ou dans l'onglet Réseau) :

```js
lMotDePasse = forge.md.sha256.create()
    .update(this.alea)
    .update(forge.util.encodeUtf8(lMotDePasse.trim()))
    .digest().toHex().toUpperCase();

getCle() {
  return this.tokenSAV ? this.tokenSAV
       : (this.pourENT ? '' : this.getLogin()) + this.getMotDePasse();
}
```

La recherche des fonctions de dérivation lente (`pbkdf2`, `bcrypt`, `scrypt`, `argon2`, `deriveKey`)
dans les bundles ne renvoie **aucun résultat** : seul un SHA-256 est employé.

Échange d'authentification observé :

```http
POST /pronote/appelfonction/3/<session>/<numero>
{"session":…,"no":"…","id":"Identification","dataSec":{"data":{"genreConnexion":0,
 "genreEspace":3,"identifiant":"<identifiant>"}}}
```

```json
{"id":"Identification","dataSec":{"data":{"alea":"{08947D80-1410-4333-044F-DE0C1B1A04E5}",
 "modeCompMdp":0,"modeCompLog":1,"challenge":"51820A3426F8DEEBDE8F243569675A61"}}}
```

Puis, à l'étape suivante :

```json
{"id":"Authentification","dataSec":{"data":{"connexion":0,
 "challenge":"c0cef68a3733e95bef5e4de0c38f4f840599727609a90e0be720a1483b9dc69cd7fbcdaca321ec69a81ee3d24c2cb0c4",
 "espace":3}}}
```

Le champ `challenge` ci-dessus est le résultat de `AES(challenge_serveur, login + SHA256(alea ‖ motDePasse))`.
C'est cette valeur que le serveur doit pouvoir recalculer pour authentifier — et c'est ce qui
l'oblige à détenir le mot de passe de façon réversible.

## Preuve de concept

1. Ouvrir `https://0000112p.index-education.net/pronote/eleve.html` et afficher le code source, ou
   inspecter les fichiers JS chargés (onglet « Réseau » des outils de développement).
2. Rechercher `sha256` dans le bundle : la seule occurrence liée à l'authentification est celle
   ci-dessus, appliquée à `alea + motDePasse`, **sans itération**.
3. Rechercher `pbkdf2`, `bcrypt`, `scrypt`, `argon2` : aucun résultat.
4. Dans l'onglet « Réseau », déclencher une connexion et observer la réponse à `Identification` :
   elle contient `alea` et `challenge` en clair, avec un aléa **différent à chaque tentative**.
5. Comparer deux tentatives successives : les deux aléas diffèrent. En déduire que le serveur ne peut
   pas reproduire `SHA256(alea ‖ motDePasse)` à partir d'un simple hash stocké — il lui faut donc le
   mot de passe sous forme réversible, ou un déchiffrement.

Aucun mot de passe n'a été extrait et aucune base n'a été consultée : le constat est établi par
lecture du code client et par déduction sur le protocole.

## Impact

- **Fuite de base ou de sauvegarde** : divulgation des mots de passe en clair de l'ensemble des
  comptes de l'établissement (élèves, responsables, enseignants, personnels).
- **Réutilisation** : ces mots de passe servent souvent à d'autres services ; l'impact sort du
  périmètre de PRONOTE et touche la vie privée des familles.
- **Interception** : combinée à une capture de session ou à un journal applicatif, la faiblesse du
  hash rend le mot de passe cassable par dictionnaire en quelques minutes, sans coût mémoire.
- **Escalade** : correspondances, notes, données médicales et pièces justificatives deviennent
  accessibles avec un compte légitime compromis.

## Pistes de remédiation

1. **Remplacer le schéma par un échange à connaissance nulle** (PAKE, SRP ou OPAQUE). Le serveur ne
   détient alors aucun équivalent réutilisable du mot de passe : c'est la seule correction qui
   supprime **la cause** (stockage réversible) et non seulement son symptôme.
2. **À défaut, dériver la clé par un KDF lent et paramétrable** : PBKDF2-HMAC-SHA-256 avec au moins
   600 000 itérations, ou Argon2id, avec sel aléatoire par tentative et coût réévalué dans le temps.
   Cela neutralise la cassure par dictionnaire, sans corriger le stockage réversible.
3. **Ne pas concaténer le login** à la clé : utiliser le KDF sur `(sel ‖ motDePasse)` puis séparer
   explicitement clé d'authentification et clé de session.
4. **Si un stockage intermédiaire reste nécessaire côté serveur** : chiffrement applicatif avec clé
   conservée hors base (KMS ou HSM), rotation, journalisation des accès, et effacement de toute copie
   en clair, sauvegardes comprises.
5. **Politique de mots de passe** : longueur minimale, rejet des mots de passe déjà présents dans des
   fuites connues à la création et au changement, information des familles sur la réutilisation.

## Conclusion

PRONOTE protège le mot de passe en transit — il ne circule pas en clair — mais le transforme par un
hachage trop rapide et le désigne comme clé de session, ce qui **contraint le serveur à en conserver
une forme réversible**. Ce n'est pas un défaut de configuration corrigible par un en-tête : c'est un
choix de conception du protocole d'authentification, et sa correction demande de remplacer le schéma
d'échange (PAKE/SRP/OPAQUE) ou, à défaut, d'employer un KDF lent. La mesure est peu coûteuse au regard
de l'enjeu : les mots de passe concernés appartiennent à des mineurs et à leurs familles, et sont
réutilisés en dehors de l'établissement.

## Annexes

- Fichier de constat détaillé : `constats/06-derivation-mot-de-passe.md`
- Version analysée : PRONOTE 2026.2.7 (les deux instances du périmètre)
- Limites : le stockage serveur n'a pas été observé directement ; le constat repose sur le protocole
  observé et sur le code client. Aucune attaque hors ligne n'a été menée, aucun mot de passe extrait.
