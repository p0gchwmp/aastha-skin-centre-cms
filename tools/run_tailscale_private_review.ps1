<#
.SYNOPSIS
  Optional secured Tailscale-only temporary staff review server (fallback if Render build minutes are exhausted).

.DESCRIPTION
  - Binds Django STRICTLY to loopback (127.0.0.1:9188) — NEVER exposes a public port.
  - Requires explicit Basic Auth credentials via environment variables (STAGING_BASIC_AUTH_USER / STAGING_BASIC_AUTH_PASSWORD).
  - Enables private staff review mode: admin locked (403), WhatsApp/calls simulated, noindex enforced, feedback drawer active.
  - Prints the exact private Tailnet HTTPS command (`tailscale serve`) for owner execution. NEVER enables `tailscale funnel` (public internet).
#>
param(
    [int]$Port = 9188,
    [string]$AcceptedDir = "C:\Projects\aastha-studio-v4-completion",
    [string]$PythonExe = "C:\Projects\aastha-skin-centre-cms\.venv\Scripts\python.exe"
)

$ErrorActionPreference = "Stop"

if (-not $env:STAGING_BASIC_AUTH_USER -or -not $env:STAGING_BASIC_AUTH_PASSWORD) {
    Write-Error "Set STAGING_BASIC_AUTH_USER and STAGING_BASIC_AUTH_PASSWORD in your shell before starting private review."
    exit 1
}

$tsHost = ""
try {
    $tsJson = tailscale status --json | ConvertFrom-Json
    $tsHost = ($tsJson.Self.DNSName).TrimEnd(".")
} catch {
    Write-Warning "Could not read Tailscale DNS name; ensure Tailscale is signed in."
}

$allowedHostArgs = @()
if ($tsHost) {
    $allowedHostArgs += @("--allowed-host", $tsHost)
    Write-Host ""
    Write-Host "=== Tailscale Private Staff Review (Tailnet-Only, NOT Public Funnel) ===" -ForegroundColor Cyan
    Write-Host "1. Local loopback server: http://127.0.0.1:$Port/"
    Write-Host "2. In a second terminal, expose ONLY inside your private Tailnet over HTTPS:"
    Write-Host "     tailscale serve --bg --https=8443 http://127.0.0.1:$Port" -ForegroundColor Yellow
    Write-Host "   Private Staff URL: https://$tsHost`:8443/" -ForegroundColor Green
    Write-Host "3. NEVER run 'tailscale funnel' (which would expose the server publicly)."
    Write-Host "4. When staff review finishes, remove ONLY this handler:"
    Write-Host "     tailscale serve --https=8443 off" -ForegroundColor Yellow
    Write-Host ""
}

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

& $PythonExe "tools\run_studio_v4_premium_review.py" `
    --accepted $AcceptedDir `
    --port $Port `
    --artwork `
    --derma-dew `
    --staff-review `
    --basic-auth-user $env:STAGING_BASIC_AUTH_USER `
    --basic-auth-password $env:STAGING_BASIC_AUTH_PASSWORD `
    @allowedHostArgs
