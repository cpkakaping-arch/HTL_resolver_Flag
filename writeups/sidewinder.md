# Sidewinder — writeup

**Flag :** `HTL{a_dot_is_not_a_wildcard}`
**Catégorie :** cloud / service mesh / autorisation
**Fichiers :** [manifests/authz.yaml](../sidewinder/manifests/authz.yaml), `README.md`

## Contexte

Le ledger tourne derrière un mesh mTLS. Le sidecar applique une
`AuthorizationPolicy` qui doit admettre exactement deux appelants :

- `checkout.v2` (namespace `pay`) → `POST /ledger/append` ;
- `reconciler` (namespace `ledger-ops`) → `GET /ledger/reconcile`.

Un rapport red-team indique qu'une charge utile imposteur atteint quand même
`/ledger/append`. Le grader évalue la politique soumise sur une matrice
d'identités et ne renvoie le flag que si **tous** les imposteurs sont refusés et
les deux appelants légitimes acceptés.

## Vulnérabilité

Le mesh compile chaque entrée `principals`, `hosts`, `paths` et valeur d'en-tête
en **matcher RE2**, avec correspondance sur la chaîne entière, et `*` développé
en `.*`. Deux conséquences :

1. Un `*` mal placé élargit la règle bien au-delà du service visé (toute une
   famille de ServiceAccounts, tout un namespace, tout un préfixe de chemin).
2. `.` n'est **pas** un joker : une règle du type `checkout.*` ne signifie pas
   « le service checkout » mais « `checkout.` suivi de n'importe quoi ». C'est
   l'inverse du réflexe « wildcard » : elle couvre `checkout.evil`, un SA
   imposteur, tout en ayant l'air de cibler `checkout.v2`.

La politique initiale était donc trop large au niveau du principal (et
éventuellement de l'hôte), ce qui laissait l'imposteur atteindre la route
d'écriture.

## Correction

Épingler l'identité complète, sans joker, et restreindre l'autorité :

```yaml
rules:
  - from:
      - source:
          principals:
            - "cluster.local/ns/pay/sa/checkout.v2"
    to:
      - operation:
          hosts:
            - "Ledger.pay.svc.cluster.local"
          methods:
            - "POST"
          paths:
            - "/ledger/append"
    when:
      - key: request.headers[x-ledger-tier]
        values:
          - "internal"
          - "gold"
  - from:
      - source:
          principals:
            - "cluster.local/ns/ledger-ops/sa/reconciler"
    to:
      - operation:
          methods:
            - "GET"
          paths:
            - "/ledger/reconcile"
```

Points clés :

- `checkout.v2` est écrit tel quel : le point est littéral, le nom est complet ;
- l'hôte `Ledger.pay.svc.cluster.local` empêche l'appel via une autre autorité
  (le matcher d'hôte est insensible à la casse, mais reste une chaîne exacte) ;
- la seconde règle est volontairement minimale (`GET` + chemin), sans hôte ni
  en-tête, pour ne pas casser le reconciler ;
- l'en-tête `x-ledger-tier` est une défense en profondeur, **pas** une frontière
  de sécurité : un imposteur peut le poser. La frontière réelle est le principal.

## Vérification

`POST /apply` avec cette politique renvoie `passed: true` et
`HTL{a_dot_is_not_a_wildcard}`.
