# Vitrine — writeup

**Flag :** `HTL{r3s0lv3d_tw1c3_but_v4l1d4t3d_0nc3}`
**Catégorie :** web / SSRF / DNS rebinding
**Source :** challenge distant, pas de copie locale dans ce dépôt

## Contexte

Une application « vitrine » expose une route interne `127.0.0.1:8081/flag` qui
n'est pas censée être joignable depuis l'extérieur. L'application accepte une
URL fournie par l'utilisateur, la valide (schéma, hôte), puis la récupère.

## Vulnérabilité

Le flag le dit : **résolu deux fois, validé une seule**. L'application résout le
nom une première fois pour appliquer sa politique (par exemple « pas d'adresse
privée / pas de loopback »), puis le client HTTP résout à nouveau le nom au
moment de la requête. Entre les deux résolutions, la réponse DNS change.

C'est un TOCTOU DNS : la validation porte sur la première réponse, l'usage sur
la seconde. Un domaine attaquant avec un TTL très bas répond :

1. première requête : une IP publique quelconque → la validation passe ;
2. seconde requête : `127.0.0.1` → le client va chercher la route interne.

## Exploitation

1. Héberger un DNS autoritaire pour `rebind.attaquant.tld` avec un TTL de 0 s.
2. Soumettre `http://rebind.attaquant.tld:8081/flag` à la fonction de fetch.
3. Le serveur valide l'URL sur la première résolution (IP publique), puis le
   client résout à nouveau et obtient `127.0.0.1` ; la requête part vers la
   boucle locale.
4. La réponse contient le flag.

## Pourquoi ça marche

La politique de sécurité est appliquée à une **résolution** tandis que la
connexion utilise une **autre résolution**. Ce n'est pas un bug de parsing mais
un décalage temporel : rien ne garantit que l'adresse validée est celle qui sera
contactée.

## Correction

- Résoudre **une seule fois**, valider l'adresse IP obtenue, puis se connecter à
  cette IP en fixant l'en-tête `Host` (et non re-résoudre).
- Refuser les redirections vers des adresses internes, et revalider à chaque
  saut.
- Épingler la résolution (cache verrouillé, `curl --resolve`, `httpx`
  transport avec IP fixe) pour toute la durée de la requête.

## Vérification

Le rebinding vers `127.0.0.1:8081/flag` renvoie
`HTL{r3s0lv3d_tw1c3_but_v4l1d4t3d_0nc3}` (vérifié sur l'instance réelle, cf.
journal du 19/10).
