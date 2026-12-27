$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Join-Path $PSScriptRoot '..')
$python = Join-Path (Get-Location) '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Bitte zuerst eine virtuelle Python-Umgebung unter .venv erstellen.'
}
function Run-Python {
    param([string[]]$Arguments)
    & $python @Arguments
    if ($LASTEXITCODE -ne 0) { throw 'Ein Build-Schritt ist fehlgeschlagen.' }
}
Run-Python @('-m', 'pip', 'install', '-r', 'requirements-windows.txt')
Run-Python @('manage.py', 'collectstatic', '--noinput')
New-Item -ItemType Directory -Force 'build/windows', 'dist/windows' | Out-Null
$dist = (Join-Path (Get-Location) 'dist/windows')
$work = (Join-Path (Get-Location) 'build/windows')
Run-Python @('-m', 'PyInstaller', '--noconfirm', '--distpath', $dist, '--workpath', $work, 'windows_app/server.spec')
Run-Python @('-m', 'PyInstaller', '--noconfirm', '--onefile', '--windowed', '--name', 'FamilyPrintHub',
    '--distpath', $dist, '--workpath', $work, '--specpath', $work, '--paths', (Get-Location).Path, 'windows_app/client.py')
Run-Python @('-m', 'PyInstaller', '--noconfirm', '--onefile', '--windowed', '--name', 'FamilyPrintHub-Installer',
    '--distpath', $dist, '--workpath', $work, '--specpath', $work, '--paths', (Get-Location).Path,
    '--add-data', "$dist\Server.exe;payload", '--add-data', "$dist\FamilyPrintHub.exe;payload", 'windows_app/installer.py')
Write-Host "Fertig: $dist"
