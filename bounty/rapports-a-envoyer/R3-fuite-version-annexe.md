# Annexe informative — Divulgation de version et de pile dans l'en-tête `Server`

**Auteur :** cpkakaping-arch
**Programme :** Bug Bounty Pédagogique — Hack Ton Lycée 2026
**Date :** 27 octobre 2026

> **À ne pas soumettre comme rapport autonome.** Ce point relève du durcissement et non d'une
> vulnérabilité : il sera très probablement classé informatif, ou clôturé comme tel. Il est fourni
> ici pour être **joint en annexe** au rapport de clickjacking ou à celui du `postMessage`, où il
> complète utilement l'analyse d'exposition. Si le client souhaite une remontée séparée, elle peut
> être faite hors du programme, en simple recommandation.

---

## Champs du formulaire (si le client demande malgré tout une soumission séparée)

**Titre**

> Divulgation de la version applicative et de la pile serveur dans l'en-tête `Server`

**Vulnérabilité**

`OWASP Infrastructure → Information Leakage`

Entrée alternative si le client préfère le classer côté applicatif :
`OWASP Web → Security Misconfiguration`.

**URL du périmètre**

`https://0000112p.index-education.net/pronote/` et `https://0000114p.index-education.net/pronote/`

**Score CVSS (v4.0)**

`0.0` — vecteur `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:N/SC:N/SI:N/SA:N`
— sévérité **Informatif** (aucun impact mesuré au barème)

| Métrique | Valeur |
|---|---|
| Vecteur d'attaque (AV) | Réseau (N) |
| Complexité de l'attaque (AC) | Faible (L) |
| Conditions d'attaque (AT) | Inexistante (N) |
| Privilèges requis (PR) | Inexistant (N) |
| Interaction utilisateur (UI) | Inexistant (N) |
| Confidentialité système vulnérable (VC) | Inexistante (N) |
| Intégrité système vulnérable (VI) | Inexistante (N) |
| Disponibilité système vulnérable (VA) | Inexistante (N) |
| Confidentialité / Intégrité / Disponibilité sous-système (SC/SI/SA) | Inexistantes (N) |

Justification : aucune métrique d'impact n'est affectée — connaître un numéro de version ne donne
accès à aucune donnée et ne modifie aucun état. Retenir `VC:L` donnerait `6.9`, ce qui reviendrait à
traiter l'empreinte de version comme une perte de confidentialité : nous ne le faisons pas, ce
traitement étant celui qui fait clôturer en informatif.

## Description

Chaque réponse HTTP annonce la version exacte du logiciel et la pile serveur :

```
HTTP/2 200
server: PRONOTE 2026.2.7 Microsoft-HTTPAPI/2.0
```

L'information est également reprise dans le titre des pages et le lien de pied de page, donc
masquer l'en-tête seul ne suffirait pas à la supprimer.

## Exemple concret

1. `curl -sI 'https://0000112p.index-education.net/pronote/'` renvoie la ligne `server:` ci-dessus.
2. Le même bandeau apparaît sur les réponses `404`, sur les deux instances et sur toutes les pages
   testées.
3. Conséquence pratique : la version `2026.2.7` permet de cibler directement la documentation et
   les avis de sécurité correspondants, sans phase d'empreinte. À titre d'illustration, la seule CVE
   publique de PRONOTE ([CVE-2025-69727](https://nvd.nist.gov/vuln/detail/CVE-2025-69727)) concerne
   les versions **antérieures à 2025.2.8** : cette version n'est donc pas concernée, ce qui montre à
   la fois l'intérêt de l'information pour un attaquant et l'absence de faille exploitable par ce
   seul biais ici.

## Pistes de remédiation

- Configurer IIS pour retirer ou généraliser l'en-tête (`<requestFiltering
  removeServerHeader="true">` ou un module de réécriture de réponse).
- Éviter d'inscrire le numéro de version dans le titre des pages et dans le pied de page publics.
- Garder la version interne disponible dans les journaux et les diagnostics serveur uniquement.

## Conclusion

Il ne s'agit pas d'une vulnérabilité exploitable en soi : aucune CVE affectant la version observée
n'est applicable, et l'accès à l'application n'est pas facilité directement. C'est une facilité
d'empreinte à corriger lors d'une prochaine mise à jour, à mentionner dans un rapport dont l'impact
est démontré plutôt qu'à soumettre isolément.
