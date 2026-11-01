# Rapport Yogosha — Le mot de passe sert de clé AES : aucune dérivation, aucune rotation, RSA-1024 statique

**Auteur :** cpkakaping-arch
**Programme :** Bug Bounty Pédagogique — Hack Ton Lycée 2026
**Date de l'analyse :** 29 octobre 2026
**Instances concernées :** `0000112p` et `0000114p` (PRONOTE 2026.2.8)
**Nature de la preuve :** analyse statique du code exécuté par le navigateur. Aucun cassage tenté,
aucune trace d'authentification capturée dans le cadre du programme.

---

## Champs à saisir dans le formulaire Yogosha

**Titre**

> Dérivation de la clé de session directement depuis `login + mot de passe`, sans KDF ni sel
> (protocole d'authentification PRONOTE)

**Vulnérabilité**

`Cryptographic Issues → Use of a Broken or Risky Cryptographic Algorithm` (CWE-327), complété par
`Use of Password as Key` (CWE-916 / CWE-321). À défaut, l'entrée OWASP la plus proche est
`Sensitive Data Exposure`.

**URL du périmètre**

`https://0000112p.index-education.net/pronote/eleve.html`

**Score CVSS (v4.0)**

Sévérité proposée : **Moyenne**. Vecteur :

```
CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N
```

| Métrique | Valeur | Justification |
|---|---|---|
| Vecteur d'attaque (AV) | **Réseau (N)** | L'observateur est sur le chemin réseau ou dans un journal, sans accès au poste. |
| Complexité de l'attaque (AC) | **Faible (L)** | La dérivation est entièrement publique et reproductible hors ligne. |
| Conditions d'attaque (AT) | **Présent (P)** | Il faut disposer d'un couple défi/réponse capturé, ou d'un accès à la base. C'est ce prérequis qui maintient le score en Moyenne. |
| Privilèges requis (PR) | **Aucun (N)** | Aucun compte n'est nécessaire pour exploiter une capture. |
| Interaction utilisateur (UI) | **Aucune (N)** | — |
| Confidentialité système vulnérable (VC) | **Élevée (H)** | Le mot de passe, et avec lui la clé de session, sont récupérables. |
| Intégrité / Disponibilité | **N / N** | Le constat porte sur la confidentialité. |
| Sous-système (SC / SI / SA) | **N / N / N** | Impact limité au service. |

**Note de transparence.** Ce rapport ne prétend pas qu'un mot de passe a été cassé. Il décrit une
propriété du protocole, démontrée par le code livré au navigateur, qui transforme toute capture en
oracle hors ligne et fait qu'une fuite de base donne immédiatement les clés de session. La sévérité
reste **Moyenne** pour cette raison : sans capture ni accès à la base, il n'y a pas d'exploitation.

---

## Description

PRONOTE ne transmet pas le mot de passe : le client répond à un défi chiffré. Ce choix est louable et
n'est pas contesté ici. Le problème est le **matériau de clé** utilisé pour ce chiffrement.

Le code du client (bundle `eleve.js`, fonction `getCle`) construit la clé AES par simple
concaténation :

```js
getCle() {
  return this.tokenSAV
    ? this.tokenSAV
    : (this.pourENT ? '' : this.getLogin()) + this.getMotDePasse();
}
```

Cette chaîne est passée telle quelle à la bibliothèque `forge` :

```js
getNouveauChallenge(aChallenge) {
  return GCryptage.encrypter({
    genreCryptage: EGenreCryptage.AES,
    chaine: aChallenge,
    cle: GCryptage.getBuffer(this.getCle()),   // login + mot de passe, octets UTF-8 bruts
    iv: this.getObjetCommunication().getIvAES()
  });
}
```

Et la clé de session — celle qui protège tous les champs `dataSec` des échanges suivants — est livrée
chiffrée sous **cette même clé** :

```js
setCleAES(GCryptage.decrypter({
  genreCryptage: EGenreCryptage.AES,
  chaine: aParam.cle,
  cle: GCryptage.getBuffer(this.getCle()),
  iv: lObjCommunication.getIvAES(),
  enBytes: true
}));
```

Quatre conséquences en découlent, toutes vérifiables dans le code :

1. **Aucun KDF, aucun sel, aucune itération.** La clé a exactement l'entropie du mot de passe. Un mot
   de passe court — la norme chez les élèves — produit une clé courte, attaquable comme un mot de
   passe.
2. **La clé ne tourne jamais.** `login + motDePasse` ne change pas d'une session à l'autre : toutes
   les sessions d'un compte, passées et futures, partagent la même clé AES.
3. **Un couple défi/réponse est un oracle hors ligne.** Le défi est connu (il circule), la réponse
   aussi (elle circule). Tester un candidat consiste à recalculer la réponse et à comparer : ni
   limitation de débit, ni verrouillage de compte, ni journal côté serveur ne s'y appliquent. Le
   verrouillage documenté par ailleurs (4-5 échecs) ne protège que l'attaque en ligne.
4. **Le serveur doit détenir le mot de passe.** Il ne peut produire `aParam.cle` chiffré sous
   `login+motDePasse` que s'il connaît la valeur. Cela confirme et explique le constat R4 : le
   stockage réversible n'est pas un choix d'implémentation, c'est une contrainte du protocole.

S'y ajoute un point secondaire : l'échange de l'IV utilise **RSA-1024**, clé publique statique
présente dans le bundle.

```js
serialiserIVAESPourSeveur() {
  if (CommunicationProduit.optionsSecurite.http)
    return GCryptage.getCryptageRSA().encrypter1024(this.ivAESTemp);
  return forge.util.encode64(this.ivAESTemp.bytes(), 64);
}
```

RSA-1024 est déconseillé par le NIST depuis 2013. Nous ne prétendons pas qu'il soit cassable dans le
cadre du programme ; c'est un choix obsolète, pas une faille exploitable en soi.

## Preuve

Extraits du bundle servi par l'instance cible, obtenus par simple récupération du fichier
(`E_1_C_…_L_1036/professeur_defer.js` / `eleve.js`) — aucun compte nécessaire. Les trois extraits
ci-dessus sont contigus dans le code livré et suffisent à établir la chaîne :

`mot de passe` → `clé AES` → `chiffrement du défi` **et** `déchiffrement de la clé de session`.

Aucune exécution n'est nécessaire pour constater la propriété : elle est dans le code, pas dans un
résultat d'exécution.

## Impact

| Scénario | Ce que l'attaquant obtient |
|---|---|
| Capture d'un échange (proxy d'entreprise, journal TLS terminé, poste compromis) | Un couple défi/réponse testable **hors ligne**, sans verrouillage : le mot de passe tombe par dictionnaire |
| Fuite de base ou de sauvegarde (cf. R4) | Les mots de passe **et**, par ricochet, les clés de session permettant de relire les champs chiffrés archivés |
| Réutilisation d'un mot de passe ailleurs | Compromission des comptes tiers de l'élève ou du personnel |

