# Couche cryptographique : le mot de passe est la clé AES

**Date :** 29/10/2026 — **Cible :** `0000112p`, PRONOTE 2026.2.8.
**Méthode :** analyse statique de `eleve.js` (2,5 Mo) et `eleve_defer.js`, aucun paquet envoyé.
**Statut :** **fait de code**, pas une exploitation. Aucun cassage n'a été tenté.

---

## 1. Le flux réel

```js
// CommunicationProduit (constructeur)
this.cleAES    = new forge.util.ByteStringBuffer();   // vide au départ
this.ivAES     = new forge.util.ByteStringBuffer();
this.ivAESTemp = new forge.util.ByteStringBuffer(forge.random.getBytesSync(16));
```

```js
// au démarrage de session
lancerRequeteParametres() {
  new ObjetRequeteFonctionParametres(this)
    .lancerRequete({uuidRSA: this.getCommunication().serialiserIVAESPourSeveur()});
  this.getCommunication().setIvAES();       // ivAES = les 16 octets aléatoires
}

serialiserIVAESPourSeveur() {
  if (CommunicationProduit.optionsSecurite.http)
    return GCryptage.getCryptageRSA().encrypter1024(this.ivAESTemp);   // RSA 1024
  return forge.util.encode64(this.ivAESTemp.bytes(), 64);              // sinon : en clair
}
```

```js
// matériau de clé
getCle() {
  return this.tokenSAV
    ? this.tokenSAV
    : (this.pourENT ? '' : this.getLogin()) + this.getMotDePasse();
}

// réponse au défi d'authentification
getNouveauChallenge(aChallenge) {
  return GCryptage.encrypter({
    genreCryptage: EGenreCryptage.AES,
    chaine: aChallenge,
    cle: GCryptage.getBuffer(this.getCle()),   // <-- clé = login + mot de passe, brut
    iv: this.getObjetCommunication().getIvAES()
  });
}

// après succès : la clé de session arrive chiffrée sous cette même clé
setCleAES(GCryptage.decrypter({
  genreCryptage: EGenreCryptage.AES,
  chaine: aParam.cle,
  cle: GCryptage.getBuffer(this.getCle()),
  iv: lObjCommunication.getIvAES(),
  enBytes: true
}));
```

Trois faits :

1. La clé AES est **la concaténation du login et du mot de passe**, passée telle quelle à forge
   (`getBuffer` = octets UTF-8), **sans KDF, sans sel, sans itération**.
2. Le défi d'authentification est chiffré en AES avec cette clé : c'est ce qui permet au mot de passe
   de « ne pas circuler ».
3. La clé de session (`cleAES`, celle qui protège les champs `dataSec` chiffrés) est livrée par le
   serveur **chiffrée sous la même clé dérivée du mot de passe**.

## 2. Conséquences

| Conséquence | Pourquoi |
|---|---|
| **Le serveur doit connaître le mot de passe** | Il produit `aParam.cle` chiffré sous `login+motDePasse`. Il ne peut pas le faire avec un simple hash. Cela **explique et confirme** le constat [06](06-derivation-mot-de-passe.md) / R4 (stockage réversible imposé). |
| **Pas de rotation de clé** | `login+motDePasse` ne change pas d'une session à l'autre : deux sessions d'un même compte partagent la même clé AES, indéfiniment. |
| **Oracle hors ligne sur le mot de passe** | Un couple (défi, réponse) capturé permet de tester des candidats **hors ligne**, sans limitation de débit ni verrouillage. Le verrouillage de [10](10-verrouillage-authentification.md) et R6 ne protège plus dès qu'une trace existe (proxy, journal, capture). |
| **Une fuite de base donne aussi les clés de session** | Mots de passe en clair ⇒ clé AES recalculable ⇒ les champs chiffrés des échanges enregistrés deviennent lisibles. |
| **Entropie de clé = entropie du mot de passe** | Aucun étirement : un mot de passe faible donne une clé faible, et la clé est directement attaquable comme mot de passe. |

## 3. Ce qui n'est pas affirmé

- Aucun mot de passe n'a été cassé, aucune trace n'a été capturée dans le cadre du programme.
- RSA-1024 n'est **pas** cassé ; c'est un choix obsolète (NIST le déconseille depuis 2013), pas une
  faille exploitable ici.
- L'IV est aléatoire (16 octets, `forge.random`), il n'est pas prévisible. Le fait qu'il soit choisi
  par le client n'est exploitable qu'avec un attaquant actif capable de le fixer — TLS l'en empêche.
- La clé publique RSA est **statique et partagée** (présente dans le bundle) : ce n'est pas un défaut
  en soi pour du chiffrement de clé de session, seulement une absence de rotation par installation.

## 4. Qualification

- **CWE-916** (usage d'un mot de passe comme matériau de clé sans dérivation) et **CWE-321**
  (clé dérivée d'un secret de faible entropie, réutilisée).
- Sévérité : **Moyenne**, et surtout **facteur aggravant de R4** : elle démontre *pourquoi* le
  stockage réversible est une nécessité du protocole, et ce que cela coûte en cas de fuite.
- Ce n'est **pas** un critique : il faut une capture ou un accès à la base pour l'exploiter.

## 5. Recommandations (pour le rapport)

1. Dériver la clé avec un KDF à coût mémoire (PBKDF2 ≥ 600 000 itérations, scrypt ou Argon2id) et un
   **sel par compte**, côté client comme côté serveur.
2. Faire porter le défi par une paire de clés éphémère (ECDH) plutôt que par le mot de passe : le
   serveur n'a alors plus besoin de connaître le mot de passe.
3. Passer RSA-1024 à RSA-2048 minimum, ou supprimer cette couche (TLS la rend redondante).
4. Si le stockage réversible est conservé, le protéger par un HSM ou un chiffrement de colonne à clé
   séparée, et le documenter comme tel.
