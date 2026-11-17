# New article only. Selected Cystic performance is accepted and is not retested.
param([string]$Evidence='audit-artifacts/acne-like-eruptions-pilot-2026-11-17/performance')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
if(Test-Path -LiteralPath $Evidence){throw 'Preserve earlier measurements; choose a new folder.'}
New-Item -ItemType Directory -Path $Evidence | Out-Null
@{sourceSha=(git rev-parse HEAD);trackedDirty=[bool](git diff --name-only);protocol='Cold storage/new headless Chrome; default Lighthouse simulated mobile; no concurrent QA workloads';scope='Acne-Like Eruptions only; source-equivalent before flag off; after three mobile and one desktop'}|ConvertTo-Json|Set-Content -Encoding utf8 "$Evidence/run.json"
$eruptionsCli='C:/Projects/aastha-studio-v4-scenes/audit-artifacts/studio-v4-activation/runtime/qa/node_modules/lighthouse/cli/index.js'
foreach($eruptionsRun in @(@('before','mobile','1','8951'),@('after','mobile','1','8952'),@('after','mobile','2','8952'),@('after','mobile','3','8952'),@('after','desktop','1','8952'))){
 $eruptionsName="$($eruptionsRun[0])-$($eruptionsRun[1])-$($eruptionsRun[2])"
 $eruptionsArgs=@($eruptionsCli,"http://127.0.0.1:$($eruptionsRun[3])/blog/acne-like-eruptions/",'--chrome-path=C:/Program Files/Google/Chrome/Application/chrome.exe','--chrome-flags=--headless --no-sandbox','--only-categories=performance,accessibility','--output=json',"--output-path=$Evidence/$eruptionsName.json",'--save-assets','--quiet')
 if ($eruptionsRun[1] -eq 'desktop') {$eruptionsArgs+='--preset=desktop'}
 & node @eruptionsArgs
 if ($LASTEXITCODE -ne 0) {"Failed $eruptionsName ($LASTEXITCODE)"|Add-Content "$Evidence/failures.txt";throw "Incomplete Lighthouse run: $eruptionsName"}
 Write-Output "Completed $eruptionsName"
}
