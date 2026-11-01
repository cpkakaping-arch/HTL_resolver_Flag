# Divulgation de version et de pile dans l'en-tête `Server`

## Résumé

Chaque réponse HTTP annonce la version exacte du logiciel et la pile serveur :
`server: PRONOTE 2026.2.7 Microsoft-HTTPAPI/2.0`. Un attaquant peut cibler directement les
vulnérabilités connues de cette version, sans phase d'empreinte.

## Sévérité proposée

Informatif. Sur la plupart des programmes, ce seul élément est considéré comme du durcissement et
non comme une vulnérabilité : **ne pas soumettre isolément**, à mentionner dans un rapport dont
l'impact est démontré. Score CVSS **v4.0** : `0.0`
(`CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:N/SC:N/SI:N/SA:N`) — aucune métrique d'impact
n'est affectée.

## Actifs concernés

Les deux instances (`0000112p`, `0000114p`), sur toutes les réponses testées, y compris les 404.

## Preuve

```
HTTP/2 200
server: PRONOTE 2026.2.7 Microsoft-HTTPAPI/2.0
```

Le titre des pages et le lien de pied de page répètent la même version, donc masquer l'en-tête seul
ne suffirait pas.

## Impact

Facilite l'exploitation de CVE touchant cette version, si une telle vulnérabilité existe et est
exploitable — ce qui reste à démontrer. Aucun accès direct.

## Remédiation

- Configurer IIS pour retirer ou généraliser l'en-tête `Server`
  (`<requestFiltering removeServerHeader="true">` ou module de réécriture).
- Éviter d'inscrire le numéro de version dans le titre et le pied de page publics.
