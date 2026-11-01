# Correction méthodologique majeure et tests refaits (27/10/2026, soirée)

## 1. Ce qui était faux dans les conclusions précédentes

Les tentatives de contrôle d'accès consignées jusqu'ici (§3 quater du journal, tests verticaux du
§3 octies) reposaient sur des appels construits à la main depuis la console :

```js
GApplication.communication.appelFonctionAsynchroneXML({ nom: 'ListeEleves', json: {}, ... })
```

Chaque appel produisait la réponse :

```json
{"id":"ListeEleves","session":…,"dataSec":{"data":{},"nom":"ListeEleves",
 "Signature":{"Erreur":true,"MessageErreur":"Vos droits sont insuffisants pour effectuer cette opération."}}}
```

**Ces refus ne prouvaient rien.** La preuve : la même construction, appliquée à `PageAccueil` —
une fonction que l'application utilise en permanence — produit **exactement le même refus** :

| Requête | Résultat |
|---|---|
| `PageAccueil` injecté avec `json: {}` | `Vos droits sont insuffisants` |
| `PageAccueil` injecté avec `json: {avecConseilDeClasse:true}` | `Vos droits sont insuffisants` |
| `PageAccueil` **envoyé par l'application** | 200, 72 Ko de données |

Autrement dit : **le chemin d'injection ne produit jamais d'appel valide**. Un refus obtenu par ce
chemin ne distingue pas « droit refusé » de « requête malformée ».

## 2. La cause racine : le bloc `dataSec.Signature`

Comparaison des corps de requête, à structure identique :

**Application (accepté)** :
```json
{"session":8399454,"no":"c3e48202…","id":"PageAccueil",
 "dataSec":{"Signature":{"membre":{"N":"46#…","G":4},"onglet":7},
            "data":{"avecConseilDeClasse":true,"dateGrille":{"_T":7,"V":"27/10/2026 0:0:0"},…}}}
```

**Injection (refusé)** :
```json
{"session":8399454,"no":"b5749c91…","id":"PageAccueil",
 "dataSec":{"avecConseilDeClasse":true}}
```

L'application place **toujours** ses paramètres dans `dataSec.data` et joint un bloc
`dataSec.Signature` portant le membre (espaces Parents/Accompagnants) et l'onglet courant. Sans ce
bloc, le serveur répond « droits insuffisants » — message générique qui masque l'absence de
signature. `appelFonctionAsynchroneXML` ne l'ajoute pas de lui-même : il n'est pas conçu pour être
appelé hors du cycle de l'application.

**Conséquence** : toutes les conclusions de contrôle d'accès tirées de cette méthode sont
**invalidées** et doivent être refaites.

## 3. La méthode fiable : réécriture en vol d'une requête légitime

La seule méthode probante consiste à laisser l'application émettre une requête **valide** et à
réécrire son corps au moment de l'envoi, en conservant le `no` (numéro d'ordre) et le bloc
`Signature` générés par l'application. Mise en œuvre dans le navigateur :

```js
const origSend = XMLHttpRequest.prototype.send;
XMLHttpRequest.prototype.send = function (corps) {
  if (typeof corps === 'string') corps = window.__mod ? (window.__mod(corps) || corps) : corps;
  return origSend.call(this, corps);
};
```

`window.__mod` réécrit alors sélectivement une requête ciblée. Chaque test compare ensuite la
**réponse du serveur** à celle de la requête non modifiée, toutes choses égales.

## 4. Tests refaits, résultats fiables

### 4.1 Contrôle du mécanisme (indispensable avant toute conclusion)

Depuis la session **élève**, appel avec enveloppe complète :

```json
{"Signature":{"onglet":7},"data":{"avecConseilDeClasse":true}}
```

→ **200, 17 659 caractères de données**. Le format d'appel est donc correct : les refus suivants
sont des refus réels.

### 4.2 Contrôle d'accès vertical — **refusé**

Depuis la session élève (FRAISSE Boris, 4A — droits `VoirTousLesEleves: false`) :

