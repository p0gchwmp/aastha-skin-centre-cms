$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$reviewChrome=(Get-Content audit-artifacts/v5-review/chromium-path.txt -Raw).Trim()
$cli='C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/lighthouse/cli/index.js'
@{sourceSha=(git rev-parse HEAD);dirty=[bool](git diff --name-only);conditions='Same compressed isolated server; default simulated mobile, cold storage; baseline-rich-rich-baseline'} | ConvertTo-Json | Set-Content -Encoding utf8 audit-artifacts/flagship-enrichment-review/lighthouse-run.json
foreach($run in @(@('flagship','mobile','1'),@('flagship-rich','mobile','1'),@('flagship-rich','mobile','2'),@('flagship','mobile','2'),@('flagship','desktop','1'),@('flagship-rich','desktop','1'))){
 $argsForRun=@($cli,"http://127.0.0.1:8013/?prototype=$($run[0])","--chrome-path=$reviewChrome",'--chrome-flags=--headless --no-sandbox','--output=json','--output=html',"--output-path=audit-artifacts/flagship-enrichment-review/lh-$($run[0])-$($run[1])-$($run[2])",'--quiet')
 if($run[1]-eq'desktop'){$argsForRun+='--preset=desktop'}
 & node @argsForRun
 if($LASTEXITCODE-ne 0){throw 'Lighthouse run failed'}
 Write-Output "Completed $($run -join ' ')"
}
