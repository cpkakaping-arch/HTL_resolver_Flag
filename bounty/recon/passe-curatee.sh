#!/usr/bin/env bash
# Passe curatée « test par test » — Hack Ton Lycée 2026 (périmètre : 0000112p, 0000114p).
#
# Ce n'est PAS un scanner : la liste ci-dessous est écrite à la main, chaque entrée correspond à un
# test identifié, et les réponses sont lues et interprétées à la main. Aucun mot de liste externe,
# aucune mutation automatique, aucun POST d'écriture, aucune recherche de force brute.
#
# Usage : ./passe-curatee.sh 0000112p.index-education.net | tee checklist-112p.txt
set -u
H="${1:?usage: $0 <hote>}"
B="https://$H"
UA='Mozilla/5.0 (X11; Linux x86_64) PasseCuratee/1.0'

req() { # $1 = libellé test, $2 = chemin
  local out hdrs code size flags
  out=$(curl -s -m 15 -A "$UA" -D - -o /dev/null "$B$2" 2>/dev/null)
  code=$(printf '%s' "$out" | grep -m1 -oE '^HTTP/[0-9.]+ [0-9]{3}' | grep -oE '[0-9]{3}$')
  size=$(curl -s -m 15 -A "$UA" "$B$2" 2>/dev/null | wc -c)
  flags=""
  printf '%s' "$out" | grep -qi '^x-frame-options'      || flags="$flags XFO:absent"
  printf '%s' "$out" | grep -qi '^content-security'     || flags="$flags CSP:absent"
  printf '%s' "$out" | grep -qi '^set-cookie'           && flags="$flags COOKIE"
  printf '%s' "$out" | grep -qi '^location'             && flags="$flags REDIRECT"
  printf '%s' "$out" | grep -qi '^cache-control'        && flags="$flags CACHE"
  printf '%-6s %-46s %-4s %-7s%s\n' "$1" "$2" "${code:-???}" "${size}o" "$flags"
}

echo "== Passe curatée sur $H =="
echo "Horodatage : $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo
echo "-- 1. Pages d'espaces et coquilles --"
req T01 "/pronote/"
req T02 "/pronote/eleve.html?fd=0"
req T03 "/pronote/eleve.html?fd=1"
req T04 "/pronote/eleve.html?fd=2"
req T05 "/pronote/parent.html"
req T06 "/pronote/professeur.html"
req T07 "/pronote/mobile.eleve.html"
req T08 "/pronote/mobile.parent.html"
req T09 "/pronote/mobile.professeur.html"
req T10 "/pronote/index.html"
req T11 "/pronote/login.html"
req T12 "/pronote/default.html"
echo
echo "-- 2. Fichiers de configuration et de métadonnées --"
req T13 "/pronote/robots.txt"
req T14 "/pronote/sitemap.xml"
req T15 "/pronote/crossdomain.xml"
req T16 "/pronote/clientaccesspolicy.xml"
req T17 "/pronote/web.config"
req T18 "/pronote/appsettings.json"
req T19 "/pronote/.git/config"
req T20 "/pronote/images/manifest.json"
req T21 "/pronote/manifest.json"
req T22 "/pronote/.well-known/security.txt"
req T23 "/pronote/Thumbs.db"
req T24 "/pronote/.DS_Store"
echo
echo "-- 3. Répertoires sensibles (listing ou contenu) --"
req T25 "/pronote/images/"
req T26 "/pronote/js/"
req T27 "/pronote/css/"
req T28 "/pronote/templates/"
req T29 "/pronote/api/"
req T30 "/pronote/ws/"
req T31 "/pronote/appelfonction/"
req T32 "/pronote/logs/"
req T33 "/pronote/backup/"
req T34 "/pronote/tmp/"
req T35 "/pronote/test/"
req T36 "/pronote/old/"
echo
echo "-- 4. Pages métier hors connexion (contrôle d'accès) --"
req T37 "/pronote/GEST.html"
req T38 "/pronote/administration.html"
req T39 "/pronote/vie_scolaire.html"
req T40 "/pronote/notes.html"
req T41 "/pronote/messagerie.html"
req T42 "/pronote/sav.html"
echo
echo "-- 5. Redirections ouvertes (paramètres courants) --"
for p in URL url redirect next ReturnUrl goto retour; do
  req T43-$p "/pronote/?$p=https://exemple.invalid/htl"
done
echo
echo "-- 6. Comportement HTTP et cache --"
printf '%-6s %-46s ' T50 "HEAD /pronote/ (HTTP/2)"
curl -s -m 15 -A "$UA" -I "$B/pronote/" | grep -m1 -oE '^HTTP/[0-9.]+ [0-9]{3}'
printf '%-6s %-46s ' T51 "GET /pronote/ (force HTTP/1.1)"
curl -s -m 15 -A "$UA" --http1.1 -o /dev/null -w 'HTTP %{http_code}\n' "$B/pronote/"
printf '%-6s %-46s ' T52 "Cache-Control de la page de connexion"
curl -s -m 15 -A "$UA" -D - -o /dev/null "$B/pronote/eleve.html?fd=1" | grep -i '^cache-control' || echo 'aucun en-tête de cache'
printf '%-6s %-46s ' T53 "Set-Cookie sur la page de connexion"
curl -s -m 15 -A "$UA" -D - -o /dev/null "$B/pronote/eleve.html?fd=1" | grep -i '^set-cookie' || echo 'aucun cookie'
printf '%-6s %-46s ' T54 "En-tête Server (fuite de version)"
curl -s -m 15 -A "$UA" -I "$B/pronote/" | grep -i '^server'
echo
echo "-- 7. Méthodes HTTP --"
for m in GET HEAD OPTIONS TRACE PUT DELETE PATCH PROPFIND; do
  printf '%-6s %-46s ' "T6${m:0:1}" "$m /pronote/"
  curl -s -o /dev/null -w '%{http_code}\n' -m 12 -X "$m" -H 'Content-Length: 0' "$B/pronote/"
done
