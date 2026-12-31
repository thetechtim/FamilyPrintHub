# FamilyPrintHub

Eine deutschsprachige Web-App für gemeinsame 3D-Druckwünsche. Alle Mitglieder nutzen die Oberfläche im Browser. MakerWorld-Links führen zur jeweiligen Modellseite.

Docker Compose startet Nginx als öffentlichen Web-Einstieg und Django als internen Anwendungsdienst. Admin-Konten, Sitzungen und Druckwünsche bleiben in der SQLite-Datenbank im Volume erhalten. Nginx leitet auch Formulare und statische Dateien an die Anwendung weiter.

## Fertiges Docker-Image

Für den Betrieb mit einem einzigen Container gibt es das Image `familyprinthub:1.0.0` mit Django und Nginx. Das Exportpaket enthält die TAR-Datei, `compose.image.yaml`, eine Beispielkonfiguration und eine eigene Anleitung. Die Datenbank liegt weiterhin in einem Docker-Volume.

Das Paket lässt sich unter Windows aus dem Projektordner mit `powershell -File scripts/export-image.ps1` erstellen. Es liegt anschließend unter `dist/familyprinthub-1.0.0`. Dort beschreibt `README.md` das Laden und Starten ohne erneuten Image-Build.

## Einfach mit Docker hosten

