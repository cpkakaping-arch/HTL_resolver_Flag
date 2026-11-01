# Redirace — writeup

**Flag :** `HTL{race_the_redirect_for_scope}`
**Catégorie :** web / OAuth2 / race condition
**Fichiers :** [solve.py](../redirace/solve.py), `authapi/app.py`, `adminbot/bot.py`

## Contexte

Un fournisseur OAuth (PassGate) expose `/par` (pushed authorization request),
`/token`, `/resource` et un inspecteur de callbacks `/inspect?state=...`. Le
client `passgate-console` a le scope `admin:read` dans ses `allowed_scopes`. Le
bot admin visite l'URL d'autorisation et le code est livré au `redirect_uri`.

## Vulnérabilités

Deux bugs se combinent.

### 1. Validation du `redirect_uri`

Le parseur d'URI de l'autorisation accepte une forme userinfo/backslash :

```
http://console.passgate.htl\@collector.passgate.htl:8004/cb
```

Le `\` est traité comme un séparateur par le navigateur/parseur permissif :
l'hôte effectif devient `collector.passgate.htl`, alors que la vérification
côté serveur voit encore `console.passgate.htl`. Le code d'autorisation du bot
arrive donc dans l'inspecteur contrôlé par l'attaquant.

### 2. Course à la redemption

`/token` fait :

```python
if code in USED: reject
USED.add(code)          # (ou équivalent)
if code in LIVE_GRANTS:
    scope = mask(requested_scope, allowed_scopes)
```

Entre le contrôle `used` et l'insertion, plusieurs requêtes concurrentes passent.
La première insère `LIVE_GRANTS[code]` ; les autres, déjà passées, prennent la
branche `LIVE_GRANTS` où le scope demandé est **masqué par `allowed_scopes`**
(qui contient `admin:read`). Elles obtiennent donc un token `admin:read` avec le
code du bot.

## Exploitation

1. `POST /par` avec `client_id=passgate-console`,
   `redirect_uri=http://console.passgate.htl\@collector.passgate.htl:8004/cb`
   et un `state` aléatoire.
2. Le bot visite l'URL ; poller `/inspect?state=...` jusqu'à récupérer le code.
3. Lancer 64 threads synchronisés sur une barrière : un avec
   `scope=openid profile`, les autres avec `scope=admin:read`, tous sur
   `POST /token` avec le même code.
4. Le premier `access_token` renvoyé avec `admin:read` dans `scope` sert à
   `GET /resource` avec `Authorization: Bearer ...`.

## Pourquoi ça marche

- Le `redirect_uri` est comparé à une chaîne tandis que la redirection effective
  est résolue par un parseur différent (confusion d'autorité).
- La redemption d'un code n'est pas atomique : un code à usage unique doit être
  consommé par une opération atomique (`compare-and-swap`), sinon des requêtes
  concurrentes observent un état intermédiaire.

## Correction

- Comparer le `redirect_uri` **exactement** (URI normalisée, pas de préfixe, pas
  de userinfo, pas de backslash), et refuser tout ce qui n'est pas une
  correspondance stricte enregistrée.
- Consommer le code atomiquement (transaction, `SELECT ... FOR UPDATE`, ou
  `SETNX`), et ne jamais accorder un scope dérivé après coup.

## Vérification

Après la course, `/resource` renvoie
`HTL{race_the_redirect_for_scope}`.
