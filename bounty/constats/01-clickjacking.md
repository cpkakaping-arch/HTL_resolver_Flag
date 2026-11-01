# Clickjacking sur la page de connexion

## Résumé

Les pages de connexion des deux instances Pronote peuvent être chargées dans une iframe
tierce : aucune réponse n'envoie `X-Frame-Options` ni `Content-Security-Policy: frame-ancestors`.
Un site attaquant peut donc superposer un calque transparent sur le formulaire et détourner les
clics de l'utilisateur (saisie d'identifiants dans un formulaire piégé, ou connexion forcée à un
compte choisi par l'attaquant).

## Sévérité proposée

Moyenne — pas d'exfiltration directe de données, mais atteinte à l'intégrité de la session et
risque de phishing par superposition. Score CVSS **v4.0** : `5.1`
(`CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:A/VC:N/VI:L/VA:N/SC:N/SI:N/SA:N`). Le score retenu repose sur le
seul impact `VI:L` : le ramener à `VI:N` donnerait `0.0`.

## Actifs concernés

- `https://0000112p.index-education.net/pronote/`
- `https://0000114p.index-education.net/pronote/`
- Également vrai pour `eleve.html`, `parent.html`, `professeur.html`, `mobile.*.html`.

### Vérification sur les pages authentifiées (27/10, après connexion)

Contrôle refait **depuis une session authentifiée**, sur les réponses réellement servies à
l'utilisateur connecté :

| En-tête | `/pronote/eleve.html` | `/pronote/mobile.eleve.html` |
|---|---|---|
| `X-Frame-Options` | **absent** | **absent** |
| `Content-Security-Policy` | **absente** | **absente** |
| `Cache-Control` | `no-store, no-cache, must-revalidate` | idem |
| `Strict-Transport-Security` | présent | présent |
| `X-Content-Type-Options` | `nosniff` | `nosniff` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | idem |

Conséquence : le clickjacking ne se limite pas au formulaire de connexion. Une page tierce peut
encadrer l'**interface authentifiée** et superposer un calque sur n'importe quelle action
(envoi de message, validation d'une absence, changement d'onglet). Le `nonce` présent dans le
balisage des pages mobiles confirme qu'une CSP est prévue côté application mais n'est pas émise
côté serveur.

## Prérequis

Aucun compte. L'utilisateur doit visiter une page contrôlée par l'attaquant.

## Étapes de reproduction

1. Servir une page contenant :
   `<iframe src="https://0000112p.index-education.net/pronote/eleve.html?fd=1">` avec un
   `<div>` transparent positionné au-dessus du bouton « Se connecter ».
2. Constater que l'iframe rend la page de connexion (aucun refus du navigateur).
3. Un clic de l'utilisateur sur le calque déclenche l'action du formulaire sous-jacent.

Preuve locale : [../poc/clickjacking.html](../poc/clickjacking.html). L'iframe y charge bien un
document distant — vérifié par l'exception `SecurityError` à l'accès à `contentWindow.location`
(donc pas `about:blank`), et aucune erreur de type « Refused to display in a frame » dans la console.

## Preuve

En-têtes de réponse des deux hôtes (aucune occurrence de `x-frame-options` ni
`content-security-policy`) :

```
server: PRONOTE 2026.2.7 Microsoft-HTTPAPI/2.0
strict-transport-security: max-age=31536000; includeSubDomains
x-content-type-options: nosniff
referrer-policy: strict-origin-when-cross-origin
```

## Impact

Détournement de clics sur une page d'authentification d'un service scolaire : connexion forcée
(« login CSRF ») ou incitation à saisir des identifiants dans une interface piégée. Pas d'accès
direct aux données, mais vecteur de phishing crédible puisqu'il réutilise l'interface légitime.

## Remédiation

- Envoyer `Content-Security-Policy: frame-ancestors 'self'` (la page contient déjà un nonce, preuve
  qu'une CSP était prévue mais n'est pas émise).
- À défaut, `X-Frame-Options: SAMEORIGIN`.
- Ajouter un jeton anti-CSRF au formulaire de connexion (voir remarque ci-dessous).

## Remarque complémentaire

Le jeton `no` (32 hex) présent dans l'URL et le corps d'`appelfonction` est bien validé : une
requête avec un jeton nul renvoie `{"Erreur":{"G":14,"Titre":"La page a expiré ! (7)"}}`.
La protection anti-CSRF de l'API existe donc ; elle ne couvre pas le détournement de clic.
