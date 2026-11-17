param([string]$Evidence='audit-artifacts/secondary-pages-2026-11-17/performance-before',[string]$Origin='http://127.0.0.1:9011')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
if(Test-Path -LiteralPath $Evidence){throw 'Preserve prior measurements; choose a new folder.'}
New-Item -ItemType Directory -Path $Evidence|Out-Null
@{sourceSha=(git rev-parse HEAD);trackedDirty=[bool](git diff --name-only);origin=$Origin;protocol='Fresh cold Chrome, default Lighthouse simulated mobile, sequential; no concurrent browser QA'}|ConvertTo-Json|Set-Content -Encoding utf8 "$Evidence/run.json"
$secondaryCli='C:/Projects/aastha-studio-v4-scenes/audit-artifacts/studio-v4-activation/runtime/qa/node_modules/lighthouse/cli/index.js'
foreach($secondaryPage in @(@('contact','/contact/'),@('locations','/locations/'),@('search','/search/?query=zzzznomatchingpage'),@('missing','/not-a-published-page/'))){
 foreach($secondaryRun in @(@('mobile','1'),@('mobile','2'))){
  $secondaryName="$($secondaryPage[0])-$($secondaryRun[0])-$($secondaryRun[1])"
  $secondaryArgs=@($secondaryCli,"$Origin$($secondaryPage[1])",'--chrome-path=C:/Program Files/Google/Chrome/Application/chrome.exe','--chrome-flags=--headless --no-sandbox','--only-categories=performance,accessibility','--output=json',"--output-path=$Evidence/$secondaryName.json",'--save-assets','--quiet')
  & node @secondaryArgs
  if($LASTEXITCODE -ne 0){"Incomplete $secondaryName ($LASTEXITCODE); inspect report"|Add-Content "$Evidence/failures.txt"}
  Write-Output "Attempted $secondaryName"
 }
}
