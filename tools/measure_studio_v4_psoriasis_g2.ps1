# Only the new G2 asset; accepted F2/Cystic and sitewide audits are out of scope.
param([string]$Evidence='audit-artifacts/psoriasis-g1-g2-comparison-2026-11-17/performance')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
if(Test-Path -LiteralPath $Evidence){throw 'Preserve measurements; choose a fresh evidence folder.'}
New-Item -ItemType Directory -Path $Evidence | Out-Null
@{sourceSha=(git rev-parse HEAD);trackedDirty=[bool](git diff --name-only);protocol='Cold storage/new Chrome; default simulated mobile, desktop preset; no concurrent QA';scope='Only G2, three mobile and one desktop runs'}|ConvertTo-Json|Set-Content -Encoding utf8 "$Evidence/run.json"
$g2Cli='C:/Projects/aastha-studio-v4-scenes/audit-artifacts/studio-v4-activation/runtime/qa/node_modules/lighthouse/cli/index.js'
foreach($g2Run in @(@('mobile','1'),@('mobile','2'),@('mobile','3'),@('desktop','1'))){
 $g2Name="G2-$($g2Run[0])-$($g2Run[1])"
 $g2Args=@($g2Cli,'http://127.0.0.1:8982/treatments/psoriasis-treatment/','--chrome-path=C:/Program Files/Google/Chrome/Application/chrome.exe','--chrome-flags=--headless --no-sandbox','--only-categories=performance,accessibility','--output=json',"--output-path=$Evidence/$g2Name.json",'--save-assets','--quiet')
 if ($g2Run[0] -eq 'desktop') {$g2Args+='--preset=desktop'}
 & node @g2Args
 if ($LASTEXITCODE -ne 0) {"Failed $g2Name ($LASTEXITCODE)"|Add-Content "$Evidence/failures.txt";throw "Incomplete measurement: $g2Name"}
 Write-Output "Completed $g2Name"
}
