# Passe réseau non authentifiée — 30 octobre 2026

Contrôles en lecture seule, sans session et sans écriture, sur les deux instances du périmètre.
Objectif : vérifier la couche transport et l'exposition de fichiers avant de conclure quoi que ce soit
sur les 25 vecteurs « chemins cachés » de la liste générique.

**Réserve de traçabilité** : ces requêtes sont parties de la connexion locale, `tun0` n'étant pas
monté. Les résultats techniques sont valables, mais ils devront être rejoués dans le tunnel si le
programme exige une attribution par son infrastructure.

## Résultats

| Contrôle | `0000112p` | `0000114p` |
|---|---|---|
| `/pronote/` | 200, 2 246 o, `text/html` | 200, idem |
| `/robots.txt` | **404** (315 o) | **404** |
| `/.well-known/security.txt` | **404** | **404** |
| `/sitemap.xml` | **404** | **404** |
| `/.git/HEAD` | **404** | **404** |
| HTTP/1.1 port 80 | connexion refusée | connexion refusée |
| `OPTIONS /pronote/` | 501 | — |

Les 404 sont **uniformes** (même corps de 315 octets) : pas de répertoire Git exposé, pas de fichier
de configuration résiduel, pas de sitemap. Les vecteurs 51-75 de la liste générique sont donc morts,
comme le triage l'annonçait.

## TLS : attention au faux positif

Première mesure, avec `openssl s_client -tls1` : la sortie contenait `Protocol: TLSv1`, ce qui
ressemblait à une acceptation de TLS 1.0 — donc à un constat Moyen. **C'était faux.** Le message
`no protocols available` venait du client, dont la configuration OpenSSL 3 désactive les protocoles
obsolètes ; et le `Protocol: TLSv1` affiché provenait de l'option passée en ligne de commande, pas de
la négociation.

Mesure correcte, avec `-cipher 'DEFAULT@SECLEVEL=0'` pour lever le plancher côté client :

```
TLS 1.0 → New, (NONE), Cipher is (NONE)      refusé par le serveur
TLS 1.1 → New, (NONE), Cipher is (NONE)      refusé par le serveur
TLS 1.2 → New, TLSv1.2, Cipher is ECDHE-RSA-AES256-GCM-SHA384
TLS 1.3 → Protocol: TLSv1.3
```

Donc **TLS 1.2 minimum, 1.3 disponible, suites AEAD modernes** : rien à signaler. C'est un point
solide du service, pas une vulnérabilité.

## En-têtes observés sur la réponse 200

```
cache-control: no-cache
strict-transport-security: max-age=31536000; includeSubDomains
x-content-type-options: nosniff
referrer-policy: strict-origin-when-cross-origin
server: PRONOTE 2026.2.8 Microsoft-HTTPAPI/2.0
```

- **HSTS présent** avec `includeSubDomains` sur un an : correct.
- **Aucun `Set-Cookie`** avant authentification : pas de cookie de session préalable à analyser.
- `server` expose **PRONOTE 2026.2.8 / Microsoft-HTTPAPI** : c'est la fuite de version déjà couverte
  par R3, et la confirmation que l'espace élève tourne en **2026.2.8** (et non 2026.2.7).
- Toujours **ni CSP ni `X-Frame-Options`** : constats R1 (clickjacking) et R5 (CSP) déjà rédigés,
  non modifiés par cette passe.

## Conclusion

Aucun nouveau constat. Cette passe **ferme** la section « chemins critiques » de la liste générique et
confirme que la surface restante est applicative et authentifiée. Les prochains tests utiles sont
ceux du [triage](../triage-100-vecteurs.md#ce-qui-reste-en-dix-lignes), et ils exigent une écriture
ou un état métier — pas 250 payloads supplémentaires.
