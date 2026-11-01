# Double authentification par code PIN — valeur par défaut de profil et limite d'essais non persistante

## Résumé

Depuis le 28/10, la connexion aux espaces PRONOTE est protégée par un **second facteur** : après le
mot de passe, un dialogue « Mon code PIN » demande 4 caractères sur un pavé numérique, et propose
d'enregistrer l'appareil comme « appareil de confiance » pour ne plus le redemander.

Deux faiblesses ont été mesurées sur ce mécanisme :

1. **Le code PIN par défaut est identique pour tout un profil.** Le jeu de test du programme donne
   `0000` aux deux élèves, `1111` aux deux responsables, `7777` aux AED/AESH et `9999` aux
   professeurs. La saisie de `0000` a été **acceptée du premier coup** pour l'élève GALLOIS, sans
   demande de changement. Un tiers qui obtient le mot de passe (réutilisation, observation, fuite)
   entre donc sans aucune difficulté : la « sécurisation renforcée » annoncée par l'interface ne
   protège que contre quelqu'un qui ne connaît **ni** le mot de passe **ni** le code du profil.
2. **La limite de 3 essais n'est pas persistante.** Après un code faux, l'interface affiche
   « L'authentification a échoué — Il vous reste 2 tentatives ». Mais après **rechargement de la page
   et nouvelle connexion** (mot de passe à nouveau correct), un nouvel essai faux réaffiche
   « Il vous reste 2 tentatives » : le compteur est **remis à zéro à chaque tentative de connexion**,
   il n'est pas attaché au compte. Le code à 4 chiffres (10 000 combinaisons) est donc énumérable
   par cycles de 3 essais, sans plafond cumulé — environ 3 334 connexions dans le pire cas, avec un
   mot de passe valide, ce qui reste automatisable.

À l'inverse, plusieurs points du mécanisme sont solides et méritent d'être notés : le mot de passe
est exigé **avant** le PIN, « Annuler » ferme bien l'accès (aucune session ouverte), la confiance
d'appareil est **propre au compte** (un autre compte du même navigateur reçoit de nouveau le PIN),
et la réinitialisation du PIN passe par un flux hors bande (aucun contournement observé ; le clic a
même renvoyé « L'authentification a échoué » sur cette instance).

## Sévérité proposée

**Faible** en l'état. Le second facteur n'est pas censé être infranchissable par quelqu'un qui détient
déjà le mot de passe, mais il est annoncé comme un renforcement (« Niveau de sécurité : Fort ») et
n'apporte ici qu'une barrière nominale. Si le client considère que les codes PIN distribués sont des
secrets (et non des valeurs de commodité), la sévérité passe à **Moyenne** : l'accès au compte est
alors obtenu avec le seul mot de passe.

## Actifs concernés

`0000112p` et `0000114p` — espaces Élèves, Parents, Professeurs, Accompagnants et Vie scolaire
(mécanisme commun, dialogue identique).

## Prérequis

- Pour le point 1 : connaître le mot de passe du compte visé (le PIN par défaut du profil suffit).
- Pour le point 2 : connaître le mot de passe du compte visé ; aucune autre condition.
- Aucune interaction de la victime.

## Étapes de reproduction

### 1. Code PIN par défaut accepté

1. Ouvrir `https://0000112p.index-education.net/pronote/eleve.html`.
2. Se connecter avec l'identifiant `GALLOIS` et le mot de passe du jeu de test.
3. Le dialogue « Mon code PIN » s'ouvre : *« Votre code est demandé à chaque connexion sur un
   appareil non enregistré »*.
4. Saisir `0000` sur le pavé (les chiffres sont mélangés à chaque affichage).
5. Le code est **accepté** et le dialogue « Enregistrer cet appareil » s'ouvre (nom de l'appareil,
   case « Il s'agit d'un appareil de confiance »). Aucun changement de code n'est imposé.

Le même code `0000` est fourni pour l'autre élève du jeu de test ; les codes `1111` (responsables),
`7777` (AED/AESH) et `9999` (professeurs) suivent le même modèle par rôle.

### 2. Limite d'essais remise à zéro à chaque connexion

1. Se déconnecter, puis se reconnecter avec l'identifiant `DDIAKITE` et le bon mot de passe (compte
   jamais utilisé dans ce navigateur : le PIN est bien demandé).
2. Saisir un code **faux** (par exemple `1234`).
3. Réponse : alerte « Information — L'authentification a échoué — **Il vous reste 2 tentatives** ».
4. **Recharger la page**, se reconnecter avec le même identifiant et le même mot de passe.
5. Le dialogue PIN s'ouvre de nouveau **sans compteur**. Saisir un nouveau code faux.
6. Réponse : « L'authentification a échoué — **Il vous reste 2 tentatives** » — le compteur n'a pas
   décrémenté d'une connexion à l'autre.

