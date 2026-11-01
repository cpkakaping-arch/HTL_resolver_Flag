# CSP préparée mais jamais transmise, et en-têtes de sécurité absents des réponses d'erreur

## Champs à saisir dans le formulaire Yogosha

- **Titre** : CSP jamais transmise alors que les pages émettent des nonces — en-têtes de sécurité
  absents des réponses d'erreur
- **Catégorie** : OWASP A05:2021 — Security Misconfiguration (Web / Infrastructure)
- **Sévérité proposée** : Faible (la politique manquante n'est pas en soi exploitable ; elle prive
  l'application de sa défense en profondeur et aggrave tout futur défaut d'injection)
- **Actifs** : `https://0000112p.index-education.net/pronote/`,
  `https://0000114p.index-education.net/pronote/`
- **Authentification requise** : non
- **Reconfirmé le 29/10/2026 :** version 2026.2.8 — CSP absente sur les cinq espaces ; les réponses 404 ne portent toujours ni HSTS, ni `nosniff`, ni `Referrer-Policy`.

## Résumé

PRONOTE génère, sur **toutes ses pages d'espace**, des attributs `nonce` aléatoires sur ses balises
`<script>`. Ces attributs n'ont de sens que sous une politique `Content-Security-Policy` de type
`script-src 'nonce-…'`. Or **aucune CSP n'est jamais transmise** : ni en en-tête HTTP, ni en balise
`meta`, sur les sept pages vérifiées des cinq espaces.

L'application est donc équipée pour une CSP robuste — le nonce est correctement aléatoire à chaque
réponse — mais la politique n'arrive pas au navigateur : `nonce` reste un attribut décoratif.

Dans la même passe, les en-têtes de sécurité existants (`Strict-Transport-Security`,
`X-Content-Type-Options`, `Referrer-Policy`) ne sont présents que sur les réponses **200**. Les
réponses d'erreur (404 applicatif, 500) n'en portent **aucun**, alors que c'est précisément là que
`nosniff` importe le plus.

## Prérequis

Aucun. Les deux constats se reproduisent par requêtes HTTP simple, sans session.

## Étapes de reproduction

**Constat 1 — nonce sans politique**

1. Demander une page d'espace, par exemple :
   `curl -s -A "Mozilla/5.0 Chrome/140" https://0000112p.index-education.net/pronote/eleve.html`
2. Chercher les attributs `nonce` dans la réponse → 2 occurrences :
   `<script nonce="B79E9413E5FB5C46AEBB3A5E7F79C511">`
3. Chercher `Content-Security-Policy` dans la réponse, puis dans les en-têtes → **0 occurrence**
   dans les deux cas.
4. Répéter sur `parent.html`, `professeur.html`, `accompagnant.html`, `viescolaire.html` et les pages
   `mobile.*.html` : **même résultat partout**.
5. Recharger deux fois `mobile.eleve.html` : le nonce change à chaque réponse
   (`6B328798…` puis `8A8EB5E8…`) — le mécanisme est sain, seule la politique manque.

**Constat 2 — en-têtes uniquement sur les réponses 200**

1. Réponse 200 :
   `curl -sD - -o /dev/null https://0000112p.index-education.net/pronote/eleve.html`
   → `strict-transport-security`, `x-content-type-options: nosniff`, `referrer-policy` **présents**.
2. Réponse 404 :
   `curl -sD - -o /dev/null https://0000112p.index-education.net/pronote/inexistant.html`
   → **les trois sont absents**.
3. Réponse 500 :
   `curl -sD - -X POST -H "Content-Type: application/json" --data-binary '[]' \`
   `https://0000112p.index-education.net/pronote/appelfonction/1/1/00000000000000000000000000000000`
   → **HTTP 500**, corps vide, **aucun en-tête de sécurité**.

## Preuve

```
$ curl -s -A "Mozilla/5.0 Chrome/140" .../pronote/eleve.html | tr '>' '>\n' | grep -i nonce
<script nonce="B79E9413E5FB5C46AEBB3A5E7F79C511">
 <script nonce="B79E9413E5FB5C46AEBB3A5E7F79C511">(function(){

$ curl -s .../pronote/eleve.html | grep -ciE 'Content-Security-Policy'
0

$ curl -sD - -o /dev/null .../pronote/inexistant.html
HTTP/2 404
cache-control: no-cache
pragma: no-cache
content-length: 2871
content-type: text/html; charset=utf-8
server: PRONOTE 2026.2.7 Microsoft-HTTPAPI/2.0
(absent : strict-transport-security, x-content-type-options, referrer-policy)
```

Relevé comparatif des espaces :

| Page | attributs `nonce` | `Content-Security-Policy` |
|---|---|---|
| `eleve.html` | 2 | 0 |
| `parent.html` | 2 | 0 |
| `professeur.html` | 2 | 0 |
| `accompagnant.html` | 2 | 0 |
| `viescolaire.html` | 2 | 0 |
| `mobile.eleve.html` | 2 | 0 |

## Impact

- **Aucune protection `frame-ancestors`** : c'est le fondement du clickjacking déjà décrit par
  ailleurs, y compris sur les pages **authentifiées**.
- **Aucune défense en profondeur contre l'injection de script** : si une XSS est découverte, aucune
  politique ne limite son exécution, alors que l'infrastructure pour l'empêcher est déjà en place et
  fonctionnelle (nonces aléatoires).
- Les **réponses d'erreur** — 404 et 500 — sont servies sans `nosniff` ni HSTS : un contenu servi sur
  un chemin d'erreur n'est plus protégé du reniflage de type.

Le constat est de sévérité faible : rien n'est directement exploitable par la seule absence de CSP.
Il est rapporté parce qu'il est démontrable, qu'il concerne **les cinq espaces des deux instances** et
qu'il aggrave tout autre constat d'injection.

## Remédiation proposée

1. Transmettre effectivement la politique préparée, par en-tête HTTP, par exemple :
   `Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-<valeur>';
   object-src 'none'; base-uri 'none'; frame-ancestors 'self'`
2. Appliquer les en-têtes de sécurité depuis une **couche unique** afin qu'ils couvrent tous les
   codes de statut, y compris 404, 400 et 500.
3. Ajouter `Permissions-Policy` et les en-têtes `Cross-Origin-*` (`Cross-Origin-Opener-Policy`,
   `Cross-Origin-Resource-Policy`), aujourd'hui absents, pour compléter la posture.

## Annexe — constats annexes relevés dans la même passe (même catégorie)

1. **Corps de requête non validé** : envoyer `[]`, `"abc"` ou du texte brut à
   `/pronote/appelfonction/…` provoque une **HTTP 500** (corps vide, aucune trace) là où un 400 est
   attendu — le type du corps est supposé, jamais vérifié.
2. **Type MIME incohérent** : les réponses JSON de l'API sont annoncées
   `content-type: text/html; charset=UTF-8`.
3. **Cache** : `cache-control: no-cache` seul (sans `private` ni `no-store`) et aucun `Vary` sur des
   réponses personnalisées.
4. **Détection de navigateur contournable** : `?fd=1` sert l'application complète aux clients que la
   page refuse par ailleurs — sans impact, signalé pour information.

Ces quatre points sont documentés dans le constat interne
[09-misconfiguration.md](../constats/09-misconfiguration.md) ; ils ne sont pas exploitables en l'état
et ne constituent pas des rapports distincts.
