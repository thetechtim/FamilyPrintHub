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
  family_code=$(od -An -N6 -tx1 /dev/urandom | tr -d ' \n' | tr '[:lower:]' '[:upper:]')
  secret=$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')
  printf 'FAMILY_CODE=%s\nDJANGO_SECRET_KEY=%s\n' "$family_code" "$secret" > .env
  printf 'Lokale Einstellungen wurden erstellt.\n'
else
  printf 'Vorhandene Einstellungen werden beibehalten.\n'
fi
family_code=''
while IFS= read -r line || [[ -n "$line" ]]; do
  line=${line%$'\r'}
  if [[ "$line" == FAMILY_CODE=* ]]; then
    family_code=${line#FAMILY_CODE=}
    break
  fi
done < .env
if [[ -z "$family_code" ]]; then
  printf 'In der vorhandenen .env fehlt FAMILY_CODE. Bitte dort einen Familiencode eintragen und erneut starten.\n' >&2
  exit 1
fi

printf 'Container wird gebaut und die Datenbank eingerichtet. Der erste Start kann dauern.\n'
docker compose up --build -d --wait --wait-timeout 180
printf 'Administratorkonto einrichten oder vorhandenes Konto übernehmen.\n'
docker compose exec web python manage.py setup_admin
printf '\nFamilyPrintHub ist bereit: http://localhost:8000\n'
printf 'Familiencode für die Registrierung: %s\n' "$family_code"
printf 'Die Einstellungen bleiben in der Datei .env gespeichert.\n'
if [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]] && command -v xdg-open >/dev/null 2>&1; then
  xdg-open 'http://localhost:8000' >/dev/null 2>&1 || true
fi
