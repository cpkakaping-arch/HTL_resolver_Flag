# Triage de la liste « 100 vecteurs » appliquée à PRONOTE

La liste générique suppose une application REST classique (`?id=1234`, `/wp-config.php.bak`,
`/actuator/env`, dépôt de `.php`). La cible n'est pas cela. Ce document classe les quatre sections
pour éviter de tester 100 choses dont 70 ne peuvent pas exister ici.

## Le modèle réel de l'application

- Un **point d'entrée unique** : `POST appelfonction/<instance>/<session>/<nonce>` avec un corps JSON
  `{session, no, id, dataSec}`. Le `no` est un **nonce à usage unique** ; le `id` est le nom de la
  fonction (284 connues, cf. [recon/api-fonctions.md](recon/api-fonctions.md)).
- Les références d'objets sont de la forme `<numéro>#<HMAC>` **signées par utilisateur**. Altérer la
  signature, le numéro, ou la retirer donne **404** ; substituer la référence d'un autre compte donne
  `G:20` **et détruit la session**.
- Il n'existe **aucun paramètre `?id=`** à incrémenter, ni route REST, ni champ `role`/`isAdmin` dans
  les charges utiles : le rôle est porté par le compte côté serveur.

Conséquence : la majorité de la section 1 et une bonne part des sections 3 et 4 sont **structurellement
inapplicables**, et la section 2 est bloquée par la même limite que le reste — elle exige une écriture.

---

## 1. IDOR et contrôle d'accès (vecteurs 1-25)

| Vecteurs | Verdict | Base |
|---|---|---|
| 1-5 (`?id=`, `?user_id=`, `?file=`, `?msg_id=`) | **Inapplicable** : aucun identifiant numérique en paramètre. Les objets passent par `<num>#<HMAC>` | Tests 08 et 11 |
| 6-10 (`isAdmin`, `role`, `privileges`) | **Inapplicable** : aucun de ces champs n'est lu depuis le client ; le changement d'espace est refusé côté serveur | Constat 13 |
| 11-13 (hex, base64, HPP) | **Inapplicable** : la référence n'est pas un entier mais un couple signé | 08 |
| 14-17 (vide, joker, négatif, débordement) | **Fermé** : signature absente ou incohérente → 404 | 08 |
| 18 (UUID volé) | **Sans objet** : pas d'UUID ; les références sont liées au compte, donc non rejouables | 11.2 |
| 19-22 (GET→POST/PUT/DELETE, PATCH) | **Fermé** : une seule méthode, corps signé ; toute altération = `G:20` + session détruite | 13 |
| 23-25 (`X-Forwarded-For`, IP locale) | **Non testé, faible valeur** : aucune autorisation fondée sur l'IP n'a été observée | — |

**Reste réellement ouvert** : les références de l'API mobile (`JetonAppliMobile`, qui crée un état) et
les copies d'élèves (`TelechargerCopiesEleves`, `TravauxRendus`). Deux tests, pas vingt-cinq.

## 2. XSS (vecteurs 26-50)

Les 25 payloads ne sont pas 25 tests : ce sont des variantes d'écriture dans **un seul type de champ**.
Trois champs seulement sont des sinks plausibles : corps de message, `libelleHtml`/`feedback` de QCM,
corps d'actualité.