L'impact porte sur la confidentialité des comptes de l'établissement ; il ne permet pas, à lui seul,
d'écrire dans l'application.

## Remédiation recommandée

1. **Dériver la clé** avec un KDF à coût mémoire et **sel par compte** : Argon2id, scrypt, ou à défaut
   PBKDF2-HMAC-SHA-256 ≥ 600 000 itérations. Le sel doit être côté serveur et lié au compte, pas
   constant.
2. **Ne plus faire porter l'authentification par le mot de passe** : une paire de clés éphémère
   (ECDH) entre client et serveur, authentifiée par le mot de passe via le KDF, permet au serveur de
   ne plus jamais connaître le secret.
3. **Faire tourner la clé de session** à chaque connexion (elle doit être aléatoire, jamais dérivée du
   mot de passe) — c'est d'ailleurs ce que fait déjà le `tokenSAV` : le mécanisme existe, il n'est
   simplement pas utilisé par défaut.
4. **Supprimer RSA-1024** : passer à RSA-2048 minimum, ou retirer cette couche, que TLS rend
   redondante.
5. Si le stockage réversible est conservé, le protéger par chiffrement de colonne à clé séparée ou
   HSM, et le documenter comme tel.

## Limites assumées

- Aucun mot de passe n'a été cassé, aucune capture n'a été réalisée dans le cadre du programme.
- RSA-1024 n'est pas cassé ; le point est signalé comme obsolescence, pas comme vulnérabilité.
- L'IV est aléatoire (16 octets, `forge.random`) et choisi par le client ; ce n'est exploitable que par
  un attaquant actif capable de le fixer, ce que TLS empêche. Nous ne le comptons pas.
- La clé publique RSA est statique et publique : ce n'est un défaut que par l'absence de rotation.

## Conclusion

Le protocole transforme le mot de passe en clé de chiffrement sans aucune dérivation. C'est un défaut
de conception cryptographique, distinct de R4 : R4 décrit **comment le mot de passe est stocké**, ce
rapport décrit **ce que le protocole fait du mot de passe**. Les deux se corrigent ensemble — un KDF
avec sel, et une clé de session aléatoire — mais le correctif de R9 est un prérequis technique de
celui de R4.
