# Dérivation du mot de passe : SHA-256 en une passe, et stockage réversible imposé côté serveur

Constat issu de la **lecture du code exécuté par le navigateur** (bundles publics) et de l'analyse des
échanges d'authentification observés. Il ne repose sur aucune exploitation : c'est une analyse de
conception, et ses limites sont explicitées en fin de note.

## 1. Le code d'authentification, tel qu'il est livré au navigateur

Extrait de `eleve.js` (bundle servi à tout client), classe du moteur de connexion :

```js
// transformation du mot de passe
lMotDePasse = forge.md.sha256.create()
    .update(this.alea)                                   // aléa renvoyé par le serveur
    .update(forge.util.encodeUtf8(lMotDePasse.trim()))    // mot de passe saisi
    .digest().toHex().toUpperCase();

// clé de session
getCle() {
  return this.tokenSAV ? this.tokenSAV
       : (this.pourENT ? '' : this.getLogin()) + this.getMotDePasse();
}

// réponse au challenge
getNouveauChallenge(aChallenge) {
  return GCryptage.encrypter({
    genreCryptage: EGenreCryptage.AES,
    chaine: aChallenge,
    cle: GCryptage.getBuffer(this.getCle()),
    iv: this.getObjetCommunication().getIvAES()
  });
}
```

Aucune fonction de dérivation lente n'est employée : ni PBKDF2, ni bcrypt, ni scrypt, ni Argon2
(leur recherche dans les bundles ne renvoie rien). La transformation du mot de passe est **un unique
SHA-256**, et le résultat est **concaténé au login** pour former la clé AES qui protège ensuite la
session (numéros d'ordre, paramètres d'URL de fichiers).

## 2. Ce que le protocole impose au serveur

Échanges réellement observés :

| Étape | Requête | Réponse |
|---|---|---|
| 1 | `Identification {genreEspace, identifiant}` | `{alea: "{08947D80-…}", modeCompMdp: 0, modeCompLog: 1, challenge: "51820A34…"}` |
| 2 | `Authentification {connexion, challenge: "<96 hex>", espace}` | succès + `libelleUtil` |

Le client renvoie `AES(challenge, clé = login + SHA256(alea‖motDePasse))`. Pour valider cette réponse,
le serveur doit **recalculer la même clé**, donc connaître `SHA256(alea‖motDePasse)` pour l'aléa du
moment.

Or l'aléa est **neuf à chaque tentative** (valeur de type GUID v4, unique par connexion) et SHA-256
n'est pas inversible. Un serveur qui ne stockerait que `SHA256(motDePasse)` — ou tout autre hachage
non salé par l'aléa — serait **incapable** de produire `SHA256(alea‖motDePasse)`.

**Conclusion : pour que ce protocole fonctionne, le serveur doit détenir le mot de passe sous une
forme réversible.**

## 3. Faiblesses qui en découlent

**a) Stockage réversible des mots de passe (CWE-257).** Une fuite de base, d'une sauvegarde ou d'un
accès administrateur expose les mots de passe **en clair** — élèves, familles, personnels. Le lien de
rattachement est direct : les mots de passe réutilisés ailleurs (messagerie personnelle, réseaux
sociaux, autres services scolaires) deviennent exploitables hors de PRONOTE. Pour un établissement,
l'impact dépasse le périmètre applicatif.

**b) Effort de calcul insuffisant (CWE-916).** Même hors stockage, l'unique passe de SHA-256 est un
hash « rapide » : un attaquant qui obtient `SHA256(alea‖motDePasse)` (fuite de clé de session, journal,
trace réseau d'une session dont il connaît l'IV) teste les candidats à plusieurs milliards d'essais par
seconde sur GPU. Aucun coût mémoire, aucune itération ne ralentit l'attaque. Les mots de passe des
élèves sont courts et souvent devinables : le dictionnaire suffit.

**c) La clé de session est prévisible une fois le mot de passe cassé.** Comme la clé vaut
`login + hash`, casser le mot de passe donne la clé — et inversement, toute fuite de clé livre le
hash à casser.

## 4. Limites du constat (à assumer dans le rapport)

- Le **stockage côté serveur n'est pas observable** depuis l'extérieur. Le point 2 est une inférence
  contraignante, pas une lecture de base de données : nous ne pouvons pas exclure une protection
  supplémentaire (chiffrement de fichier, HSM) — mais aucun de ces mécanismes ne rend le stockage
  *irréversible*, ils déplacent seulement la clé.
- Aucune attaque hors ligne n'a été exécutée, et aucune tentative de récupération de mot de passe n'a
  été menée. Le hash n'a pas été extrait de la plateforme.
- Le trafic est protégé par TLS : l'attaque par dictionnaire suppose une interception préalable
  (proxy d'entreprise, journal applicatif, poste compromis) ou une fuite de base.

## 5. Remédiations proposées

1. **Remplacer le schéma par un échange à connaissance nulle** (PAKE) ou par **SRP / OPAQUE** :
   le serveur ne voit jamais d'équivalent de mot de passe réutilisable, et n'a plus besoin de le
   stocker de façon réversible. C'est la seule correction qui supprime la cause (point 2 et 3a).
2. **Si le schéma actuel doit être conservé** : dériver la clé par un KDF lent et paramétrable
   (PBKDF2-HMAC-SHA-256 avec ≥ 600 000 itérations, ou Argon2id) avec sel **aléatoire par tentative**
   et coût revu périodiquement. Cela ne corrige pas le point 3a mais neutralise le point 3b.
3. **Ne pas concaténer le login** dans la clé : utiliser le KDF sur `(sel ‖ motDePasse)` puis
   séparer explicitement clé d'authentification et clé de session.
4. **Côté serveur, si un stockage intermédiaire est inévitable** : chiffrement applicatif avec clé
   gérée hors base (KMS/HSM), rotation, journalisation des accès, et suppression de toute copie
   en clair (sauvegardes comprises).
5. **Accompagnement** : imposer une longueur minimale et détecter les mots de passe déjà présents
   dans des fuites connues à la création/changement.

## 6. Horodatage

Analyse menée le 27 octobre 2026 sur les bundles servis par `0000112p` (PRONOTE 2026.2.7) et sur les
échanges `Identification` / `Authentification` observés depuis une session de test. Aucune donnée
d'élève n'a été consultée pour ce constat.
