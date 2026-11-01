# Plan de test — Pronote (Hack Ton Lycée 2026)

Objectif : trouver des vulnérabilités **réelles et reproductibles** avec les comptes de test, sans
jamais sortir du périmètre ni dégrader le service. Chaque axe est associé à une preuve minimale et à
la règle de prudence correspondante.

## 0. Préparation

- [ ] VPN connecté et vérifié (TCP vers les cibles répond) — voir [etat-vpn.md](etat-vpn.md).
- [ ] Comptes de test récupérés : élève+parents, enseignant, AED, AESH.
- [ ] Navigateur avec proxy d'interception (Burp/Caido) et un second navigateur pour le profil B.
- [ ] Journal de session horodaté (`constats/journal.md`) : heure, compte, URL, requête, réponse.
- [ ] Ne jamais modifier mot de passe, identifiant ou PIN ; ne pas désactiver de compte.

## 1. Reconnaissance passive (aucun impact)

- [ ] Pages publiques : `/pronote/`, paramètres de connexion (`a=docs`, `a=login`), mentions de version.
- [ ] En-têtes et cookies de la page de connexion : `Server`, `Set-Cookie` (attributs `Secure`,
  `HttpOnly`, `SameSite`), CSP, HSTS, cache.
- [ ] `robots.txt`, `sitemap`, ressources JS publiques (noms de routes, endpoints legacy).
- [ ] Empreinte de version Pronote (sans requête intrusive) pour repérer des CVE connues ; une CVE
  ne suffit pas, il faut la preuve d'exploitabilité.

## 2. Authentification et session

- [ ] Cookie de session : entropie, rotation après connexion, invalidation à la déconnexion.
- [ ] Fixation de session : réutiliser un identifiant de session pré-connexion.
- [ ] Verrouillage / énumération de comptes sur la page de connexion (sans bruter : 3 essais max).
- [ ] Dépendance à des paramètres d'URL pour l'état d'authentification (bypass de login).
- [ ] Élévation via le sélecteur de profil (élève ↔ parent ↔ personnel) si présent.

## 3. Contrôle d'accès (priorité haute)

Le modèle décrit par le programme est riche : une ligne = un élève + ses responsables ; enseignants
sur leurs classes ; AED sur tous les individus ; AESH sur un seul élève. C'est le terrain classique
d'un contrôle d'accès mal recoupé.

- [ ] **IDOR/BOLA** : identifiants d'élèves, de classes, de documents, de messages, d'absences,
  d'emplois du temps — substituer un identifiant d'un autre élève/établissement et vérifier le refus
  côté serveur (pas seulement l'absence d'affichage).
- [ ] Passage d'un profil à l'autre avec le même cookie (élève → personnel).
- [ ] Élévation horizontale entre deux comptes de même rôle (deux élèves de classes différentes).
- [ ] AESH : tenter d'atteindre un élève non rattaché.
- [ ] AED : vérifier que l'accès en lecture ne permet pas d'écriture.
- [ ] Endpoints mobiles/legacy (`/pronote/mobile.*`, `eleve.*`, `GEST.*`) souvent moins contrôlés que
  l'interface web.

## 4. Fonctions métier sensibles

- [ ] Pièces jointes et documents (cahier de textes, bulletins, justificatifs) : contrôle d'accès au
  fichier lui-même, pas seulement au lien.
- [ ] Messagerie interne : accès aux fils d'autres utilisateurs, injection de contenu.
- [ ] Absences / punitions / notes : écriture non autorisée via requête forgée (vérifier le refus,
  puis **annuler** si un enregistrement de test est créé — ou ne pas le faire si irréversible).
- [ ] Export / impression / PDF : identifiants devinables, absence de contrôle.
- [ ] Notifications et comptes parents rattachés : fuite d'informations entre responsables.

## 5. Injections et rendu

- [ ] XSS stockée dans les champs libres visibles par un autre profil (nom, message, commentaire) —
  preuve par `alert(1)` sur son propre compte uniquement.
- [ ] XSS réfléchie via paramètres d'URL affichés (erreurs, recherche).
- [ ] Injection SQL : uniquement en aveugle et sans extraction massive ; s'arrêter à la preuve
  (booléenne ou temporelle).
- [ ] Injection de template / SSRF via les fonctions d'import ou de génération de documents.

## 6. Protections transverses

- [ ] CSRF sur les actions d'écriture (jeton présent, vérifié côté serveur, lié à la session).
- [ ] Upload : type, extension, taille, exécution, accès direct au fichier déposé.
- [ ] CORS : origine reflétée sur un endpoint authentifié.
- [ ] En-têtes (clickjacking, CSP) — sévérité faible, à ne rapporter qu'avec impact concret.

## 7. Règles d'arrêt

- Dès qu'un accès non autorisé est prouvé : **une** requête de démonstration, capture de la réponse
  minimale, puis arrêt. Ne pas parcourir les données obtenues.
- Aucune donnée réelle d'élève ne doit être copiée dans un rapport : masquer ou remplacer.
- Si une action peut créer un état persistant (message, absence, note), demander avant, ou utiliser
  uniquement une action réversible et la défaire immédiatement.
