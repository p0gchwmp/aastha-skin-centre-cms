$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$reviewChrome=(Get-Content audit-artifacts/v5-review/chromium-path.txt -Raw).Trim()
$cli='C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/lighthouse/cli/index.js'
$out='audit-artifacts/complete-website-review'
@{sourceSha=(git rev-parse HEAD);conditions='Same8015 compressed loopback server, default simulated mobile or desktop preset, cold storage; no other browser QA running. Field INP unavailable.'} | ConvertTo-Json | Set-Content -Encoding utf8 "$out/lighthouse-run.json"
foreach($route in @('dr-cheena-langer','treatments/acne-treatment','treatments','blog/oily-skin-and-acne','locations/paloura','book-appointment','search')){
 foreach($mode in @('mobile','desktop')){
  $name=$route.Replace('/','-')
  $argsForRun=@($cli,"http://127.0.0.1:8015/$route/","--chrome-path=$reviewChrome",'--chrome-flags=--headless --no-sandbox','--output=json','--output=html',"--output-path=$out/lh-$name-$mode",'--quiet')
  if($mode-eq'desktop'){$argsForRun+='--preset=desktop'}
  & node @argsForRun
  if($LASTEXITCODE-ne 0){throw "Lighthouse failed: $route $mode"}
  Write-Output "Completed $route $mode"
 }
}
