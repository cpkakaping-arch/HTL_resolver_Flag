# Appairage mobile : code à 4 chiffres → jeton + login (hypothèse critique)

**Date :** 29/10/2026 — **Cible :** `0000112p`, PRONOTE 2026.2.8.
**Statut :** ~~hypothèse non testée~~ → **testée le 29/10, hypothèse principale réfutée**.
Le flux réel, les preuves HTTP et l'analyse du chiffrement sont dans
[16-appairage-mobile-flux-reel.md](16-appairage-mobile-flux-reel.md). Résumé : le code est **choisi
par la session courante** et le jeton est émis pour **son** compte — il n'y a pas d'échange
cross-compte, donc pas de bruteforce en ligne à 10 000 essais. Le défaut réel est ailleurs : le QR
protège un porteur par un code de 13 bits, avec un `login` chiffré de façon **déterministe**.

## 1. Ce que le bundle montre

Chemin : `@cp/Espace/Script/Requetes/ObjetRequeteSaisieJetonAppliMobile`, enregistré sous le nom
d'API `JetonAppliMobile`, et `ObjetFicheAppliMobile` pour l'interface.

Extrait reconstitué :

```js
class ObjetRequeteSaisieJetonAppliMobile extends ObjetRequeteSaisie {}
ObjetRequeteSaisieJetonAppliMobile.inscrire('JetonAppliMobile');

// interface
this.code = '';                       // 4 caractères
getDisabled: () => !this.code || this.code.length !== 4;

new ObjetRequeteSaisieJetonAppliMobile(this)
  .lancerRequete({ code: this.code })
  .then((aData) => {
    const lData = aData.JSONReponse;
    if (lData && lData.jeton && lData.login) {
      lData.url = this.url;
      // QR = JSON.stringify({ jeton, login, url })
      $('#' + this.idLienWrapper).html(
        UtilitaireQRCode.genererImage(JSON.stringify(lData), { taille: 320 })
      );
    }
  });
```

Trois faits :

1. Le secret d'appairage est un **code de 4 caractères** — 10 000 combinaisons si numérique.
2. La réponse contient **`jeton` et `login`**, c'est-à-dire une identité et un porteur.
3. Ces deux valeurs sont ensuite **encodées en clair dans un QR code** (`JSON.stringify`).

## 2. Pourquoi c'est potentiellement critique

Si le serveur renvoie le jeton du compte auquel appartient le code — et non celui de la session qui
le saisit — alors un utilisateur authentifié peut :

1. ouvrir l'écran d'appairage avec **son** compte ;
2. saisir un code deviné (4 chiffres) ;
3. recevoir `{jeton, login}` du **compte cible** ;
4. se connecter à l'application mobile sous cette identité.

Deux conditions décident de la gravité :

| Condition | Si absente | Si présente |
|---|---|---|
| Le code est **lié à la session** qui l'a émis | pas d'échange cross-compte | échange cross-compte possible |
| L'échange est **limité en débit** et à **usage unique** | 10 000 essais suffisent | bruteforce impractical |

À 10 000 combinaisons et sans limitation, un script obtient un jeton en quelques minutes. C'est le
scénario qui transformerait cette hypothèse en **critique**. Aucun élément du bundle ne montre de
limitation côté client ; le contrôle, s'il existe, est serveur et n'a pas été observé.

## 3. Second point : jeton de reconnexion en `localStorage`

Le même bundle stocke le jeton de reconnexion automatique dans le stockage local :

```js
IELocalStorage.setItem(this.const.Cookie_Authentification, lJetonConnexionAuto);
IELocalStorage.setItem(this.const.Cookie_Identification, this.getLogin());
```

et le relit comme mot de passe :

```js
this.motDePasse = new ObjetElement(IELocalStorage.getItem(this.const.Cookie_Authentification));
```

Conséquences :

- le jeton est **persistant** et lisible par tout script de l'origine ;
- une XSS (même de faible portée) deviendrait une **prise de contrôle durable**, pas seulement une
  vol de session éphémère ;
- sur un poste partagé, quiconque accède au profil du navigateur récupère ce jeton.

Là encore, aucune XSS n'est confirmée à ce jour : ce point aggrave une faille hypothétique, il n'en
crée pas une.

> **Mise à jour du 29/10 (état observé en 2026.2.8).** Après une session élève réelle : aucun cookie,
> `sessionStorage` vide, et `localStorage` ne contient que 11 clés de préférences d'interface —
> **aucune clé `Cookie_Authentification`**. L'affirmation ci-dessus n'est donc **pas vérifiée** sur
> cette version : elle reste une lecture du bundle, pas un fait. Voir
> [16](16-appairage-mobile-flux-reel.md) §6 bis.

## 4. Test à mener (sous autorisation écrite)

Matériel : deux comptes de test, un navigateur pour chacun, l'application mobile ou son émulation.

1. Avec le compte A, ouvrir l'écran d'appairage et **générer un code** (côté A).
2. Avec le compte B, saisir ce code dans l'écran d'appairage.
3. Observer la réponse :
   - si `login` renvoyé est **A**, l'échange est cross-compte → critique à qualifier ;
   - si la requête est refusée (`G:…`), le contrôle est bon.
4. Répéter 20 fois avec des codes faux depuis B, puis une fois avec le bon code :
   - mesurer l'absence/la présence d'un verrouillage ou d'un délai.
5. Vérifier que le jeton est **à usage unique**, **révoqué** après usage, et qu'il expire.
6. Vérifier que le QR ne contient pas d'autre secret que `{jeton, login, url}`.

**Arrêt immédiat** dès qu'un jeton d'un autre compte est obtenu : une seule preuve, pas d'utilisation.

## 5. Conclusion

Ce n'est pas une vulnérabilité confirmée. C'est la **surface critique la plus concrète** découverte
depuis le début : un secret à 4 chiffres échangé contre un porteur, avec une identité renvoyée dans
la réponse. Le test tient en une dizaine de requêtes et doit être fait avant tout autre axe.

> **Mise à jour du 29/10 (test effectué).** Le test a été fait. Le scénario décrit ci-dessus est
> **réfuté** : le jeton est émis pour le compte de la session qui saisit le code, jamais pour un
> autre. Aucun échange cross-compte, donc aucune surface de bruteforce en ligne. Voir
> [16](16-appairage-mobile-flux-reel.md) pour ce qui reste vrai (protection du QR par 13 bits,
> `login` chiffré de façon déterministe, code transmis en clair).