| Point | Verdict |
|---|---|
| Échantillon stocké déjà présent (bandeau d'alerte, `<img onerror>`) | **Rendu en texte**, aucun élément vivant (constat 11.6) |
| Corps d'actualité dans le JSON de liste | **Absent** : la liste ne transporte que l'en-tête ; le corps n'est servi qu'au détail |
| `javascript:` dans un champ « URL » | **Sans sink** : `SaisieURLPartenaire` envoie une *référence*, le serveur construit l'URL (vérifié 30/10) |
| `prompt(document.cookie)` | **Nuance à écrire dans le rapport** : si le cookie est `HttpOnly`, l'impact n'est pas le vol de cookie mais les actions au nom de la victime. Ne pas promettre le vol de session sans preuve |
| Variantes 39-45 (casse, `scr<script>ipt`, `fromCharCode`, slash) | Sans objet tant qu'aucun sink n'est identifié : ces contournements ne se testent qu'après |

**Reste** : un seul test discriminant — écrire un texte balisé dans un champ, le relire depuis un
second compte. Écriture à autoriser.

## 3. Fichiers et chemins (vecteurs 51-75)

| Famille | Verdict |
|---|---|
| 51-55, 72-73 (`.git`, `.env`, `wp-config.php.bak`, `config.php.old`, `setup.php`, `backup.zip`) | **Inapplicable** : cible Java packagée, pas de PHP/WordPress. Ces chemins n'existent pas dans l'arborescence du produit |
| 56-63 (`/admin/`, `/phpmyadmin/`, `/console/`, `/swagger/`) | **Inapplicable** : pas d'interface d'administration web séparée ; l'administration passe par le client PRONOTE |
| 64-68 (`/actuator/env`, `/debug/`, `/logs/`) | **Inapplicable** : pas de Spring Boot Actuator exposé sur ce chemin ; la 404 de l'hôte est uniforme (`recon/err404.html`) |
| 69-71, 75 (`robots.txt`, `sitemap.xml`, `README.md`, `security.txt`) | **Testables en 4 requêtes**, valeur faible. À faire via le tunnel, sans intérêt avant |

Aucun de ces vecteurs ne peut produire un « critique » : au mieux une fuite de version, déjà couverte
par R3.

## 4. Dépôt de fichiers et traversée (vecteurs 76-95)

| Vecteurs | Verdict |
|---|---|
| 77-81 (`.svg`, `.php5`, `.phtml`, `.jsp`, `.aspx`, `.pdf`) | **Hors sujet ici** : le magasin de fichiers est servi par l'application Java sous `FichiersExternes/`, rien n'indique qu'il exécute du code serveur. Y déposer un webshell serait une écriture lourde, hors du cadre « preuve minimale » |
| 82-87 (double extension, null byte, casse) | **Inapplicable** : le nom servi est porté par la référence signée, pas par le nom déposé |
| 88-90 (traversée dans le nom de fichier) | **Fermé** : la référence `<blob>/<nom>` est validée côté serveur (404 sur signature altérée) |
| 91-95 (`?view=../../etc/passwd`) | **Sans objet** : aucun paramètre de lecture de fichier par chemin |

**Reste un seul test**, déjà identifié : déposer un `.html` comme *ressource pédagogique* et relever
`Content-Type` + `Content-Disposition`. C'est le seul point où la liste recoupe une question ouverte.

---

## Ce qui reste, en dix lignes

| # | Test | Prérequis | Classe visée |
|---|---|---|---|
| 1 | `.html` en ressource pédagogique → en-têtes servis | 1 dépôt (prof) | XSS stockée |
| 2 | Texte balisé dans un message → relecture depuis un 2e compte | 1 message | XSS stockée |
| 3 | `TelechargerCopiesEleves` avec la référence d'un autre élève | 2 comptes, 1 devoir rendu | IDOR |
| 4 | `JetonAppliMobile` puis rejeu de référence entre comptes | 1 émission de jeton | IDOR |
| 5 | `robots.txt`, `sitemap.xml`, `security.txt`, `README.md` | 4 requêtes | Fuite mineure |

Les quatre premiers exigent une écriture ou un état métier ; le cinquième vaut quelques minutes.

## Règle de passage

Tout ce qui précède suppose le **tunnel Yogosha** : c'est la condition écrite du programme, et c'est
aussi ce qui protège le chercheur en cas d'incident (attribution, horodatage, périmètre). Tant que
`tun0` est absent, aucun de ces tests ne devrait être lancé depuis une connexion résidentielle.
