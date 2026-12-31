#!/bin/sh
set -eu
cd "$(dirname "$0")"

case "${1:-}" in
  --image) compose_file=compose.image.yaml ;;
  --source) compose_file=compose.yaml ;;
  '') if [ -f compose.yaml ]; then compose_file=compose.yaml; else compose_file=compose.image.yaml; fi ;;
  *) printf 'Aufruf: sh uninstall.sh [--source|--image]\n' >&2; exit 1 ;;
esac
if [ ! -f "$compose_file" ]; then
  printf 'Compose-Datei %s fehlt. Bitte den ursprünglichen Projektordner verwenden.\n' "$compose_file" >&2
  exit 1
fi
if ! command -v docker >/dev/null 2>&1 || ! docker compose version >/dev/null 2>&1 || ! docker info >/dev/null 2>&1; then
  printf 'Docker mit Compose muss verfügbar sein. Es wurde nichts entfernt.\n' >&2
  exit 1
fi

printf 'FamilyPrintHub aus %s entfernen? [j/N]: ' "$compose_file"
IFS= read -r answer || answer=n
case "$answer" in j|J|ja|Ja|JA) ;; *) printf 'Abgebrochen.\n'; exit 0 ;; esac

delete_data=no
printf 'Auch Datenbank und .env unwiderruflich löschen? [j/N]: '
IFS= read -r answer || answer=n
case "$answer" in
  j|J|ja|Ja|JA)
    printf 'Zum endgültigen Löschen LOESCHEN eingeben: '
    IFS= read -r confirmation || confirmation=''
    if [ "$confirmation" = LOESCHEN ]; then delete_data=yes; fi ;;
esac
if [ "$delete_data" = yes ]; then
  docker compose -f "$compose_file" down --volumes
  rm -f -- .env
  printf 'Container, Datenbank-Volume und .env wurden entfernt.\n'
else
  docker compose -f "$compose_file" down
  printf 'Container wurden entfernt. Datenbank und .env bleiben erhalten.\n'
fi
printf 'Docker-Images und Projektdateien bleiben erhalten.\n'
