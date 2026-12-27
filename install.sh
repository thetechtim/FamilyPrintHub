#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
trap 'printf "\nEinrichtung fehlgeschlagen. Bitte die Ausgabe oben prüfen und den Installer erneut starten.\n" >&2' ERR

printf 'FamilyPrintHub wird eingerichtet.\n'
if ! command -v docker >/dev/null 2>&1; then
  printf 'Docker wurde nicht gefunden. Bitte Docker mit Compose installieren und erneut starten.\n' >&2
  exit 1
fi
if ! docker compose version >/dev/null 2>&1; then
  printf 'Docker Compose ist nicht verfügbar.\n' >&2
  exit 1
fi
if ! docker info >/dev/null 2>&1; then
  printf 'Docker läuft nicht oder ist für dieses Konto nicht verfügbar. Bitte Docker starten und erneut versuchen.\n' >&2
  exit 1
fi

if [[ ! -e .env ]]; then
  umask 077
  read -r -p 'Servername oder IP für die Webadresse [localhost]: ' web_host || web_host=localhost
  web_host=${web_host:-localhost}
  if [[ ! "$web_host" =~ ^[a-zA-Z0-9.-]+$ ]]; then
    printf 'Bitte nur Servername oder IP ohne Port eingeben.\n' >&2
    exit 1
  fi
  family_code=$(od -An -N6 -tx1 /dev/urandom | tr -d ' \n' | tr '[:lower:]' '[:upper:]')
  secret=$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')
  printf 'FAMILY_CODE=%s\nDJANGO_SECRET_KEY=%s\nWEB_HOST=%s\n' "$family_code" "$secret" "$web_host" > .env
  printf 'Lokale Einstellungen wurden erstellt.\n'
else
  printf 'Vorhandene Einstellungen werden beibehalten.\n'
fi
family_code=''
web_host=localhost
web_port=8000
web_origin=''
while IFS= read -r line || [[ -n "$line" ]]; do
  line=${line%$'\r'}
  case "$line" in
    FAMILY_CODE=*) family_code=${line#FAMILY_CODE=} ;;
    WEB_HOST=*) web_host=${line#WEB_HOST=} ;;
    WEB_PORT=*) web_port=${line#WEB_PORT=} ;;
    WEB_ORIGIN=*) web_origin=${line#WEB_ORIGIN=} ;;
  esac
done < .env
if [[ -z "$family_code" ]]; then
  printf 'In der vorhandenen .env fehlt FAMILY_CODE. Bitte dort einen Familiencode eintragen und erneut starten.\n' >&2
  exit 1
fi

printf 'Container wird gebaut und die Datenbank eingerichtet. Der erste Start kann dauern.\n'
docker compose up --build -d --wait --wait-timeout 180
printf 'Administratorkonto einrichten oder vorhandenes Konto übernehmen.\n'
docker compose exec web python manage.py setup_admin
url=${web_origin:-http://${web_host:-localhost}:${web_port:-8000}}
printf '\nFamilyPrintHub ist bereit: %s\n' "$url"
printf 'Familiencode für die Registrierung: %s\n' "$family_code"
printf 'Die Einstellungen bleiben in der Datei .env gespeichert.\n'
if [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]] && command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$url" >/dev/null 2>&1 || true
fi
