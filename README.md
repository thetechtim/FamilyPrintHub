# FamilyPrintHub

Eine deutschsprachige Web-App für gemeinsame 3D-Druckwünsche. Alle Mitglieder nutzen die Oberfläche im Browser. MakerWorld-Links führen zur jeweiligen Modellseite.

## Einfach mit Docker hosten

Voraussetzung ist Docker mit Compose auf dem Host. Falls Docker fehlt, hilft die [Docker-Anleitung](https://docs.docker.com/get-docker/). Auf den Geräten der Familienmitglieder genügt ein Browser.

1. Den gesamten Projektordner auf den Host kopieren.
2. Unter Windows `install.cmd` doppelt anklicken. Unter Linux im Projektordner `bash install.sh` ausführen.
3. Den Namen oder die IP des Hosts eingeben, unter der die App erreichbar sein soll. Für einen Test nur auf diesem Rechner genügt die Eingabetaste.
4. Das Administratorkonto nach den Anweisungen anlegen.
5. Die angezeigte Webadresse und den Familiencode an die Mitglieder weitergeben.

Der Installer erstellt die lokale Konfiguration, startet den Container und wartet auf die Datenbankmigration. Bei erneutem Start bleiben vorhandene Einstellungen und Daten erhalten.

## Adresse und Betrieb

Die Datei `.env` enthält die Einstellungen. Nach Änderungen den Installer erneut starten oder `docker compose up --build -d` ausführen.

| Einstellung | Bedeutung |
|---|---|
| `WEB_HOST` | Name oder IP des Hosts, zum Beispiel `192.168.1.20` |
| `WEB_PORT` | Port auf dem Host, standardmäßig `8000` |
| `WEB_BIND_ADDRESS` | Host-Adresse für die Portfreigabe, standardmäßig `0.0.0.0` |
| `WEB_ORIGIN` | Optional die vollständige externe Webadresse, zum Beispiel `https://druck.example.org` |
| `FAMILY_CODE` | Code für die Registrierung |
| `DJANGO_SECRET_KEY` | Vom Installer erzeugter Anwendungsschlüssel |

Im Heimnetz lautet die Adresse beispielsweise `http://192.168.1.20:8000`. Bei Hosting mit eigener Domain `WEB_HOST` auf die Domain und `WEB_ORIGIN` auf die vollständige HTTPS-Adresse setzen. Die Einrichtung der Domain und der HTTPS-Bereitstellung erfolgt beim Hosting-Anbieter.

Den Dienst mit `docker compose ps` ansehen, mit `docker compose logs -f web` die Ausgabe verfolgen und mit `docker compose stop` anhalten. `docker compose up -d` startet ihn erneut.

## Manuell starten

Wer die Konfiguration selbst erstellen möchte, kopiert `.env.example` nach `.env` und ersetzt die Beispielwerte. Danach:

```sh
docker compose up --build -d --wait
docker compose exec web python manage.py setup_admin
```

## Bedienung

- Angemeldete Mitglieder sehen die Wunschliste und können Wünsche mit Titel, Stückzahl, Farbe, Notiz und optionalem Modelllink anlegen.
- Eigene Wünsche können im Status „Neu“ bearbeitet und gelöscht werden.
- Druckverantwortliche ändern den Status. Die Gruppe **Druckverantwortliche** wird beim Start angelegt und kann unter `/admin/` den Benutzerkonten zugewiesen werden. Superuser können ebenfalls den Status ändern.
- Die übliche Folge lautet Neu → Geplant → Im Druck → Fertig. Ablehnen und Zurücksetzen auf Neu sind ebenfalls möglich.
- Drucke werden in Bambu Studio oder Bambu Handy gestartet. Die App steuert keinen Drucker.

## Daten sichern

Die SQLite-Datenbank liegt im Compose-Volume `family_data`. Für eine konsistente Sicherung:

```sh
docker compose exec -T web python -c "import sqlite3; source=sqlite3.connect('/data/db.sqlite3'); target=sqlite3.connect('/data/backup.sqlite3'); source.backup(target); target.close(); source.close()"
docker compose cp web:/data/backup.sqlite3 ./backup.sqlite3
```

Zur Wiederherstellung wird die vorhandene Datenbank ersetzt. Vorher bei Bedarf eine aktuelle Sicherung erstellen.

```sh
docker compose stop web
docker compose cp ./backup.sqlite3 web:/data/db.sqlite3
docker compose start web
```

`docker compose down` erhält das Volume. `docker compose down -v` löscht es samt Daten.

## Entwicklung

Für lokale Tests ohne Docker eine Python-Umgebung erstellen, `requirements.txt` installieren und `python manage.py test` ausführen. Für die Registrierung beim direkten Start muss `FAMILY_CODE` in der Umgebung gesetzt sein.
