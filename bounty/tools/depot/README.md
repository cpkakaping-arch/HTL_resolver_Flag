# Harnais de dépôt de ressource pédagogique

But : déposer un fichier dans **Outils pédagogiques → Ressources pédagogiques → Ressources des
enseignants**, puis relever `Content-Type`, `Content-Disposition` et `X-Content-Type-Options` du
fichier servi. C'est le seul test du dossier capable de produire un constat Moyen à Élevé.

## Ce que le harnais fait déjà

Vérifié le 30/10 sur `0000112p` (PRONOTE 2026.2.8, compte `ALVAREZ`) :

1. connexion complète — mot de passe, PIN de profil, enregistrement d'appareil `Freebuff-depot` ;
2. fermeture du bandeau cookies et des fenêtres d'alerte qui posent un voile bloquant ;
3. navigation jusqu'à **Ressources des enseignants** ;
4. sélection de la matière (ESPAGNOL LV2) ;
5. ouverture du menu du bouton « Ajouter une ressource partagée ».

## Où ça bloque

Le menu propose **« Depuis mon poste »** et « Nouveau lien ». Le premier n'ouvre pas un sélecteur
natif : le bundle (`createInput`) fabrique un `<input type="file" style="display:none">`, lie un
handler `change`, le clique **par script**, puis le supprime par un timer. C'est pour cela que :

- aucun événement `filechooser` n'est émis (Playwright ne le voit que pour un clic natif) ;
- aucun `input[type=file]` n'est trouvé dans le DOM après coup (il a déjà été retiré).

**Contournement retenu** : on remplace `HTMLInputElement.prototype.click`. Quand l'application
clique son input caché, on construit un `File`, on le place dans `input.files` via `DataTransfer`,
puis on laisse l'application émettre son propre `change`. Le flux applicatif est intact — aucune
requête n'est forgée.

État au 30/10 : cette interception **fonctionne** (fichier accepté, dialogue « Destinataires »
suivant ouvert), mais ce dialogue arrive **vide** — sa liste de destinataires ne se charge pas, et la
validation sans destinataire annule la création. Le dépôt reste donc à refaire quand la liste
répondra (ou à la main).

## Usage

```bash
cd bounty/tools
cd depot
# identifiants par variables d'environnement : jamais dans un fichier versionné
HTL_USER=ALVAREZ HTL_PASS='...' HTL_PIN=9999 node depot.mjs --dry
```

Options : `--dry` (s'arrête avant envoi), `--live` (remplit, valide, relève les en-têtes),
`--headed` (fenêtre réelle).

Le profil navigateur persiste dans `.profile/` (ignoré par git) : l'appareil de confiance n'est
enregistré qu'au premier lancement.

## Dépendances

`playwright-core` uniquement, avec le Chrome du système (`channel: 'chrome'`) — aucun navigateur
téléchargé.
