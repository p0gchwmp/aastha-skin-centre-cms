# Cold, comparable local runs. Do not run alongside browser regression or encoding jobs.
param([string]$Evidence = 'audit-artifacts/cystic-acne-pilot-2026-11-17/performance')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
$reviewCli = 'C:/Projects/aastha-studio-v4-scenes/audit-artifacts/studio-v4-activation/runtime/qa/node_modules/lighthouse/cli/index.js'
$reviewChrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
if (Test-Path -LiteralPath $Evidence) { throw 'Preserve previous measurements; choose a new evidence directory.' }
New-Item -ItemType Directory -Path $Evidence | Out-Null
@{ sourceSha=(git rev-parse HEAD); trackedDirty=[bool](git diff --name-only); started=(Get-Date).ToUniversalTime().ToString('o'); baseline='accepted ec2e60a running local page, new study absent'; protocol='Lighthouse default simulated mobile; cold storage and new Chrome per run; no concurrent QA jobs' } | ConvertTo-Json | Set-Content -Encoding utf8 (Join-Path $Evidence 'run.json')
$reviewRuns = @(@('before','mobile','1','8897'), @('after','mobile','1','8898'), @('after','mobile','2','8898'), @('before','mobile','2','8897'), @('after','mobile','3','8898'), @('after','desktop','1','8898'))
foreach ($reviewRun in $reviewRuns) {
    $reviewName = "$($reviewRun[0])-$($reviewRun[1])-$($reviewRun[2])"
    $reviewArgs = @($reviewCli,"http://127.0.0.1:$($reviewRun[3])/blog/cystic-acne/","--chrome-path=$reviewChrome",'--chrome-flags=--headless --no-sandbox','--only-categories=performance,accessibility','--output=json',"--output-path=$Evidence/$reviewName.json",'--save-assets','--quiet')
    if ($reviewRun[1] -eq 'desktop') { $reviewArgs += '--preset=desktop' }
    & node @reviewArgs
    if ($LASTEXITCODE -ne 0) { "Lighthouse failed ($LASTEXITCODE): $reviewName" | Add-Content -Encoding utf8 (Join-Path $Evidence 'failures.txt'); throw "Lighthouse failed: $reviewName; evidence retained." }
    Write-Output "Completed $reviewName"
}
