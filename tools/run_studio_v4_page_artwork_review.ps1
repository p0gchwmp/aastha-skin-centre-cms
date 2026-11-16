$ErrorActionPreference = 'Stop'
$reviewSource = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $reviewSource
function Assert-ReviewStep { if ($LASTEXITCODE -ne 0) { throw "Review setup failed ($LASTEXITCODE)." } }
$reviewFixture = Join-Path $reviewSource 'audit-artifacts/page-artwork-studies/review.sqlite3'
if (Test-Path -LiteralPath $reviewFixture) { throw 'A local review fixture already exists. Preserve it; extract a fresh review folder to rebuild.' }
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
$env:DJANGO_SETTINGS_MODULE = 'tools.studio_v4_page_artwork_settings'
$env:AASTHA_STUDIO_V4 = '1'
$env:AASTHA_EDITORIAL_V37 = '1'
$env:PUBLIC_SITE_URL = 'https://www.aasthaskincentre.in'
py -3 -m venv .review-venv
Assert-ReviewStep
$reviewPython = Join-Path $reviewSource '.review-venv/Scripts/python.exe'
& $reviewPython -m pip install -r requirements.txt
Assert-ReviewStep
# The portable package includes the exact built UI. Node is optional for this preview.
if (-not (Test-Path -LiteralPath 'home/static/ui/studio-v4.js')) { throw 'Included UI is missing. Build frontend before previewing.' }
& $reviewPython manage.py migrate --noinput
Assert-ReviewStep
& $reviewPython manage.py initialize_cms
Assert-ReviewStep
& $reviewPython tools/build_studio_v4_renditions.py --release
Assert-ReviewStep
& $reviewPython tools/build_studio_v4_page_artwork.py
Assert-ReviewStep
& $reviewPython manage.py collectstatic --noinput
Assert-ReviewStep
Write-Host 'Private sample review: http://127.0.0.1:8883/'
Write-Host 'All artwork remains held. No database or patient-result binaries were supplied. No deployment.'
& $reviewPython manage.py runserver 127.0.0.1:8883 --noreload
