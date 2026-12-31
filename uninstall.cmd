@echo off
setlocal
cd /d "%~dp0" || goto :failed
set "compose_file="
if "%~1"=="--image" set "compose_file=compose.image.yaml"
if "%~1"=="--source" set "compose_file=compose.yaml"
if not "%~1"=="" if not defined compose_file goto :usage
if not defined compose_file if exist compose.yaml set "compose_file=compose.yaml"
if not defined compose_file set "compose_file=compose.image.yaml"
if not exist "%compose_file%" goto :missing
where docker >nul 2>&1 || goto :failed
call docker compose version >nul 2>&1 || goto :failed
call docker info >nul 2>&1 || goto :failed

choice /C JN /N /M "FamilyPrintHub-Container entfernen? [J/N] "
if errorlevel 2 goto :cancel
if not errorlevel 1 goto :cancel
choice /C JN /N /M "Auch Datenbank und .env unwiderruflich loeschen? [J/N] "
if errorlevel 2 goto :keep
if not errorlevel 1 goto :keep
choice /C JN /N /M "Endgueltiges Loeschen bestaetigen? [J/N] "
if errorlevel 2 goto :keep
if not errorlevel 1 goto :keep
call docker compose -f "%compose_file%" down --volumes
if errorlevel 1 goto :failed
if exist ".env" del /q ".env"
if exist ".env" goto :config_failed
echo Container, Datenbank-Volume und .env wurden entfernt.
goto :done

:keep
call docker compose -f "%compose_file%" down
if errorlevel 1 goto :failed
echo Container wurden entfernt. Datenbank und .env bleiben erhalten.
goto :done
:cancel
echo Abgebrochen.
goto :pause_end
:usage
echo Aufruf: uninstall.cmd [--source^|--image]
goto :error_end
:missing
echo Compose-Datei fehlt. Bitte den urspruenglichen Projektordner verwenden.
goto :error_end
:config_failed
echo Container und Datenbank wurden entfernt. Die Datei .env konnte nicht geloescht werden.
goto :error_end
:failed
echo Vorgang fehlgeschlagen. Docker mit Compose muss verfuegbar sein.
goto :error_end
:done
echo Docker-Images und Projektdateien bleiben erhalten.
:pause_end
pause
exit /b 0
:error_end
pause
exit /b 1
