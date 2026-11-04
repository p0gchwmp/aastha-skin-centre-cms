$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$reviewChrome=(Get-Content audit-artifacts/v5-review/chromium-path.txt -Raw).Trim()
$cli='C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/lighthouse/cli/index.js'
$out='audit-artifacts/homepage-master-review'
@{sourceSha=(git rev-parse HEAD);dirty=[bool](git diff --name-only);conditions='Both variants on SAME compressed loopback server8015; simulated mobile; cold storage; rich-complete-complete-rich. Previous8013 results used uncompressed HTML and are historical only.'} | ConvertTo-Json | Set-Content -Encoding utf8 "$out/lighthouse-run.json"
foreach($run in @(@('flagship-rich','mobile','1'),@('complete','mobile','1'),@('complete','mobile','2'),@('flagship-rich','mobile','2'),@('flagship-rich','desktop','1'),@('complete','desktop','1'))){
 $argsForRun=@($cli,"http://127.0.0.1:8015/?prototype=$($run[0])","--chrome-path=$reviewChrome",'--chrome-flags=--headless --no-sandbox','--output=json','--output=html',"--output-path=$out/lh-$($run[0])-$($run[1])-$($run[2])",'--quiet')
 if($run[1]-eq'desktop'){$argsForRun+='--preset=desktop'}
 & node @argsForRun
 if($LASTEXITCODE-ne 0){throw 'Lighthouse run failed'}
 Write-Output "Completed $($run -join ' ')"
}
