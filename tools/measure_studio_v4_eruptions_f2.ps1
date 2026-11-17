# F2 only; accepted F1/Cystic/sitewide measurements are not repeated.
param([string]$Evidence='audit-artifacts/eruptions-f1-f2-refinement-2026-11-17/performance')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
if(Test-Path -LiteralPath $Evidence){throw 'Preserve existing measurements; choose a fresh evidence folder.'}
New-Item -ItemType Directory -Path $Evidence | Out-Null
@{sourceSha=(git rev-parse HEAD);trackedDirty=[bool](git diff --name-only);protocol='Cold storage/new Chrome; default simulated mobile, desktop preset; no concurrent QA';scope='Only new F2 asset, three mobile and one desktop runs'}|ConvertTo-Json|Set-Content -Encoding utf8 "$Evidence/run.json"
$f2Cli='C:/Projects/aastha-studio-v4-scenes/audit-artifacts/studio-v4-activation/runtime/qa/node_modules/lighthouse/cli/index.js'
foreach($f2Run in @(@('mobile','1'),@('mobile','2'),@('mobile','3'),@('desktop','1'))){
 $f2Name="F2-$($f2Run[0])-$($f2Run[1])"
 $f2Args=@($f2Cli,'http://127.0.0.1:8962/blog/acne-like-eruptions/','--chrome-path=C:/Program Files/Google/Chrome/Application/chrome.exe','--chrome-flags=--headless --no-sandbox','--only-categories=performance,accessibility','--output=json',"--output-path=$Evidence/$f2Name.json",'--save-assets','--quiet')
 if ($f2Run[0] -eq 'desktop') {$f2Args+='--preset=desktop'}
 & node @f2Args
 if ($LASTEXITCODE -ne 0) {"Failed $f2Name ($LASTEXITCODE)"|Add-Content "$Evidence/failures.txt";throw "Incomplete measurement: $f2Name"}
 Write-Output "Completed $f2Name"
}
