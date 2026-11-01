# Matched loopback server, cold browser storage, Lighthouse default simulated mobile.
# Run after the final local commit without simultaneous browser/CPU-heavy jobs.
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
Set-Location $taskRoot
$reviewChrome = (Get-Content audit-artifacts/v5-review/chromium-path.txt -Raw).Trim()
$lighthouseCli = 'C:/Users/GIGABYTE/AppData/Local/Temp/agent-tmp/aastha-playwright/node_modules/lighthouse/cli/index.js'
@{sourceSha=(git rev-parse HEAD); trackedDirty=[bool](git diff --name-only); started=(Get-Date).ToUniversalTime().ToString('o'); order='V51, flagship, flagship, V51 mobile; V51, flagship desktop'} | ConvertTo-Json | Set-Content -Encoding utf8 audit-artifacts/flagship-review/lighthouse-run.json
$runs = @(
    @('v51','mobile','1'), @('flagship','mobile','1'),
    @('flagship','mobile','2'), @('v51','mobile','2'),
    @('v51','desktop','1'), @('flagship','desktop','1')
)
foreach ($run in $runs) {
    $variant = if ($run[0] -eq 'v51') { 'v5-1' } else { 'flagship' }
    $reportPath = "audit-artifacts/flagship-review/lh-$($run[0])-$($run[1])-$($run[2])"
    $arguments = @($lighthouseCli,"http://127.0.0.1:8011/?prototype=$variant", "--chrome-path=$reviewChrome",'--chrome-flags=--headless --no-sandbox','--output=json','--output=html',"--output-path=$reportPath",'--quiet')
    if ($run[1] -eq 'desktop') { $arguments += '--preset=desktop' }
    & node @arguments
    if ($LASTEXITCODE -ne 0) { throw "Lighthouse failed: $reportPath" }
    Write-Output "Completed $reportPath"
}
