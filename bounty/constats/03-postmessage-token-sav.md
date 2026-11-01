# `postMessage` sans contrôle d'origine → authentification forcée via `tokenSAV`

## Résumé

La page de connexion, lorsqu'elle est ouverte dans une fenêtre fille (`window.opener` présent),
installe un écouteur `message` qui accepte **n'importe quel message**, sans vérifier `event.origin`
ni `event.source`. Si le message contient un champ `tokenSAV`, il est adopté comme secret
d'authentification et une tentative de connexion est immédiatement déclenchée.

## Sévérité proposée

Faible. Pas d'accès aux données de la victime, mais possibilité de forcer une authentification avec
un jeton choisi par un tiers (login CSRF / détournement du flux SAV) et de provoquer des tentatives
répétées. Score CVSS **v4.0** : `2.1`
(`CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:A/VC:N/VI:L/VA:N/SC:N/SI:N/SA:N`), `AT:P` retenu car l'impact
complet suppose un jeton SAV valide non vérifié ; avec `AT:N` le score serait `5.1`.

## Actif concerné

`https://0000112p.index-education.net/pronote/eleve.html?fd=1` (code commun à tous les espaces).

## Preuve statique

Extrait de `eleve.js` (bundle public de l'espace élèves, version 2026.2.7) :

```js
if (window && window.opener) {
  window.addEventListener('message', this.messageTokenSAV.bind(this), false);
  window.opener.postMessage(JSON.stringify({loaded: true}), '*');
}

messageTokenSAV(aEvent) {
  if (aEvent && aEvent.data) {
    const lData = JSON.parse(aEvent.data);
    if (lData && lData.tokenSAV) {
      this.tokenSAV = lData.tokenSAV;
      this._authentificationTokenSAV();
    }
  }
}

_authentificationTokenSAV() {
  this.setTokenSAV(this.tokenSAV);
  this.identification();
}
```

`setTokenSAV` désactive le stockage du mot de passe et utilise le jeton comme matériau de clé
(`getCle()` renvoie `tokenSAV` en priorité), puis `identification()` envoie la requête
`appelfonction` correspondante.

## Reproduction (sans exploitation)

1. Depuis une page tierce : `const w = window.open('https://…/pronote/eleve.html?fd=1')`.
2. Quand la fenêtre est chargée : `w.postMessage(JSON.stringify({tokenSAV:'jeton-de-test'}), '*')`.
3. La fenêtre fille déclenche immédiatement `Identification` puis `Authentification` avec ce jeton,
   sans aucune validation d'origine.

## Impact

Un site tiers peut contraindre le navigateur d'un utilisateur à tenter une connexion avec un jeton
qui n'est pas le sien, et le placer dans un état d'authentification choisi (login CSRF). Combiné à
un jeton SAV valide, cela détourne le flux prévu pour l'assistance. Aucune lecture de données ni
élévation de privilèges démontrée à ce stade.

## Remédiation

- Vérifier `aEvent.origin` contre l'origine attendue **et** `aEvent.source === window.opener`.
- Valider le format et la longueur de `tokenSAV` avant usage.
- Supprimer l'écouteur dès la fin du flux, et ne pas accepter de message après l'initialisation.
- Remplacer `postMessage(..., '*')` par une origine explicite.

## Limite

Constat établi par analyse statique du bundle public ; l'impact exact dépend de la validité d'un
jeton SAV, non testable sans compte. Aucune requête offensive n'a été envoyée pour ce point.
