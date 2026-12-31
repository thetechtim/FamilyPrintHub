# FamilyPrintHub 1.0.0 – Docker

Voraussetzung ist Docker mit Docker Compose (Linux-Container). Dieses Paket wurde für x86-64/amd64 erstellt.

## Einrichten

1. Das Paket in einen eigenen Ordner entpacken und ein Terminal in diesem Ordner öffnen.
2. Das Image laden.

   ```sh
   docker load -i familyprinthub-1.0.0.tar
   ```

3. `.env.example` nach `.env` kopieren. In `.env` den Familiencode und den Anwendungsschlüssel durch eigene zufällige Werte ersetzen. Für andere Geräte im Heimnetz `WEB_HOST` auf die IP oder den Namen des Hosts setzen.
4. Die Anwendung starten.

   ```sh
   docker compose -f compose.image.yaml up -d --wait
   ```

5. Das Admin-Konto anlegen und den Anweisungen folgen.

   ```sh
   docker compose -f compose.image.yaml exec familyprinthub python manage.py setup_admin
   ```

6. Im Browser `http://localhost:18473/anmelden/` öffnen. Die Admin-Anmeldung liegt unter `/admin-anmelden/`. Bei Zugriff aus dem Heimnetz `localhost` durch den Hostnamen oder die IP ersetzen. Ein anderer Port kann über `WEB_PORT` in `.env` eingestellt werden.

## Betrieb

Die Datenbank wird beim Start eingerichtet und im Docker-Volume `family_data` gespeichert. Mit `docker compose -f compose.image.yaml stop` lässt sich die Anwendung anhalten. Zum erneuten Starten denselben `up`-Befehl verwenden.

Den Familiencode kann man in `.env` ändern. Danach `docker compose -f compose.image.yaml up -d --force-recreate` ausführen. Konten und Wünsche bleiben erhalten.

**Wichtig** `down -v` löscht auch das Datenbank-Volume. Vor dem Umzug oder Löschen eine Datenbanksicherung erstellen. Die Anleitung zur Sicherung in der Projekt-README verwendet den Dienstnamen `web`. In diesem Paket heißt er `familyprinthub`.

## Deinstallation

Im selben Ordner unter Windows `uninstall.cmd --image` oder unter Linux `sh uninstall.sh --image` ausführen. Die Container werden entfernt. Datenbank und `.env` bleiben standardmäßig erhalten und können auf ausdrückliche Bestätigung ebenfalls gelöscht werden. Images und Projektdateien bleiben erhalten.
