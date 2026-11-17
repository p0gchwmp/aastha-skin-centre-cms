param([string]$Evidence='audit-artifacts/reading-room-2026-11-17/performance-before',[string]$Origin='http://127.0.0.1:9001')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
if(Test-Path -LiteralPath $Evidence){throw 'Preserve existing measurements; select a new folder.'}
New-Item -ItemType Directory -Path $Evidence|Out-Null
@{sourceSha=(git rev-parse HEAD);trackedDirty=[bool](git diff --name-only);protocol='Cold fresh Chrome/default mobile simulation; no concurrent browser QA';route='/blog/post-acne-dark-marks/'}|ConvertTo-Json|Set-Content -Encoding utf8 "$Evidence/run.json"
$rrCli='C:/Projects/aastha-studio-v4-scenes/audit-artifacts/studio-v4-activation/runtime/qa/node_modules/lighthouse/cli/index.js'
foreach($rrRun in @(@('mobile','1'),@('mobile','2'),@('desktop','1'))){
 $rrName="$($rrRun[0])-$($rrRun[1])"
 $rrArgs=@($rrCli,"$Origin/blog/post-acne-dark-marks/",'--chrome-path=C:/Program Files/Google/Chrome/Application/chrome.exe','--chrome-flags=--headless --no-sandbox','--only-categories=performance,accessibility','--output=json',"--output-path=$Evidence/$rrName.json",'--save-assets','--quiet')
 if($rrRun[0] -eq 'desktop'){$rrArgs+='--preset=desktop'}
 & node @rrArgs
 if($LASTEXITCODE -ne 0){"Incomplete $rrName ($LASTEXITCODE)"|Add-Content "$Evidence/failures.txt";throw 'Incomplete measurement'}
 Write-Output "Completed $rrName"
}
