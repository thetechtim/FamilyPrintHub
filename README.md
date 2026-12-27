# FamilyPrintHub

Eine lokale, deutschsprachige Wunschliste für 3D-Drucke. Familienmitglieder können Wünsche eintragen und die gemeinsame Liste ansehen. Druckverantwortliche pflegen den Status. MakerWorld-Links öffnen die Modellseite in einem neuen Tab.

## Start mit Docker Compose

Voraussetzungen sind Docker mit Docker Compose und ein laufender Docker-Dienst.

1. Die Beispieldatei als `.env` kopieren und die beiden Beispielwerte durch eigene Werte ersetzen.

   ```powershell
   Copy-Item .env.example .env
   ```

2. Die Anwendung bauen und starten.

   ```powershell
   docker compose up --build -d
   ```

3. Ein Administratorkonto anlegen. Die Datenbankmigrationen laufen beim Start automatisch.

   ```powershell
   docker compose exec web python manage.py createsuperuser
   ```

4. [http://localhost:8000](http://localhost:8000) öffnen. Familienmitglieder registrieren sich mit dem Familiencode aus `.env`.

Die Compose-Konfiguration veröffentlicht die Anwendung nur auf dem lokalen Rechner. Änderungen an `.env` werden beim Neuerstellen des Containers übernommen.

## Rollen und Bedienung

- Alle angemeldeten Mitglieder sehen die Wunschliste und können neue Wünsche anlegen.
- Eigene Wünsche lassen sich bearbeiten und löschen, solange sie den Status „Neu“ haben.
- Die Verwaltung unter [http://localhost:8000/admin/](http://localhost:8000/admin/) dient zur Kontoverwaltung. Ein Administrator kann Benutzer in die bei der Migration angelegte Gruppe **Druckverantwortliche** aufnehmen.
- Mitglieder dieser Gruppe und Superuser können den Druckstatus ändern. Die übliche Folge lautet Neu → Geplant → Im Druck → Fertig. Ablehnen und Zurücksetzen auf Neu sind ebenfalls möglich.
- Konten mit vorhandenen Wünschen sollten deaktiviert werden, wenn sie nicht mehr benötigt werden. Die zugehörigen Wünsche bleiben erhalten.

## Druckablauf

Ein Wunsch benötigt einen Titel und eine positive Stückzahl. Modelllink, Farbe und Notiz sind optional. Über einen MakerWorld-Link gelangt ihr zur Modellseite und könnt dort den üblichen Bambu-Studio-Ablauf verwenden. Die App lädt keine Modelle herunter und startet keine Druckaufträge.

## Daten und Sicherung

Die SQLite-Datenbank liegt im Compose-Volume `family_data` unter `/data/db.sqlite3`. Ein normaler Neustart erhält die Daten.

Für eine konsistente Sicherung erstellt SQLite eine Kopie der laufenden Datenbank. Die folgenden Befehle kopieren sie anschließend auf den Rechner.

```powershell
docker compose exec -T web python -c "import sqlite3; source=sqlite3.connect('/data/db.sqlite3'); target=sqlite3.connect('/data/backup.sqlite3'); source.backup(target); target.close(); source.close()"
docker compose cp web:/data/backup.sqlite3 .\backup.sqlite3
```

Die Sicherung enthält Konten und Wünsche. Bewahrt sie entsprechend geschützt auf. Zur Wiederherstellung wird die vorhandene Datenbank ersetzt. Vorher bei Bedarf eine aktuelle Sicherung erstellen.

```powershell
docker compose stop web
docker compose cp .\backup.sqlite3 web:/data/db.sqlite3
docker compose start web
```

`docker compose down` erhält das Volume. `docker compose down -v` löscht es samt Daten und sollte nur bei bewusstem Zurücksetzen verwendet werden.

## Entwicklung und Tests ohne Docker

Python 3.13 und eine virtuelle Umgebung werden empfohlen.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
.\.venv\Scripts\python.exe manage.py test
```

Für die lokale Registrierung muss `FAMILY_CODE` in der Umgebung gesetzt sein. Django liest `.env` beim direkten Python-Start nicht automatisch ein. Die lokale Datenbank heißt `db.sqlite3` und wird von Git ignoriert.