| Fonction | Enveloppe | Réponse |
|---|---|---|
| `ListeEleves` | `{Signature:{onglet:7},data:{}}` | **`Vos droits sont insuffisants pour effectuer cette opération.`** |

| `InfoMedicale` | `{Signature:{onglet:7},data:{}}` | **`{"Erreur":{"G":8,"Titre":"La page a expiré ! (1)"}}`** + session détruite |

Contrôle effectif, avec **deux formes de refus distinctes** : message de droits explicite pour
`ListeEleves`, rejet de session (`G:8`) pour `InfoMedicale` — exactement les deux formes déjà décrites
au §3 octies, mais cette fois obtenues par une méthode probante.

Effet secondaire observé : **le refus invalide la session** — la connexion suivante affiche
« Vous avez été déconnecté / La page a expiré ! (1) », et `GApplication.communication` passe à `null`.
Comportement *fail-closed* confirmé (déjà observé sur d'autres vecteurs). Conséquence pratique pour la
suite : **un test vertical refusé consomme une session**, d'où une reconnexion par tentative.

### 4.3 Contrôle d'accès horizontal (BOLA) — **paramètre ignoré, aucune escalade**

Test par réécriture en vol, depuis la session **élève** (FRAISSE). Requête émise par l'application :

```json
{"id":"DernieresNotes","dataSec":{"Signature":{"onglet":198},
 "data":{"Periode":{"N":"105#jrQmTxDi…","G":2,"L":"Trimestre 1"}}}}
```

Requête réécrite par l'intercepteur — **ajout** de la référence d'un élève non rattaché à cette
session (BLONDEAU Victoire, 3D, référence recueillie depuis la session AESH) :

```json
{"id":"DernieresNotes","dataSec":{
 "Signature":{"membre":{"N":"46#XF_1GHgliUqjPKLnrKt4D-3sP8b3PziGXcHRPF_hUrc","G":4},"onglet":198},
 "data":{"Periode":{"N":"105#jrQmTxDi…","G":2,"L":"Trimestre 1"}}}}
```

| Requête | `moyGenerale` | `moyGeneraleClasse` |
|---|---|---|
| Sans `membre` (légitime) | **11,83** | **13,93** |
| Avec `membre` = élève non rattaché | **11,83** | **13,93** |

Réponses **strictement identiques** : le serveur ignore la référence fournie et s'en tient à
l'identité de session. Aucune lecture de données d'autrui n'a donc eu lieu ; seules deux valeurs
agrégées ont été comparées. C'est un contrôle *fail-safe* correct.

Ce résultat **corrobore** le test (a) déjà consigné au §3 quater — mais il le corrobore désormais
par la méthode fiable, là où la première mesure était obtenue par un chemin non probant.

### 4.4 Cas non concluant à ne pas citer en l'état

Le refus de `ListeEleves` depuis la session **AESH** a été obtenu **avant** la découverte du bloc
`Signature` : cet appel ne portait pas d'enveloppe et ne prouve donc rien. Il doit être refait —
c'est d'autant plus important que ce profil porte le droit `consulterDonneesAdministrativesAutresEleves`
à `true` alors qu'il n'est rattaché qu'à un seul élève (BLONDEAU Victoire, 3D).

## 5. Ce qui reste ouvert

Les tests verticaux du §3 octies (onglets `InfoMedicale`, `ListeEleves`, noms de fonctions) sont à
refaire avec l'enveloppe complète, **une session par tentative refusée** puisque le refus invalide la
session. Sont prioritaires, par ordre de sensibilité :

1. `InfoMedicale` (données médicales) depuis l'élève ;
2. `ListePersonnels` / `ListeProfesseurs` (annuaire du personnel) ;
3. `FicheEleve` / `DocumentsEleve` / `DetailPIEleve` avec une référence d'autrui (horizontal, cette
   fois sur des objets et plus seulement sur un paramètre `membre` de fonction de consultation) ;
4. depuis l'AESH : `FicheEleve` sur un élève non rattaché, pour exercer le droit
   `consulterDonneesAdministrativesAutresEleves: true` chargé sur ce profil — **et refaire
   `ListeEleves`** avec l'enveloppe complète, le refus consigné étant non concluant (§4.4).
