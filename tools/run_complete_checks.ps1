param([ValidateSet('legacy','v37')][string]$Mode='v37')
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:DJANGO_SETTINGS_MODULE='tools.v5_review_settings'
$env:AASTHA_EDITORIAL_V37=if($Mode-eq'legacy'){'0'}else{'1'}
$modules=@('home.test_complete','home.test_homepage_performance','home.test_homepage_interactions','home.test_accessibility_contrast','home.test_frontend_contracts','home.test_staging_robots','home.test_domain_cutover','home.test_google_measurement_readiness','home.test_flagship','home.test_flagship_rich')
if($Mode-eq'v37'){$modules+='home.test_editorial_v37'}else{$modules+=@('home.test_exact_pages','home.test_seo_foundation','home.test_seo_verification','home.test_local_search')}
$out=if($env:AASTHA_REVIEW_OUTPUT){$env:AASTHA_REVIEW_OUTPUT}else{'audit-artifacts/complete-website-review'}
$sourceSha=(git rev-parse HEAD).Trim()
& .venv/Scripts/python.exe manage.py test @modules --noinput --verbosity 1 *> "$out/tests-$Mode.log"
$resultCode=$LASTEXITCODE
$log=Get-Content "$out/tests-$Mode.log" -Raw
$count=if($log-match'Ran (\d+) tests'){$Matches[1]}else{'unknown'}
@{sourceSha=$sourceSha;mode=$Mode;flag=$env:AASTHA_EDITORIAL_V37;scope='Focused regression suites; not full production release certification';modules=$modules;exitCode=$resultCode;testCount=$count;passed=($resultCode-eq0)} | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 "$out/tests-$Mode.json"
Write-Output "$Mode exit$resultCode; $count tests at $sourceSha"
exit $resultCode
