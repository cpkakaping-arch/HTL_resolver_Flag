# Fichiers déposés : extension conservée et `Content-Type` d'origine (à qualifier)

## Résumé

Les fichiers déposés dans le casier numérique sont servis sur le **même domaine** que l'application,
avec leur **extension et leur type d'origine conservés**. Un fichier `.html` déposé par un
enseignant est donc renvoyé en `Content-Type: text/html`, et son contenu est du HTML arbitraire.

Un en-tête `Content-Disposition: attachment` accompagne la réponse et **constitue l'unique
protection** contre l'exécution dans le navigateur. Cet en-tête n'est pas un mécanisme de sécurité
normalisé à cet effet et n'est pas honoré de la même façon dans tous les contextes de navigation.

## Sévérité proposée

**Faible**, en l'état — la protection `attachment` est effective sur les navigateurs courants. À
réévaluer si un chemin de rendu inline est trouvé (intégration dans une iframe, lecteur interne,
application mobile, ou tout client qui suit le type MIME plutôt que la disposition). Ce constat est
consigné comme **piste à qualifier**, pas comme vulnérabilité démontrée.

## Preuve

Environnement : PRONOTE 2026.2.7, instance `0000114p`, session **professeur** (compte de test du
programme), depuis le widget « Casier numérique » de la page d'accueil.

1. Le widget liste un fichier `2222222.html` (déposé le 26/10 par un compte de test).
2. Un clic déclenche la construction d'une URL de fichier :

```
FichiersExternes/22ff37a0bafd8b47b66d4efaf208c3c5e2d0d6ac089ae7558d2543cd4c2b62f2…/2222222.html?Session=6535212
```

3. Récupération de la ressource :

```
HTTP/1.1 200
Content-Type: text/html
Content-Disposition: attachment

<!DOCTYPE html>
<html><body><link rel="stylesheet" href="http://127.0.0.1:22"></body></html>
```

Le contenu ci-dessus est le test d'un autre participant ; il montre qu'un**HTML arbitraire est
stocké et resservi tel quel** par l'application.

## Analyse du mécanisme de référencement (contrôle réellement effectif)

L'URL est composée par le client :

```js
composeUrlFichier(aPrefix, aNomFichier, aParam) {
  lResult = aPrefix + '/';
  lResult += this.getChaineChiffreeAES(JSON.stringify(aParam));   // chiffré AVEC LA CLÉ DE SESSION
  lResult += '/' + aNomFichier + '?Session=' + this.NumeroDeSession;
  return lResult;
}
```

Le paramètre chiffré se déchiffre côté client en une référence d'objet ordinaire :

```json
{"N":"38#MQWdf2NxDmWL3Jytr8JHCGmJHnj5yqbUeJQBBdG0Czk","Actif":true}
```

**Le client contrôle donc intégralement le contenu du paramètre** (il détient la clé AES négociée).
La protection ne peut venir que du serveur, et elle vient bien de là :

| Blob forgé | Réponse |
|---|---|
| Blob légitime | **200**, fichier servi |
| Signature altérée d'un caractère | **404** |
| Numéro d'objet incrémenté (signature d'origine) | **404** |
| Sans signature (`{"N":"38"}`) | **404** |

La référence `<numéro>#<signature>` est donc **intégralement validée côté serveur** : impossible de
viser un objet dont on n'a pas reçu la référence. C'est un point solide du produit, cohérent avec la
correction de la vulnérabilité CVE-2025-69727 (photos de profil, corrigée en 2025.2.8, version
antérieure à la cible).

## Remédiation recommandée

1. Servir les fichiers déposés en `application/octet-stream` (ou via un domaine dédié sans cookies ni
   session), plutôt que de conserver le type MIME d'origine.
2. Restreindre les extensions acceptées au dépôt, ou renommer les fichiers stockés en retirant
   l'extension d'origine.
3. Conserver en tout état de cause `Content-Disposition: attachment` **et** `X-Content-Type-Options:
   nosniff` sur ces réponses (cette dernière n'a pas été relevée dans la réponse observée : à
   vérifier, elle renforcerait la protection).

## Complément du 27/10 (soirée) — le point de service des ressources ne protège pas par `attachment`

Deux fichiers servis par le **même mécanisme** (`FichiersExternes/<blob>/<nom>?Session=…`) mais par
un autre point de service — les **ressources pédagogiques** déposées par les professeurs — ont été
récupérés directement avec lecture des en-têtes (session élève FRAISSE, `0000112p`) :

| Fichier | Statut | `Content-Type` | `Content-Disposition` | `X-Content-Type-Options` |
|---|---|---|---|---|
| `bodack.mp3` | 200 | `audio/mpeg` | **absente** | `nosniff` |
| `9c1f_0yd9_210607.jpg` | 200 | `image/jpeg` | **absente** | `nosniff` |

- `nosniff` **est bien présent** (et il complète utilement `attachment` là où celui-ci est envoyé).
- En revanche, **aucun `Content-Disposition`** sur les ressources pédagogiques : elles sont servies
  « en ligne », avec leur type d'origine, dans l'origine de l'application.

Conséquence : si un fichier **`.html`** peut être déposé comme ressource pédagogique (le dépôt
standard de ressources accepte des types variés), il serait alors servi en `text/html` **sans**
`attachment`, donc rendu et exécuté dans l'origine de l'application — soit une XSS stockée à la
lecture. **Ce scénario n'a pas été testé** (il exige un dépôt de fichier, action d'écriture) : c'est
la piste à qualifier en priorité, avec l'accord de l'organisateur, ou à signaler telle quelle au
client.

La question à poser au client est explicite : le serveur applique-t-il `Content-Disposition:
attachment` **selon le type du fichier** (ce que suggère le cas `2222222.html` du casier) ou
**selon le point de service** (ce que suggère l'absence d'en-tête sur les ressources) ? Dans le
premier cas, la protection couvre aussi les ressources ; dans le second, non.
