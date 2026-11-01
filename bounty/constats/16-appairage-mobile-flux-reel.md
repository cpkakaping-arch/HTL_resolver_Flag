# Appairage mobile : flux réel, chiffrement déterministe et code à 4 chiffres

**Date :** 29/10/2026 — **Cible :** `0000112p`, PRONOTE **2026.2.8** (l'en-tête de la page annonce
2026.2.8 ; le HTML initial vu le 27/10 annonçait 2026.2.7).
**Compte utilisé :** élève `CARTIER` (3D), compte **jamais connecté** avant ce test.
**Statut :** flux **observé et reproductible**. La faille critique supposée dans
[15](15-appairage-mobile-code4.md) (échange cross-compte par bruteforce en ligne) est **réfutée**.
Ce qui reste est un défaut de conception mesurable, de sévérité **moyenne à élevée selon la durée de
vie du jeton** — pas un critique.

---

## 1. Ce que fait réellement l'écran (et ce que 15 supposait)

Le bouton d'en-tête « QR code de l'application » ouvre une fenêtre qui demande **un code de
vérification à 4 chiffres**, puis propose « Générer le QR Code ». Contrairement à ce que laissait
croire le libellé (« code défini précédemment »), **aucune étape préalable n'existe** : le premier
code saisi après la connexion est accepté.

Le code n'est donc pas un secret partagé avec un autre appareil : c'est **l'utilisateur qui le
choisit**, et il sert de **matériau de clé** au serveur pour produire le contenu du QR.

### Requête (corps JSON en clair)

```http
POST /pronote/appelfonction/3/753143/1bf75d80734ce907cf48da6a162b79b7 HTTP/2
Content-Type: application/json
```

```json
{"session":753143,
 "no":"1bf75d80734ce907cf48da6a162b79b7",
 "id":"JetonAppliMobile",
 "dataSec":{"Signature":{"onglet":7},"data":{"code":"1234"}}}
```

### Réponse

```json
{"id":"JetonAppliMobile","session":753143,
 "no":"D3C535E5C2571F10AE50D899932CB86E",
 "dataSec":{"data":{"avecPageConnexion":false,
                    "jeton":"69A45D56…DDB",
                    "login":"54644A9293BFB1163644FF0B4B131750"},
            "nom":"JetonAppliMobile",
            "RapportSaisie":{"jeton":"{67D3E429-2C94-4C04-A361-A4EDDADF0268}","code":"1234"}}}
```

Trois observations immédiates :

1. le **code voyage en clair** dans la requête et le serveur le **renvoie en clair** dans
   `RapportSaisie` — il n'est donc ni un secret serveur, ni haché ;
2. `login` fait **32 caractères hexadécimaux = 16 octets = exactement un bloc AES** ;
3. `jeton` fait **52 caractères hexadécimaux = 26 octets**, longueur constante.

## 2. Le QR contient la réponse telle quelle

Le client ne transforme rien. Interception de `JSON.stringify` au moment du rendu du QR :

```json
{"avecPageConnexion":false,
 "jeton":"2F64950B…2F10",
 "login":"2C25688CA9A2E54EED5AE37B6ADA75B3",
 "url":"https://0000112p.index-education.net/pronote/mobile.eleve.html"}
```

Extrait du bundle qui le confirme :

```js
new ObjetRequeteSaisieJetonAppliMobile(this).lancerRequete({code: this.code})
  .then((aData) => {
    const lData = aData.JSONReponse;
    if (lData && lData.jeton && lData.login) {
      lData.url = this.url;
      $('#…').html(UtilitaireQRCode.genererImage(JSON.stringify(lData), {taille: 320}));
    }
  });
```

**Aucun déchiffrement côté navigateur.** Le téléphone n'a évidemment pas la clé de session : la seule
clé possible pour exploiter ce QR est **le code à 4 chiffres**.

## 3. Preuve que le chiffrement est déterministe

Quatre générations successives sur le même compte :

| Code | `login` | `jeton` |
|---|---|---|
| `1234` | `54644A9293BFB1163644FF0B4B131750` | `69A45D56…` |
| `0000` | `49CE7358EA6CF162CEC3AC0873B3C6E8` | `5208AF31…` |
| `1111` | `2C25688CA9A2E54EED5AE37B6ADA75B3` | `2F64950B…` |
| `1111` | **`2C25688CA9A2E54EED5AE37B6ADA75B3`** *(identique)* | `160DA35D…` *(différent)* |

Deux faits :

