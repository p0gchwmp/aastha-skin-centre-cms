param([string]$Evidence='audit-artifacts/search-readiness-2026-11-17/performance-final',[string]$Origin='http://127.0.0.1:9013')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
if(Test-Path -LiteralPath $Evidence){throw 'Preserve previous measurements; use a new folder.'}
New-Item -ItemType Directory -Path $Evidence|Out-Null
@{sourceSha=(git rev-parse HEAD);trackedDirty=[bool](git diff --name-only);origin=$Origin;protocol='Cold fresh Chrome/default Lighthouse mobile simulation, sequential without concurrent browser QA'}|ConvertTo-Json|Set-Content -Encoding utf8 "$Evidence/run.json"
$seoCli='C:/Projects/aastha-studio-v4-scenes/audit-artifacts/studio-v4-activation/runtime/qa/node_modules/lighthouse/cli/index.js'
foreach($seoPage in @(@('article','/blog/post-acne-dark-marks/'),@('physician','/dr-cheena-langer/'),@('search','/search/'))){
 foreach($seoRun in 1,2){
  $seoName="$($seoPage[0])-mobile-$seoRun"
  & node $seoCli "$Origin$($seoPage[1])" '--chrome-path=C:/Program Files/Google/Chrome/Application/chrome.exe' '--chrome-flags=--headless --no-sandbox' '--only-categories=performance,accessibility,seo' '--output=json' "--output-path=$Evidence/$seoName.json" '--save-assets' '--quiet'
  if($LASTEXITCODE -ne 0){"Incomplete $seoName ($LASTEXITCODE)"|Add-Content "$Evidence/failures.txt";throw 'Incomplete trace'}
  Write-Output "Completed $seoName"
 }
}
