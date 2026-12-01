# Serve one game's Rojo project to your own Studio (localhost only, so two developers' PCs never clash).
#   powershell -ExecutionPolicy Bypass -File setup\start-rojo.ps1 [-Game grow-a-monster] [-Port 34872]
# Use a different -Port only when you serve two games at once on the same PC, and set the same port in
# Studio's Rojo plugin. Default game: $env:V2_ROJO_GAME, else grow-a-monster.
param([string]$Game = "", [int]$Port = 34872)
$repo = Split-Path -Parent $PSScriptRoot
if (-not $Game) { $Game = $env:V2_ROJO_GAME }
if (-not $Game) { $Game = "grow-a-monster" }
$project = Join-Path $repo "games\$Game\default.project.json"
if (-not (Test-Path $project)) {
    $games = (Get-ChildItem (Join-Path $repo "games") -Directory | Where-Object { Test-Path (Join-Path $_.FullName "default.project.json") }).Name -join ", "
    Write-Host "No Rojo project for '$Game'. Games with one: $games" -ForegroundColor Red
    exit 1
}
$rojo = Get-Command rojo -ErrorAction SilentlyContinue
if (-not $rojo) {
    $local = Join-Path $repo "tools\rojo.exe"
    if (Test-Path $local) { $rojo = $local } else { Write-Host "rojo not found: run 'rokit install' in the repo (setup\onboard.ps1 -Install)" -ForegroundColor Red; exit 1 }
}
Push-Location $repo  # Rokit picks the version pinned in rokit.toml from the current folder
try {
    Write-Host "Serving games\$Game on localhost:$Port (Ctrl+C to stop). In Studio: Plugins > Rojo > Connect."
    & $rojo serve $project --port $Port
} finally { Pop-Location }
