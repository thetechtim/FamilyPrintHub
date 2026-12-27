@echo off
setlocal
cd /d "%~dp0" || goto :failed
echo FamilyPrintHub wird eingerichtet.
where docker >nul 2>&1 || goto :no_docker
call docker compose version >nul 2>&1 || goto :no_compose
call docker info >nul 2>&1 || goto :docker_stopped

if exist ".env" goto :existing
powershell.exe -NoProfile -Command "$name = Read-Host 'Servername oder IP fuer die Webadresse [localhost]'; if ([string]::IsNullOrWhiteSpace($name)) { $name = 'localhost' }; if ($name -notmatch '^[a-zA-Z0-9.-]+$') { Write-Host 'Bitte nur Namen oder IP ohne Port eingeben.'; exit 1 }; $code = [guid]::NewGuid().ToString('N').Substring(0,12).ToUpperInvariant(); $key = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N'); $content = 'FAMILY_CODE=' + $code + [Environment]::NewLine + 'DJANGO_SECRET_KEY=' + $key + [Environment]::NewLine + 'WEB_HOST=' + $name + [Environment]::NewLine; [IO.File]::WriteAllText((Join-Path (Get-Location) '.env'), $content, (New-Object System.Text.UTF8Encoding($false)))"
if errorlevel 1 goto :failed
echo Lokale Einstellungen wurden erstellt.
goto :check_config

:existing
echo Vorhandene Einstellungen werden beibehalten.

:check_config
powershell.exe -NoProfile -Command "$line = Get-Content -LiteralPath '.env' | Where-Object { $_ -match '^FAMILY_CODE=\S+' } | Select-Object -First 1; if (-not $line) { exit 1 }"
if errorlevel 1 goto :missing_code
echo Container wird gebaut und die Datenbank eingerichtet. Der erste Start kann dauern.
call docker compose up --build -d --wait --wait-timeout 180
if errorlevel 1 goto :failed
echo Administratorkonto einrichten oder vorhandenes Konto uebernehmen.
call docker compose exec web python manage.py setup_admin
if errorlevel 1 goto :failed
echo.
powershell.exe -NoProfile -Command "$values = @{}; Get-Content -LiteralPath '.env' | Where-Object { $_ -match '^([A-Z_]+)=(.*)$' } | ForEach-Object { $parts = $_ -split '=', 2; $values[$parts[0]] = $parts[1] }; $name = $values['WEB_HOST']; if (-not $name) { $name = 'localhost' }; $port = $values['WEB_PORT']; if (-not $port) { $port = '8000' }; $url = $values['WEB_ORIGIN']; if (-not $url) { $url = 'http://' + $name + ':' + $port }; Write-Host ('FamilyPrintHub ist bereit: ' + $url); Write-Host ('Familiencode fuer die Registrierung: ' + $values['FAMILY_CODE']); Start-Process $url"
goto :done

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
