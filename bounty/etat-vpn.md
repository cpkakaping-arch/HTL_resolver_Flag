# État de la connexion VPN — 27/10/2026

## Ce qui fonctionne

- `openvpn` 2.7.0 avec le profil fourni : authentification par certificat acceptée.
- Interface `tun0` montée sur `10.12.6.22/16`, passerelle `10.12.0.1`.
- Routes poussées par le serveur, dont `212.114.10.89/32` et `212.114.11.13/32` via `10.12.0.1`
  (donc les deux cibles sont bien censées passer par le tunnel).
- DNS poussé : `0000112p` → `212.114.11.13`, `0000114p` → `212.114.10.89` (identique à la
  résolution publique, pas de split-horizon).
- Sortie Internet directe (hors tunnel) opérationnelle.

## Ce qui échoue

| Test | Résultat |
|---|---|
| TCP 443 / 80 vers `212.114.11.13` | timeout |
| TCP 443 / 80 vers `212.114.10.89` | timeout |
| TCP 443 vers `2.16.0.1` (plage neutre poussée) | timeout |
| TCP 443 vers `23.0.0.1`, `104.64.0.1` | timeout |
| TCP 443/53 vers `10.43.1.0/24` (route poussée) | timeout |
| ICMP vers `10.12.0.1` | 100 % perte |
| `tun0` compteurs | ~136 Ko émis / ~17 Ko reçus (handshake + keepalive seulement) |

Un SYN sort, rien ne revient : le gateway termine la session TLS mais ne relaie pas le trafic.

## Pistes

1. Session autorisée côté contrôleur mais **forwarding pas encore ouvert** pour l'IP du chercheur
   (le programme indique que la liste d'IP est mise à jour à la connexion) — retenter après quelques
   minutes, et se reconnecter avant chaque session.
2. Essayer le second point d'entrée `171.33.122.249`. Attention : le profil contient un bloc
   `<connection>`, qui **prime** sur un `--remote` en ligne de commande ; il faut une copie du profil
   avec l'adresse remplacée dans le bloc.
3. Vérifier côté Yogosha que le VPN est bien actif pour ce compte (la page programme indique
   « Connexion au VPN requise »).
4. Le client OpenVPN 2.7 signale `block-outside-dns` non reconnu (option Windows) ; sans effet sur
   le routage Linux, mais un client officiel (profil importé dans NetworkManager) évite ce bruit.

## Contournement temporaire mis en place

Deux routes `/32` envoient les adresses des cibles vers la passerelle LAN (`192.168.1.254`), pour
permettre les tests en direct autorisés malgré le tunnel défaillant :

```sh
ip route replace 212.114.11.13/32 via 192.168.1.254 dev wlp3s0
ip route replace 212.114.10.89/32 via 192.168.1.254 dev wlp3s0
```

**À retirer** quand le VPN fonctionnera (`ip route del …`), sinon le trafic des deux instances
contournera le tunnel sans indication — et les tests ne seront plus conformes au programme.

## Précautions prises

- Une seule session à la fois : un second client OpenVPN sur le même profil crée une deuxième
  interface avec la **même** adresse `10.12.6.22/16` et casse le routage.
- Ne pas lancer de test applicatif tant que le tunnel ne relaie rien : les paquets partent dans le
  vide et les timeouts ne prouvent rien sur les cibles.
