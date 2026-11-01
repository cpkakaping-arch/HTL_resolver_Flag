# Rapports prêts à envoyer — Hack Ton Lycée 2026

Rapports rédigés pour le formulaire Yogosha, un fichier par constat. Chaque fichier contient les
champs du formulaire (titre, type, URL, CVSS, sévérité), la description, la preuve de concept
détaillée, les pistes de remédiation et une conclusion.

**Auteur indiqué dans les rapports :** cpkakaping-arch.

## Ordre de soumission

| Priorité | Fichier | Constat | Sévérité | À envoyer ? |
|---|---|---|---|---|
| 1 | [R1-clickjacking.md](R1-clickjacking.md) | Clickjacking de la page de connexion (aucun `X-Frame-Options`, aucune CSP `frame-ancestors`) | **Moyenne** (CVSS v4.0 : 5.1) | **Oui** |
| 2 | [R8-reconnexion-pin-seul-facteur.md](R8-reconnexion-pin-seul-facteur.md) | Reconnexion sans mot de passe : un onglet neuf n'exige que le PIN, dont le défaut est `0000` | **Moyenne** (CWE-287 + CWE-1392) — élevée en poste partagé | **Oui** — mais assumer les limites (observé une fois, état à usage unique) |
| 3 | [R4-derivation-mot-de-passe.md](R4-derivation-mot-de-passe.md) | Dérivation du mot de passe par un SHA-256 unique et stockage réversible imposé côté serveur | **Moyenne** (CWE-916 + CWE-257) | **Oui** |
| 4 | [R9-mot-de-passe-cle-aes.md](R9-mot-de-passe-cle-aes.md) | Le mot de passe sert de clé AES : aucune dérivation, clé immuable, RSA-1024 statique | **Moyenne** (CWE-916 + CWE-327) | **Oui** — prérequis technique du correctif de R4 |
| 5 | [R2-postmessage-token-sav.md](R2-postmessage-token-sav.md) | `postMessage` sans contrôle d'origine → authentification forcée (`tokenSAV`) | **Faible** (CVSS v4.0 : 2.1) | **Oui** |
| 6 | [R5-misconfiguration-csp.md](R5-misconfiguration-csp.md) | CSP préparée mais jamais transmise ; en-têtes de sécurité absents des réponses d'erreur | **Faible** (A05:2021) | **Oui** |
| 7 | [R6-verrouillage-dos.md](R6-verrouillage-dos.md) | Déni de service par verrouillage de compte (4-5 échecs → ~30 min) | **Faible** (CWE-799) | **Oui** — à présenter en connaissance de cause (déni de service, pas d'atteinte aux données) |
| 8 | [R7-double-auth-pin.md](R7-double-auth-pin.md) | Second facteur PIN : code par défaut commun à tout un profil et limite de 3 essais remise à zéro à chaque connexion | **Faible** (CWE-307 + CWE-1392) | **Oui** — **Moyenne** si le client considère les codes PIN comme des secrets |
| — | [R3-fuite-version-annexe.md](R3-fuite-version-annexe.md) | Version et pile divulguées dans l'en-tête `Server` | Informatif (CVSS v4.0 : 0.0) | **Non** — annexe à joindre à R1 ou R2, jamais seule |

Les constats correspondants restent disponibles dans [../constats/](../constats) pour l'historique
technique ; les rapports ci-dessus sont la version destinée au client.

## À faire avant d'envoyer

1. **Se reconnecter au VPN Yogosha** et refaire une passe de vérification des deux constats depuis
   le tunnel, pour que les preuves correspondent aux conditions exigées par le programme (voir
   [../etat-vpn.md](../etat-vpn.md)).
2. Prendre **une capture d'écran** par rapport :
   - R1 : la page `iframe.html` ouverte, montrant le formulaire PRONOTE rendu à l'intérieur de
     l'iframe, et l'onglet « Réseau » montrant le statut `200` de la requête encadrée.
   - R2 : la console ou l'onglet « Réseau » de la fenêtre fille, montrant les requêtes
     `Identification` puis `Authentification` déclenchées par le message reçu — sans aucun jeton
     réel.
   - R8 : le dialogue « Mon code PIN » ouvert dans un onglet neuf **sans formulaire de connexion
     visible**, puis le dialogue « Enregistrer cet appareil » après saisie de `0000`.
3. Vérifier que les rapports ne contiennent **aucune donnée personnelle** d'élève, de famille ou de
   personnel : les extraits fournis sont soit des en-têtes HTTP, soit des identifiants de test, soit
   du code, ce qui est conforme.

## Rappels des règles du programme (appliqués à la rédaction)

- Ne pas modifier identifiants, mots de passe ou codes PIN.
- Ne pas exploiter au-delà de la preuve minimale : les deux PoC sont des démonstrations de
  déclenchement, sans lecture de données ni action persistante.
- Pas de rapport issu d'un outil automatisé : chaque constat est établi et reproduit manuellement,
  avec le détail des étapes.
- Ne pas divulguer publiquement avant autorisation écrite du client.

## Sévérités proposées et justification

L'éditeur du formulaire utilise **CVSS v4.0** (métriques `AT`, `VC/VI/VA`, `SC/SI/SA`). Les rapports
donnent le vecteur complet et le détail de chaque métrique :

| Rapport | Vecteur v4.0 | Score | Sévérité |
|---|---|---|---|
| R1 | `AV:N/AC:L/AT:N/PR:N/UI:A/VC:N/VI:L/VA:N/SC:N/SI:N/SA:N` | 5.1 | Moyenne |
| R8 | `AV:L/AC:L/AT:P/PR:N/UI:N/VC:H/VI:L/VA:N/SC:N/SI:N/SA:N` | à calculer dans l'éditeur | Moyenne — **élevée** en poste partagé (argumenté dans le rapport) |
| R2 | `AV:N/AC:L/AT:P/PR:N/UI:A/VC:N/VI:L/VA:N/SC:N/SI:N/SA:N` | 2.1 | Faible |
| R9 | `AV:N/AC:L/AT:P/PR:N/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N` | à calculer dans l'éditeur | Moyenne |
| R3 | `AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:N/SC:N/SI:N/SA:N` | 0.0 | Informatif |

**R8 est le seul rapport qui donne un accès en lecture aux données** (`VC:H`) : c'est aussi le seul
dont la sévérité dépend du contexte de déploiement (poste partagé ou non), ce qui est argumenté dans
le rapport lui-même. Les autres ne permettent ni lecture de données ni élévation de privilèges : les
annoncer plus sévères qu'ils ne sont affaiblirait la revue. Des notes de transparence expliquent,
dans chaque rapport, quelle métrique fait varier le score (`VI:L` pour R1, `AT:P` pour R2 et R8).

Le verrouillage (R6) est un déni de service : sa sévérité reste faible et il doit être présenté comme
tel. R7 repose sur un mot de passe préalablement connu : sa sévérité reste faible tant que les codes
PIN sont traités comme des valeurs de commodité, et passe à moyenne s'ils sont des secrets.

> **Mise à jour du 27/10 (soirée).** Le terrain autrefois « en attente des comptes » est désormais
traité : contrôle d'accès entre profils, XSS stockée et transmission de session ont été éprouvés par
une méthode fiable et ont **résisté** (voir [../constats/07](../constats/07-correction-methodologie.md),
[10](../constats/10-verrouillage-authentification.md) et [11](../constats/11-controle-acces-114p-aesh-fichiers.md)).
> **Mise à jour du 30/10.** Le constat 17 (mot de passe utilisé comme clé AES) est mis en forme :
> c'est **R9**, quatrième rapport de sévérité Moyenne. Le compte est donc de **4 Moyennes** ; la
> cinquième reste la piste du `.html` déposé en ressource pédagogique, qui demande un dépôt manuel.
>
> **Mise à jour du 29/10.** La piste « second facteur PIN » est **close** : elle a produit R8
> (reconnexion sans mot de passe, PIN par défaut) en plus de R7. Il reste une seule piste moyenne
> ouverte : les **ressources pédagogiques servies en `text/html` sans `Content-Disposition`**
> (dépôt `.html` à tester, action d'écriture — voir [../constats/08](../constats/08-fichiers-deposes.md)).
> Les autres axes (IDOR, XSS, CSRF, SSRF, injection, traversée) ont été éprouvés et ont résisté ;
> le détail des négatifs est dans [../constats/00-controles-ok.md](../constats/00-controles-ok.md).