### 3. Points de contrôle vérifiés (négatifs, à ne pas rapporter)

| Test | Résultat |
|---|---|
| « Annuler » sur le dialogue PIN | Retour au formulaire, **aucune session** (fail-closed) |
| Confiance d'appareil partagée entre comptes | **Non** : `DDIAKITE`, sur le même navigateur, reçoit le PIN malgré l'appareil enregistré pour `GALLOIS` |
| Appareil enregistré, connexion ultérieure (nouvel onglet) | **Aucun PIN** redemandé — la confiance d'appareil fonctionne comme annoncé |
| « Réinitialiser mon code PIN » | Flux hors bande (traductions `CodeRecuPIN`, `NouveauCodePIN`) ; aucun contournement observé sur cette instance |

## Preuve

Dialogue initial (élève GALLOIS) :

```
Mon code PIN
Votre code est demandé à chaque connexion sur un appareil non enregistré
Mon code : [pavé 0-9 mélangé]
Réinitialiser mon code PIN
Annuler
```

Après le code `0000` : accepté, puis « Enregistrer cet appareil » (l'appareil `Freebuff-test`
apparaît ensuite dans Compte → Sécurisation du compte → Appareils enregistrés).

Après un code faux, deux flux distincts :

```
Flux 1 (après connexion)            → Information : « L'authentification a échoué »
                                                    « Il vous reste 2 tentatives »
Flux 2 (après rechargement + reconnexion, code faux)
                                    → Information : « L'authentification a échoué »
                                                    « Il vous reste 2 tentatives »
```

Le compteur ne diminue pas d'un flux à l'autre. Toutes les manipulations ont été faites sur les
**comptes de test du programme** ; aucun code PIN n'a été modifié.

## Impact

- **Contournement du second facteur** dès lors que le PIN est resté à sa valeur de profil (`0000`),
  avec pour seule condition la connaissance du mot de passe.
- **Énumération du PIN** possible sinon : 3 essais par connexion, sans compteur cumulé, soit
  ~3 334 connexions pour couvrir 10 000 combinaisons. L'attaque est bruyante mais automatisable et
  n'est pas bloquée par la limitation observée.
- Une fois le PIN franchi, l'attaquant peut **enregistrer son appareil** comme appareil de confiance
  et conserver l'accès sans repasser le PIN, ce qui aggrave la persistance de la compromission.

## Remédiation proposée

1. **Compter les échecs de PIN par compte** (et par appareil), avec un verrouillage ou un délai
   progressif qui **survit** à la fermeture de la page et à une nouvelle connexion.
2. **Imposer le changement du PIN** à la première utilisation, avec un code aléatoire par utilisateur
   (6 chiffres minimum, séquences triviales interdites) ; ne jamais livrer un PIN identique pour tout
   un profil.
3. Exiger une **preuve supplémentaire** (mot de passe ressaisi ou code hors bande) avant
   l'enregistrement d'un nouvel appareil de confiance.
4. Journaliser et alerter sur les échecs de PIN répétés par compte et par adresse d'origine.
5. À défaut, ne pas présenter ce mécanisme comme un niveau « Fort » dans l'interface.

## 5. Aggravation du 29/10 : le PIN peut devenir le **seul** facteur

Le PIN était jusqu'ici décrit comme un second facteur, demandé **en plus** du mot de passe. Un test
sur onglet neuf montre que ce n'est pas toujours vrai : tant que le navigateur détient l'état de
reconnexion persistant, **le mot de passe n'est plus demandé** et la fenêtre « Mon code PIN »
s'affiche directement. `0000` est accepté, puis l'application propose d'enregistrer l'appareil.

Conséquence : sur un poste déjà utilisé, la valeur par défaut `0000` suffit à rouvrir le compte. Le
scénario complet (poste partagé en salle informatique) et les corrections de méthode associées sont
dans [18-reconnexion-pin-seul-facteur.md](18-reconnexion-pin-seul-facteur.md).

## Annexes

- Capture d'écran : [`../preuves/r7-pin-tentatives.png`](../preuves/r7-pin-tentatives.png)
- Rapport destiné au formulaire : [`../rapports-a-envoyer/R7-double-auth-pin.md`](../rapports-a-envoyer/R7-double-auth-pin.md)
- Voisinage : verrouillage du mot de passe (déni de service) → [10](10-verrouillage-authentification.md).