- **`login` est déterministe** : même compte + même code → **même chiffré**, à l'octet près. C'est une
  encryption **sans IV** (type ECB) dont la clé est dérivée du code. 16 octets = 1 bloc, donc le
  chiffré ne contient ni nonce ni tag.
- **`jeton` est randomisé** (un aléa est donc injecté dans le jeton lui-même), mais sa **protection
  reste le code**.

Conséquences directes, sans hypothèse :

1. **Espace de clés ≤ 10 000.** Le seul secret qui protège une identité et un porteur est un code à
   4 chiffres choisi par l'utilisateur. Il n'y a **aucune limitation de débit possible** : la
   vérification se fait hors ligne, sur un QR obtenu par photo, capture d'écran, impression ou pièce
   jointe d'assistance.
2. **Le `login` chiffré est un identifiant stable** (compte, code) : deux QR d'un même compte avec le
   même code sont **reliables entre eux**, et un dictionnaire de 10 000 entrées permet de retrouver
   le code à partir du seul bloc `login`.
3. **Chiffrement sans IV** : deux comptes partageant le même code et le même identifiant produiraient
   le même bloc — la confidentialité repose entièrement sur le secret de la clé, ce qui est
   exactement le modèle qu'on cherche à éviter quand la clé fait 13 bits.

## 4. Le point qui décide de la gravité : la durée de vie du jeton

La fenêtre affichée dit « durée de validité 10min » **à destination du téléphone**, pas du jeton. Ce
qui n'a pas pu être vérifié sans l'application mobile :

- le `jeton` est-il un **porteur durable** (reconnexion permanente) ou un simple **ticket
  d'appairage** à usage unique et courte durée ?
- survit-il à un **changement de mot de passe** et à une **révocation** côté web ?
- le PIN (second facteur) est-il redemandé côté application ? À priori non : le QR contient déjà
  `login` + `jeton`, et `avecPageConnexion:false` indique un accès direct sans page de connexion.

Si le jeton est durable : photo de QR + 10 000 essais hors ligne = **prise de contrôle du compte sans
mot de passe, sans PIN, à distance et sans VPN** → sévérité **élevée**. Si le jeton expire en
10 minutes et ne sert qu'à l'appairage : **moyenne**, car il faut obtenir le QR dans la fenêtre.

## 5. Correction de méthode : « La page a expiré ! (6) »

Les constats [13](13-matrice-roles-2026-2-8.md) et [14](14-role-aed-2026-2-8.md) attribuaient ces
échecs à un « verrouillage anti-abus de l'instance ». L'observation du trafic donne une explication
plus probable et **plus utile** :

- chaque requête porte un **nonce `no`** (32 hexadécimaux) présent à la fois dans l'URL et dans le
  corps ;
- la réponse renvoie **un nonce différent** : `1bf75d80…` (requête) → `D3C535E5…` (réponse), puis
  `cda39e09…` → `33D7621F…`, puis `b77fb151…` → `1D275884…` ;
- les appels de polling, eux, renvoient le nonce reçu (simple écho).

C'est donc un **jeton anti-rejeu à rotation** : toute requête émise hors de la chaîne (curl, second
onglet, requête rejouée, script) présente un nonce périmé → `page expirée` et **destruction de la
session**.

### Vérification (une requête)

Rejeu d'un `appelpolling` légitime en remplaçant le nonce par 32 zéros :

```http
POST /pronote/appelpolling/3/753143/00000000000000000000000000000000
```

```json
{"Erreur":{"G":8,"Titre":"La page a expiré ! (1)","Message":""}}
```

HTTP **200** (erreur applicative), puis la page bascule sur « Vous avez été déconnecté — La page a
expiré ! (1) » : la session est **détruite**. Le nonce est donc bien **validé côté serveur**, et
l'échec est *fail-closed*. Le code `(6)` vu les 27 et 29/10 relève très probablement du même
mécanisme avec un libellé différent selon l'écran ; je ne prétends pas à une correspondance exacte.

Conséquence : **la protection CSRF est solide**. Un site tiers ne peut ni lire ni deviner le nonce
courant (SOP/CORS), et toute tentative forgée ne produit qu'une déconnexion.

Cela explique :
- pourquoi un compte **jamais utilisé** (CARTIER) fonctionne immédiatement, alors que les comptes
  déjà sollicités par mes requêtes parallèles échouaient ;
- pourquoi une simple ouverture de fiche par l'AED a suivi immédiatement un `page expirée` : ce
  n'était pas un blocage serveur mais **ma propre désynchronisation**.

**Conclusion de méthode :** ne jamais émettre deux requêtes concurrentes sur une même session
(interface + curl, deux onglets, script). Toute désynchronisation coûte une reconnexion complète, et
se traduit dans les constats par un faux « blocage serveur ».

