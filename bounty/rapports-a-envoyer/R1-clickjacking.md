# Rapport Yogosha — Clickjacking sur la page de connexion PRONOTE

**Auteur :** cpkakaping-arch
**Programme :** Bug Bounty Pédagogique — Hack Ton Lycée 2026
**Date de la découverte et de la reproduction :** 27 octobre 2026
**Instances concernées :** `0000112p` et `0000114p`
**Reconfirmé le 29/10/2026 :** version 2026.2.8, `X-Frame-Options` et CSP toujours absents sur les cinq espaces.

---

## Champs à saisir dans le formulaire Yogosha

**Titre**

> Clickjacking sur la page de connexion PRONOTE — absence de `X-Frame-Options` et de `Content-Security-Policy: frame-ancestors`

**Vulnérabilité**

`OWASP Web → Security Misconfiguration`

C'est l'entrée de la liste déroulante qui correspond : le clickjacking n'a pas d'entrée propre, et
l'absence de `X-Frame-Options` et de `frame-ancestors` relève bien d'une mauvaise configuration des
en-têtes de réponse. Autre entrée défendable si le client préfère : `Insecure Design`.

**URL du périmètre**

`https://0000112p.index-education.net/pronote/eleve.html?fd=1`

**Score CVSS (v4.0)**

`5.1` — vecteur `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:A/VC:N/VI:L/VA:N/SC:N/SI:N/SA:N`
— sévérité **Moyenne**

Métriques à cocher dans l'éditeur CVSS du formulaire :

| Métrique | Valeur | Justification |
|---|---|---|
| Vecteur d'attaque (AV) | **Réseau (N)** | Le PoC est servi depuis n'importe quel site web. |
| Complexité de l'attaque (AC) | **Faible (L)** | Quelques lignes de HTML et de CSS, aucune condition particulière. |
| Conditions d'attaque (AT) | **Inexistante (N)** | Aucun prérequis de configuration ni de système. |
| Privilèges requis (PR) | **Inexistant (N)** | Aucun compte, aucun rôle, aucune session. |
| Interaction utilisateur (UI) | **Actif (A)** | La victime doit cliquer dans la zone recouverte. |
| Confidentialité système vulnérable (VC) | **Inexistante (N)** | Aucune donnée n'est lue. |
| Intégrité du système vulnérable (VI) | **Faible (L)** | La victime subit une action d'authentification qu'elle n'a pas décidée. |
| Disponibilité système vulnérable (VA) | **Inexistante (N)** | Le service reste disponible. |
| Confidentialité sous-système (SC) | **Inexistante (N)** | Aucun autre composant atteint. |
| Intégrité sous-système (SI) | **Inexistante (N)** | Idem. |
| Disponibilité sous-système (SA) | **Inexistante (N)** | Idem. |

Note de transparence : le score repose en partie sur `VI:L`. Si le client considère que le
détournement de clic sur une page de connexion n'atteint pas l'intégrité de la session, le simple
passage de `VI:L` à `VI:N` ramène le score à `0.0`. Nous avons retenu `VI:L` au titre du
détournement d'action subi par l'utilisateur.

---

## Description

Les pages de connexion de PRONOTE peuvent être chargées dans une iframe appartenant à un site tiers.
Aucune réponse HTTP testée n'émet `X-Frame-Options`, et aucune n'émet
`Content-Security-Policy: frame-ancestors`. Le navigateur n'a donc aucune raison de refuser
l'encadrement du formulaire d'authentification.

Cela ouvre deux scénarios concrets :

1. **Détournement de clic (clickjacking classique).** Un site tiers affiche la page de connexion
   réelle dans une iframe invisible ou semi-transparente, recouverte d'un calque qui capte les
   clics. L'utilisateur croit cliquer sur un élément anodin et valide en réalité une action dans le
   formulaire PRONOTE.
2. **Connexion forcée (login CSRF).** L'attaquant encadre la page de connexion, y saisit ou fait
   saisir ses **propres** identifiants, puis laisse la victime utiliser son navigateur en croyant
   être sur son compte. Tout ce que la victime dépose ensuite dans l'application (messages aux
   enseignants, documents, informations personnelles) est écrit dans le compte de l'attaquant.

Ce second scénario est le plus préoccupant dans un contexte scolaire : il ne donne pas seulement un
écran trompeur, il fait écrire des données personnelles d'élève ou de famille dans un compte
contrôlé par un tiers.

Toutes les pages publiques testées sont concernées, y compris les pages d'erreur. Le même
comportement a été constaté sur les deux instances du périmètre et sur plusieurs espaces
(`eleve.html`, `parent.html`, `professeur.html`, `mobile.*.html`).

