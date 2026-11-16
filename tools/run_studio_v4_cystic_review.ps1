# Run only from an isolated extracted review package, with existing project dependencies.
param([string]$Python = 'python', [int]$Port = 8918)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
$reviewFixture = 'audit-artifacts/page-artwork-studies/review.sqlite3'
if (Test-Path -LiteralPath $reviewFixture) { throw 'A fixture already exists. Preserve it and use a fresh extracted review folder.' }
if (-not (Test-Path -LiteralPath 'audit-artifacts/cystic-acne-pilot-2026-11-17/artwork/renditions/cystic-800.avif')) { throw 'Included private artwork is missing.' }
if (-not (Test-Path -LiteralPath 'home/static/ui/studio-v4.js')) { throw 'Included built UI is missing.' }
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
$env:DJANGO_SETTINGS_MODULE = 'tools.studio_v4_cystic_settings'
$env:AASTHA_STUDIO_V4 = '1'
$env:AASTHA_EDITORIAL_V37 = '1'
foreach ($reviewArgs in @(@('manage.py','migrate','--noinput'), @('manage.py','initialize_cms'), @('tools/build_studio_v4_renditions.py','--release'), @('manage.py','collectstatic','--noinput'))) {
    & $Python @reviewArgs
    if ($LASTEXITCODE -ne 0) { throw 'Local reconstruction failed; its evidence is preserved. Use Python with requirements.txt installed.' }
}
Write-Host "Private isolated review: http://127.0.0.1:$Port/blog/cystic-acne/"
Write-Host 'Artwork and branch photos remain unapproved. No production database or deployment is involved.'
& $Python manage.py runserver "127.0.0.1:$Port" --noreload