Voraussetzung ist Docker mit Compose auf dem Host. Falls Docker fehlt, hilft die [Docker-Anleitung](https://docs.docker.com/get-docker/). Auf den Geräten der Familienmitglieder genügt ein Browser.

1. Den gesamten Projektordner auf den Host kopieren.
2. Unter Windows `install.cmd` doppelt anklicken. Unter Linux im Projektordner `bash install.sh` ausführen.
3. Den Namen oder die IP des Hosts eingeben, unter der die App erreichbar sein soll. Für einen Test nur auf diesem Rechner genügt die Eingabetaste.
4. Das Administratorkonto nach den Anweisungen anlegen.
5. Die angezeigte Webadresse und den Familiencode an die Mitglieder weitergeben. Mitglieder geben nur den Familiencode ein.

Danach ist die Familienanmeldung unter [http://localhost:18473/anmelden/](http://localhost:18473/anmelden/) erreichbar. Für die separate Admin-Anmeldung gibt es [http://localhost:18473/admin-anmelden/](http://localhost:18473/admin-anmelden/). Die Verwaltung befindet sich unter [http://localhost:18473/admin/](http://localhost:18473/admin/). Bei einer anderen Webadresse entsprechend den Host und Port ersetzen.

Der Installer erstellt die lokale Konfiguration, startet Nginx und die Anwendung und wartet auf die Datenbankmigration. Bei erneutem Start bleiben vorhandene Einstellungen und Daten erhalten.

Für eine bestehende Compose-Installation genügt nach dem Aktualisieren der Projektdateien `docker compose up --build -d --wait`. Das vorhandene Volume `family_data` wird weiterverwendet.

### Web-Port ändern

Standardmäßig verwendet die App den Web-Port `18473`. Der Installer fragt bei jedem Start, ob der Port geändert werden soll. Vorhandene Einstellungen bleiben ohne Bestätigung erhalten. Ist der Port belegt, in `.env` bei `WEB_PORT` einen freien Port eintragen und erneut starten.

```sh
docker compose up -d --wait
```

Die Anwendung ist anschließend unter dem eingestellten Port erreichbar, beispielsweise [http://localhost:18473](http://localhost:18473). Die Datenbank bleibt erhalten.

## Familiencode und Admin-Konto

Der Installer erzeugt beim ersten Start einen Familiencode und zeigt ihn am Ende an. Er steht anschließend in der Datei `.env` im Projektordner als `FAMILY_CODE`. Die Datei `.env.example` enthält nur Beispielwerte.

Zum Ändern den Wert in `.env` bearbeiten und im Projektordner ausführen.

```sh
docker compose up -d --force-recreate
```

Danach gilt der neue Code. Familienmitglieder müssen sich damit erneut anmelden.

Es gibt keinen voreingestellten Admin-Benutzernamen und kein Standardpasswort. Beim Installer werden die Daten beim Anlegen des Kontos abgefragt. Falls noch kein Admin-Konto besteht, kann es bei laufender Anwendung so angelegt werden.

```sh
docker compose exec web python manage.py setup_admin
```

Bei einem vorhandenen Admin-Konto ändert der folgende Befehl das Passwort. `BENUTZERNAME` durch den Namen des Kontos ersetzen.

```sh
docker compose exec web python manage.py changepassword BENUTZERNAME
```

Die Konten werden in der persistenten Datenbank gespeichert. Die `.env` mit dem Familiencode sollte nur mit den Personen geteilt werden, die die Einstellungen verwalten.

## Adresse und Betrieb

Die Datei `.env` enthält die Einstellungen. Nach Änderungen den Installer erneut starten oder `docker compose up --build -d` ausführen.

| Einstellung | Bedeutung |
|---|---|
| `WEB_HOST` | Name oder IP des Hosts, zum Beispiel `192.168.1.20` |
| `WEB_PORT` | Port auf dem Host, standardmäßig `18473` |
| `WEB_BIND_ADDRESS` | Host-Adresse für die Portfreigabe, standardmäßig `0.0.0.0` |
| `WEB_ORIGIN` | Optional die vollständige externe Webadresse, zum Beispiel `https://druck.example.org` |
| `FAMILY_CODE` | Gemeinsamer Code für die Familienanmeldung |
| `DJANGO_SECRET_KEY` | Vom Installer erzeugter Anwendungsschlüssel |

Im Heimnetz lautet die Adresse beispielsweise `http://192.168.1.20:18473`. Bei Hosting mit eigener Domain `WEB_HOST` auf die Domain und `WEB_ORIGIN` auf die vollständige HTTPS-Adresse setzen. Die Einrichtung der Domain und der HTTPS-Bereitstellung erfolgt beim Hosting-Anbieter.

Den Dienst mit `docker compose ps` ansehen, mit `docker compose logs -f nginx web` die Ausgabe verfolgen und mit `docker compose stop` anhalten. `docker compose up -d` startet ihn erneut.

## Deinstallation

Im ursprünglichen Projektordner unter Windows `uninstall.cmd` doppelt anklicken oder unter Linux `sh uninstall.sh` ausführen. Docker muss laufen. Der Deinstaller entfernt die Container und das zugehörige Docker-Netzwerk.

Standardmäßig bleiben Datenbank und `.env` erhalten. Wer auch Konten, Wünsche und Einstellungen endgültig löschen möchte, bestätigt die entsprechende Frage nochmals. Vorher bei Bedarf eine Sicherung erstellen. Docker-Images und Projektdateien bleiben erhalten.

Bei mehreren Compose-Dateien wird standardmäßig `compose.yaml` verwendet. Für die Installation mit dem fertigen Image `uninstall.cmd --image` oder `sh uninstall.sh --image` ausführen. Dabei denselben Ordner verwenden wie beim Start der Anwendung.

## Vorhandenen Nginx-Server verwenden

Der mitgelieferte Nginx funktioniert direkt mit Docker Compose. Für einen bereits vorhandenen Nginx auf demselben Host kann `WEB_BIND_ADDRESS=127.0.0.1` in `.env` gesetzt werden. Der bestehende Nginx leitet die Webadresse dann an `http://127.0.0.1:18473` weiter. Bei geändertem `WEB_PORT` den Port entsprechend anpassen.

`nginx/host-example.conf` enthält ein Beispiel für diese Weiterleitung. Den Beispieldomainnamen durch die eigene Domain ersetzen und `WEB_HOST` auf denselben Namen setzen. Für eine vorhandene HTTPS-Bereitstellung `WEB_ORIGIN` auf die vollständige Adresse setzen, etwa `https://druck.example.org`. Die HTTPS-Bereitstellung und die Domain werden am vorhandenen Webserver eingerichtet.

Die Anwendung verwendet relative Pfade ab `/`. Die Weiterleitung sollte deshalb die gesamte Domain oder eine eigene Subdomain bedienen.

## Manuell starten

Wer die Konfiguration selbst erstellen möchte, kopiert `.env.example` nach `.env` und ersetzt insbesondere `FAMILY_CODE` und `DJANGO_SECRET_KEY` durch eigene zufällige Werte. Danach:

```sh
docker compose up --build -d --wait
docker compose exec web python manage.py setup_admin
```

## Bedienung

- Familienmitglieder öffnen die Webadresse und geben den Familiencode ein. Persönliche Konten und Passwörter sind dafür nicht erforderlich.
- Ein Wunsch enthält Titel, Stückzahl, Farbe, Notiz und einen optionalen Modelllink. Ein Name kann freiwillig ergänzt werden.
- Über **MakerWorld durchsuchen** in der Wunschliste öffnet sich die MakerWorld-Modellsuche in einem neuen Tab.
- Über den gemeinsamen Familienzugang können alle Wünsche im Status „Neu“ bearbeitet und gelöscht werden.
- Nur Administratoren mit einem Django-Superuser-Konto können den Druckstatus ändern. Die Anmeldung erfolgt über **Admin** oder `/admin-anmelden/`. Die Kontoverwaltung liegt unter `/admin/`.
- Angemeldete Administratoren können in der Wunschliste über **Information für die Familie bearbeiten** einen Hinweis für alle Familienmitglieder veröffentlichen. Ein leeres Feld blendet den Hinweis aus.
- Bei einer bestehenden Installation bleiben bisherige Konten und Wünsche erhalten. Frühere Antragstellernamen werden weiterhin angezeigt.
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

Für lokale Tests ohne Docker eine Python-Umgebung erstellen, `requirements.txt` installieren und `python manage.py test` ausführen. Für die Familienanmeldung beim direkten Start muss `FAMILY_CODE` in der Umgebung gesetzt sein.