**Le défaut ne s'arrête pas à l'authentification.** Contrôle refait depuis une session ouverte :
les réponses servies à l'utilisateur **connecté** (`/pronote/eleve.html`,
`/pronote/mobile.eleve.html`) n'émettent toujours ni `X-Frame-Options`, ni
`Content-Security-Policy` — alors qu'elles portent, elles, des données personnelles et des actions
métier. Un site tiers peut donc encadrer l'interface authentifiée et superposer un calque sur une
action réelle : envoyer un message, valider une absence, ouvrir une pièce jointe. L'impact n'est
plus seulement « la victime saisit ses identifiants » mais « la victime exécute une action dans
sa propre session sans le savoir ».

À noter aussi : `Cache-Control: no-store, no-cache, must-revalidate` est bien présent sur ces
pages, ce qui est correct — le défaut est bien limité au framage et à la CSP.

## Exemple concret

En-têtes réellement renvoyés par la page de connexion (les deux en-têtes de protection manquent) :

```
HTTP/2 200
server: PRONOTE 2026.2.7 Microsoft-HTTPAPI/2.0
strict-transport-security: max-age=31536000; includeSubDomains
x-content-type-options: nosniff
referrer-policy: strict-origin-when-cross-origin
```

Aucune occurrence de `x-frame-options` ni de `content-security-policy` — vérifiable en une requête :

```bash
curl -sI 'https://0000112p.index-education.net/pronote/eleve.html?fd=1' | grep -i -E 'frame|content-security'
# (aucune sortie)
```

## Preuve de concept

1. Créer le fichier HTML suivant `iframe.html` et le placer sur n'importe quel serveur web
   (site de l'attaquant, hébergement gratuit, ou même fichier local ouvert depuis le disque) :

   ```html
   <!DOCTYPE html>
   <html lang="fr">
   <head><meta charset="utf-8"><title>Page anodine</title>
   <style>
     .wrap { position: relative; width: 900px; height: 700px; }
     iframe { width: 900px; height: 700px; border: 0; }
     .overlay { position: absolute; inset: 0; background: transparent; cursor: pointer; }
   </style></head>
   <body>
     <h1>Bienvenue</h1>
     <div class="wrap">
       <iframe src="https://0000112p.index-education.net/pronote/eleve.html?fd=1"></iframe>
       <div class="overlay" title="calque qui capte les clics"></div>
     </div>
   </body>
   </html>
   ```

2. Ouvrir `iframe.html` dans le navigateur : **la page de connexion PRONOTE s'affiche à
   l'intérieur de l'iframe**, sans aucun refus du navigateur.

3. Vérifier qu'il s'agit bien du document distant et non d'une iframe vide — dans la console du
   navigateur :

   ```js
   document.querySelector('iframe').contentWindow.location.href
   // → SecurityError : accès refusé à un document d'une autre origine.
   //   La page est donc bien servie par index-education.net, pas un « about:blank ».
   ```

   Dans la console, aucune erreur du type `Refused to display ... in a frame because it set
   'X-Frame-Options'` n'apparaît, ce qui confirme l'absence de protection.

4. Cliquer sur la zone recouverte par le calque transparent : le clic est capté par l'overlay et
   peut être redirigé vers le bouton « Se connecter » situé en dessous. Un clic de l'utilisateur
   qui croit interagir avec la page d'accueil déclenche ainsi l'action du formulaire PRONOTE.

## Pistes de remédiation

- Émettre `Content-Security-Policy: frame-ancestors 'self'` sur l'ensemble des réponses de
  l'application, en-têtes compris. Les pages portent **déjà** deux attributs `nonce` aléatoires
  (`<script nonce="B79E9413…">`), recalculés à chaque réponse, sur les cinq espaces des deux
  instances — vérifié sur `eleve`, `parent`, `professeur`, `accompagnant`, `viescolaire` et les pages
  `mobile.*`. Aucune politique n'est jamais transmise, ni en en-tête ni en `meta` : la CSP est donc
  préparée dans le code mais non déployée, et le travail restant est une simple configuration.
  Détail complet : [R5](R5-misconfiguration-csp.md).
- À défaut de CSP, envoyer `X-Frame-Options: SAMEORIGIN` (compatibilité navigateurs anciens).
- Appliquer ces en-têtes à **toutes** les routes, y compris les pages d'erreur, les pages
  `mobile.*.html` et les redirections.
- Ajouter un jeton anti-CSRF vérifié côté serveur sur la soumission du formulaire de connexion,
  afin que le détournement de clic ne puisse pas aboutir à une session utilisable même si le
  framage était autorisé par un navigateur ancien.

## Conclusion

La page d'authentification de PRONOTE peut être encadrée par un site tiers, sans aucun en-tête de
protection contre le framage. Le constat est reproductible en quelques secondes, sans compte, sans
outil particulier, et il touche directement le point d'entrée du service : un utilisateur peut être
amené à saisir des identifiants dans une interface piégée, ou à travailler dans une session qui
n'est pas la sienne. La correction est peu coûteuse (deux en-têtes) et supprime la classe entière
de ces attaques.
