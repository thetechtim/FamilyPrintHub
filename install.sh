#!/bin/sh
set -eu
cd "$(dirname "$0")"

trap 'status=$?; if [ "$status" -ne 0 ]; then printf "\nEinrichtung fehlgeschlagen. Bitte die Ausgabe oben prüfen und erneut starten.\n" >&2; fi' 0

printf 'FamilyPrintHub wird eingerichtet.\n'
if ! command -v docker >/dev/null 2>&1; then
  printf 'Docker wurde nicht gefunden. Bitte Docker mit Compose installieren.\n' >&2
  exit 1
fi
if ! docker compose version >/dev/null 2>&1; then
  printf 'Docker Compose ist nicht verfügbar.\n' >&2
  exit 1
fi
if ! docker info >/dev/null 2>&1; then
  printf 'Docker läuft nicht oder ist für dieses Konto nicht verfügbar.\n' >&2
  exit 1
fi

if [ ! -e .env ]; then
  umask 077
  printf 'Servername oder IP für die Webadresse [localhost]: '
  IFS= read -r web_host || web_host=localhost
  web_host=${web_host:-localhost}
  case "$web_host" in
    *[!a-zA-Z0-9.-]*)
      printf 'Bitte nur Servername oder IP ohne Port eingeben.\n' >&2
      exit 1 ;;
  esac
  family_code=$(od -An -N6 -tx1 /dev/urandom | tr -d ' \n' | tr '[:lower:]' '[:upper:]')
  secret=$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')
  printf 'FAMILY_CODE=%s\nDJANGO_SECRET_KEY=%s\nWEB_HOST=%s\nWEB_PORT=18473\n' "$family_code" "$secret" "$web_host" > .env
  printf 'Lokale Einstellungen wurden erstellt.\n'
else
  printf 'Vorhandene Einstellungen werden beibehalten.\n'
fi

family_code=''
web_host=localhost
web_port=18473
port_configured=no
web_origin=''
cr=$(printf '\r')
while IFS= read -r line || [ -n "$line" ]; do
  line=${line%"$cr"}
  case "$line" in
    FAMILY_CODE=*) family_code=${line#FAMILY_CODE=} ;;
    WEB_HOST=*) web_host=${line#WEB_HOST=} ;;
    WEB_PORT=*) web_port=${line#WEB_PORT=}; port_configured=yes ;;
    WEB_ORIGIN=*) web_origin=${line#WEB_ORIGIN=} ;;
  esac
done < .env
if [ -z "$family_code" ]; then
  printf 'In .env fehlt FAMILY_CODE. Bitte einen Familiencode eintragen und erneut starten.\n' >&2
  exit 1
fi

web_port=${web_port:-18473}
printf 'Aktueller Web-Port: %s. Möchten Sie ihn ändern? [j/N]: ' "$web_port"
IFS= read -r answer || answer=n
case "$answer" in
  j|J|ja|Ja|JA)
    printf 'Neuer Web-Port: '
    IFS= read -r web_port || web_port=''
    case "$web_port" in
      *[!0-9]*|'') printf 'Bitte einen gültigen Port eingeben.\n' >&2; exit 1 ;;
    esac
    if [ "${#web_port}" -gt 5 ] || [ "$web_port" -lt 1 ] || [ "$web_port" -gt 65535 ]; then
      printf 'Bitte einen Port zwischen 1 und 65535 eingeben.\n' >&2
      exit 1
    fi
    port_configured=no ;;
esac
if [ "$port_configured" = no ]; then
  umask 077
  tmp=$(mktemp .env.XXXXXX)
  awk '!/^WEB_PORT=/ { print }' .env > "$tmp"
  printf 'WEB_PORT=%s\n' "$web_port" >> "$tmp"
  mv "$tmp" .env
fi

printf 'Container wird gebaut und die Datenbank eingerichtet. Der erste Start kann dauern.\n'
if ! docker compose up --build -d --wait --wait-timeout 180; then
  printf 'Falls der Web-Port belegt ist, in .env WEB_PORT auf einen freien Port (z. B. 18474) ändern und erneut starten.\n' >&2
  exit 1
fi
printf 'Administratorkonto einrichten oder vorhandenes Konto übernehmen.\n'
docker compose exec web python manage.py setup_admin
url=${web_origin:-http://${web_host:-localhost}:${web_port:-18473}}
printf '\nFamilyPrintHub ist bereit: %s\n' "$url"
printf 'Familiencode: %s\n' "$family_code"
printf 'Die Einstellungen bleiben in der Datei .env gespeichert.\n'
if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$url" >/dev/null 2>&1 || true
fi
