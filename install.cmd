@echo off
setlocal
cd /d "%~dp0" || goto :failed
echo FamilyPrintHub wird eingerichtet.
where docker >nul 2>&1 || goto :no_docker
call docker compose version >nul 2>&1 || goto :no_compose
call docker info >nul 2>&1 || goto :docker_stopped

if exist ".env" goto :existing
powershell.exe -NoProfile -Command "$name = Read-Host 'Servername oder IP fuer die Webadresse [localhost]'; if ([string]::IsNullOrWhiteSpace($name)) { $name = 'localhost' }; if ($name -notmatch '^[a-zA-Z0-9.-]+$') { Write-Host 'Bitte nur Namen oder IP ohne Port eingeben.'; exit 1 }; $code = [guid]::NewGuid().ToString('N').Substring(0,12).ToUpperInvariant(); $key = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N'); $nl = [Environment]::NewLine; $content = 'FAMILY_CODE=' + $code + $nl + 'DJANGO_SECRET_KEY=' + $key + $nl + 'WEB_HOST=' + $name + $nl + 'WEB_PORT=18473' + $nl; [IO.File]::WriteAllText((Join-Path (Get-Location) '.env'), $content, (New-Object System.Text.UTF8Encoding($false)))"
if errorlevel 1 goto :failed
echo Lokale Einstellungen wurden erstellt.
goto :check_config

:existing
echo Vorhandene Einstellungen werden beibehalten.

:check_config
powershell.exe -NoProfile -Command "$line = Get-Content -LiteralPath '.env' | Where-Object { $_ -match '^FAMILY_CODE=\S+' } | Select-Object -First 1; if (-not $line) { exit 1 }"
if errorlevel 1 goto :missing_code
powershell.exe -NoProfile -Command "$lines = @(Get-Content -LiteralPath '.env'); $entry = $lines | Where-Object { $_ -match '^WEB_PORT=' } | Select-Object -Last 1; $current = '18473'; if ($entry -and $entry.Substring(9)) { $current = $entry.Substring(9) }; Write-Host ('Aktueller Web-Port: ' + $current); $answer = Read-Host 'Port aendern? [j/N]'; if ($answer -notmatch '^(j|ja)$') { exit 0 }; $port = Read-Host 'Neuer Web-Port'; $number = 0; if (-not [int]::TryParse($port, [ref]$number) -or $number -lt 1 -or $number -gt 65535) { Write-Host 'Bitte einen gueltigen Port eingeben.'; exit 1 }; $updated = @($lines | Where-Object { $_ -notmatch '^WEB_PORT=' }) + ('WEB_PORT=' + $number); [IO.File]::WriteAllLines((Join-Path (Get-Location) '.env'), [string[]]$updated, (New-Object System.Text.UTF8Encoding($false)))"
if errorlevel 1 goto :failed
echo Container wird gebaut und die Datenbank eingerichtet. Der erste Start kann dauern.
call docker compose up --build -d --wait --wait-timeout 180
if errorlevel 1 goto :port_hint
echo Administratorkonto einrichten oder vorhandenes Konto uebernehmen.
call docker compose exec web python manage.py setup_admin
if errorlevel 1 goto :failed
echo.
powershell.exe -NoProfile -Command "$values = @{}; Get-Content -LiteralPath '.env' | Where-Object { $_ -match '^([A-Z_]+)=(.*)$' } | ForEach-Object { $parts = $_ -split '=', 2; $values[$parts[0]] = $parts[1] }; $name = $values['WEB_HOST']; if (-not $name) { $name = 'localhost' }; $port = $values['WEB_PORT']; if (-not $port) { $port = '18473' }; $url = $values['WEB_ORIGIN']; if (-not $url) { $url = 'http://' + $name + ':' + $port }; Write-Host ('FamilyPrintHub ist bereit: ' + $url); Write-Host ('Familiencode fuer die Registrierung: ' + $values['FAMILY_CODE']); Start-Process $url"
goto :done

:port_hint
echo Falls der Web-Port belegt ist, WEB_PORT in .env z.B. auf 18473 aendern und erneut starten.
goto :failed

:no_docker
echo Docker wurde nicht gefunden. Bitte Docker mit Compose installieren und erneut starten.
goto :failed
:no_compose
echo Docker Compose ist nicht verfuegbar.
goto :failed
:docker_stopped
echo Docker laeuft nicht. Bitte Docker starten und den Installer erneut ausfuehren.
goto :failed
:missing_code
echo In .env fehlt FAMILY_CODE. Bitte dort einen Familiencode eintragen und erneut starten.
goto :failed
:failed
echo Einrichtung fehlgeschlagen. Bitte die Ausgabe oben pruefen und erneut starten.
echo Vorhandene Daten bleiben erhalten.
set "result=1"
goto :pause_end
:done
set "result=0"
:pause_end
echo.
pause
exit /b %result%