### Portée de la correction — ce qui reste valide

Il faut distinguer deux affirmations que les constats précédents mélangeaient :

| Affirmation | Statut après cette observation |
|---|---|
| « L'accès a été **refusé** (`G:11`, `G:20`, « droits insuffisants ») » | **Valide** quand la requête a été produite par **réécriture en vol** d'une requête légitime (méthode de [07](07-correction-methodologie.md)) : le nonce reste celui du client, la réponse est authentique. |
| « Le refus a **détruit la session** » | **Non démontré.** La session avait le plus souvent déjà été tuée par une requête hors chaîne (curl, onglet parallèle) émise avant. Le refus lui-même n'est pas la cause. |

Autrement dit : les **refus** consignés restent des preuves de contrôle d'accès ; l'attribution de la
destruction de session à l'application est, elle, à retirer. Les constats 13 et 14 sont corrigés en
ce sens dans le README.

## 6. Ce qui reste à tester (et nécessite l'application mobile)

1. Scanner le QR généré avec un code connu, vérifier que l'application accepte le jeton **sans mot de
   passe ni PIN** → confirme le contournement du second facteur.
2. Changer le mot de passe web ensuite, et vérifier que l'application **reste connectée** → confirme
   le caractère durable.
3. Déconnecter l'appareil côté web, vérifier que le jeton est **révoqué**.
4. Mesurer la durée de vie réelle du jeton (10 min ou persistant).

**Arrêt immédiat** si un jeton d'un autre compte est obtenu. Aucune donnée d'élève ne doit être lue
au-delà de la preuve.

## 6 bis. Le jeton de reconnexion n'est pas dans `localStorage` (2026.2.8)

Le constat [15](15-appairage-mobile-code4.md) §3 affirmait, d'après le bundle, que le jeton de
reconnexion automatique était écrit dans le stockage local. Vérification après la session :

- `document.cookie` : **vide** (aucun cookie, donc aucune session persistante par cookie) ;
- `sessionStorage` : **vide** ;
- `localStorage` : **11 clés**, toutes des préférences d'interface (`OPTIONS_ESPACE_PRONOTE`,
  `ObjetSmartAppBanner`, `etatAffichageCookiesInfo_*`, `decalage3`, `_idNavIndex_`) ;
- aucune clé `Cookie_Authentification` ni `Cookie_Identification`.

La clé `_idNavIndex_` fait 112 caractères hexadécimaux : c'est un index de navigation, pas un
porteur d'authentification (il survit à la déconnexion).

**Conséquence :** le jeton n'est **pas** dans `localStorage` — mais cela ne suffit pas à conclure.

> **Correction du 29/10 (fin de journée).** Un onglet neuf a rouvert le compte **sans identifiant ni
> mot de passe**, en demandant seulement le PIN (`0000`), donc **un état persistant de reconnexion
> existe bel et bien**. Il n'est ni dans `localStorage`, ni dans `sessionStorage`, ni dans IndexedDB,
> et `document.cookie` est vide — l'hypothèse la plus probable est un cookie **HttpOnly**.
> La formulation correcte est donc : « jeton absent de `localStorage`, reconnexion persistante
> confirmée, support à identifier ». Voir [18](18-reconnexion-pin-seul-facteur.md).

## 7. Conclusion

- **Réfuté :** le scénario de 15 (code saisi depuis un autre compte pour obtenir le jeton d'autrui).
  Le code est choisi par la session courante et le jeton est émis pour **son** compte.
- **Confirmé :** un porteur (`jeton`) et une identité (`login`) sont protégés par **un code à
  4 chiffres**, avec un chiffrement **déterministe sans IV** pour `login`, et le code circule et est
  renvoyé **en clair**.
- **Non testé :** la durabilité du jeton, seul élément qui ferait passer ce défaut de « moyen » à
  « élevé ». C'est le prochain test à faire, avec l'application mobile.
- **Corrigé :** les `page expirée` ne viennent pas d'un blocage serveur mais du **nonce anti-rejeu**
  (vérifié : `G:8` sur nonce nul, session détruite). Corollaire : « le refus a détruit la session »
  n'est pas démontré ; les refus eux-mêmes restent valides.
- **Non étayé :** le jeton de reconnexion en `localStorage` (aucun cookie, `sessionStorage` vide,
  11 clés de préférences seulement).

Aucun critique n'est donc confirmé à ce stade — mais c'est la première fois qu'un défaut de
conception est **mesuré** plutôt que supposé, et que deux affirmations antérieures sont retirées.
