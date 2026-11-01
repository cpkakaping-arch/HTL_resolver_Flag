# Régie — writeup

**Flag :** `HTL{th3_w1nd0w_1s_4s_w1d3_4s_y0u_m4k3_1t}`
**Catégorie :** web / TOCTOU / course
**Source :** challenge distant, pas de copie locale dans ce dépôt

## Contexte

Une application de « régie » diffuse des bulletins. Le bulletin scellé
`/bulletin/sealed` est protégé par un contrôle d'accès : il n'est lisible
qu'une fois le bulletin publié — ou, du point de vue de l'attaquant, il ne l'est
pas pendant l'import.

L'application possède un endpoint d'import qui traite un fichier de 8000 lignes
(validation, insertion, recalcul des statuts) avant de basculer le bulletin dans
l'état « scellé/publié ».

## Vulnérabilité

Le contrôle d'accès lit l'état du bulletin (`sealed` ou non) **avant** que
l'import n'ait fini de le mettre à jour, et la lecture du contenu se fait
**après**. C'est un TOCTOU : la vérification et l'usage sont séparés par toute la
durée de l'import.

Le flag est explicite : *the window is as wide as you make it*. L'import de
8000 lignes est une opération longue ; plus on la fait durer (gros fichier,
lignes lentes à valider), plus la fenêtre entre le contrôle et la lecture est
large. Pendant cette fenêtre, l'état transitoire est celui d'avant le scellement
(ou l'inverse), et `/bulletin/sealed` est servi.

## Exploitation

1. Démarrer un import volumineux (8000 lignes) pour ouvrir la fenêtre.
2. Pendant l'import, marteler `GET /bulletin/sealed` en parallèle.
3. Une des requêtes tombe entre la vérification d'état et la transition finale :
   elle lit le bulletin scellé et renvoie son contenu (le flag).
4. Réessayer avec un import plus gros / plus lent si la fenêtre est trop courte.

## Pourquoi ça marche

L'état du bulletin est un champ modifié en plusieurs étapes non atomiques. Le
contrôle lit une version, la réponse lit une autre. Un import long rend
l'interleaving déterministe en pratique : la fenêtre n'est plus de quelques
microsecondes mais de plusieurs secondes.

## Correction

- Rendre la transition d'état atomique (transaction, verrou, `UPDATE ...
  WHERE state = 'draft'`), et faire le contrôle et la lecture dans la même
  transaction/verrou.
- Ne pas exposer un état intermédiaire : construire le nouveau bulletin dans un
  espace isolé et publier par un basculement atomique.
- Limiter/annoncer les imports longs, et refuser la lecture pendant l'import.

## Vérification

La lecture de `/bulletin/sealed` pendant l'import de 8000 lignes renvoie
`HTL{th3_w1nd0w_1s_4s_w1d3_4s_y0u_m4k3_1t}` (vérifié sur l'instance réelle,
cf. journal du 19/10).
