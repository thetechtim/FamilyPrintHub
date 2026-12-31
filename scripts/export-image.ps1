$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$package = Join-Path (Get-Location) 'dist/familyprinthub-1.0.0'
New-Item -ItemType Directory -Force -Path $package | Out-Null
docker build --platform linux/amd64 --target all-in-one -t familyprinthub:1.0.0 .
if ($LASTEXITCODE -ne 0) { throw 'Image-Build fehlgeschlagen.' }
docker save -o (Join-Path $package 'familyprinthub-1.0.0.tar') familyprinthub:1.0.0
if ($LASTEXITCODE -ne 0) { throw 'Image-Export fehlgeschlagen.' }
Copy-Item compose.image.yaml, .env.example, uninstall.cmd, uninstall.sh -Destination $package
Copy-Item deployment/README.md -Destination $package
Write-Host "Paket erstellt: $package"
