# Focused new-image/new-layout runs only; accepted E1/sitewide audits are not rerun.
param([string]$Evidence = 'audit-artifacts/cystic-final-comparison-2026-11-17/performance')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
if(Test-Path -LiteralPath $Evidence){throw 'Preserve existing measurements; choose a fresh folder.'}
New-Item -ItemType Directory -Path $Evidence | Out-Null
@{sourceSha=(git rev-parse HEAD);trackedDirty=[bool](git diff --name-only);protocol='Cold storage/new headless Chrome; default Lighthouse simulated mobile and desktop preset; no concurrent QA jobs';scope='E2 B mobile twice; E2 A/B desktop. No accepted engineering rerun.'}|ConvertTo-Json|Set-Content -Encoding utf8 "$Evidence/run.json"
$comparisonCli='C:/Projects/aastha-studio-v4-scenes/audit-artifacts/studio-v4-activation/runtime/qa/node_modules/lighthouse/cli/index.js'
foreach($comparisonRun in @(@('B','mobile','1','8922'),@('B','mobile','2','8922'),@('A','desktop','1','8921'),@('B','desktop','1','8922'))){
 $comparisonName="$($comparisonRun[0])-$($comparisonRun[1])-$($comparisonRun[2])"
 $comparisonArgs=@($comparisonCli,"http://127.0.0.1:$($comparisonRun[3])/blog/cystic-acne/",'--chrome-path=C:/Program Files/Google/Chrome/Application/chrome.exe','--chrome-flags=--headless --no-sandbox','--only-categories=performance,accessibility','--output=json',"--output-path=$Evidence/$comparisonName.json",'--save-assets','--quiet')
 if ($comparisonRun[1] -eq 'desktop'){$comparisonArgs+='--preset=desktop'}
 & node @comparisonArgs
 if ($LASTEXITCODE -ne 0){"Failed $comparisonName ($LASTEXITCODE)"|Add-Content "$Evidence/failures.txt";throw "Incomplete Lighthouse run: $comparisonName"}
 Write-Output "Completed $comparisonName"
}
