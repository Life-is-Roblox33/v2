# Phase 2 of studio/OBSIDIAN_SYNC.md: give Obsidian its own clone that stays on main, so the 10-minute
# Obsidian Git backup never commits or pulls inside the clone you (and Claude) develop in.
#
#   powershell -ExecutionPolicy Bypass -File setup\obsidian-sync-clone.ps1           # dry run: prints the plan, changes nothing
#   powershell -ExecutionPolicy Bypass -File setup\obsidian-sync-clone.ps1 -Apply    # does it
#
# Needs the owner's approval first (DECISIONS D-006). Deletes nothing, moves nothing: it creates a NEW folder
# next to your dev clone, copies your Obsidian settings (root .obsidian folder, which holds Obsidian Git's
# settings) into it, and installs the guard hooks. You then open the new folder as a vault in Obsidian; the old
# vault stays in Obsidian's list until you remove it. Phone sync is unchanged (it syncs main on GitHub).
param(
    [switch]$Apply,
    [string]$DevRepo = (Split-Path -Parent $PSScriptRoot),
    [string]$Target = ""
)
$RepoUrl = "https://github.com/Life-is-Roblox33/v2.git"
# Default OUTSIDE OneDrive: OneDrive syncing a .git folder can corrupt it and makes conflict copies that Obsidian Git
# then commits. The phone syncs through GitHub (Obsidian Git), not OneDrive, so this changes nothing for it.
if (-not $Target) { $Target = Join-Path $env:USERPROFILE "Obsidian\v2-notes" }
foreach ($p in @($DevRepo, $Target)) {
    if ($env:OneDrive -and $p.StartsWith($env:OneDrive, [StringComparison]::OrdinalIgnoreCase)) {
        Write-Host "WARNING: $p is inside OneDrive. Git repositories inside OneDrive can be corrupted by its sync; keep clones outside it." -ForegroundColor Yellow
    }
}
$obsSrc = Join-Path $DevRepo ".obsidian"

Write-Host "Dev clone (keep developing here): $DevRepo"
Write-Host "Notes clone for Obsidian (new):    $Target"
$steps = @(
    "git clone $RepoUrl `"$Target`"   (branch main)",
    "git -C `"$Target`" config core.hooksPath dev/git-hooks   (notes-only commits on main; no force pushes)",
    "copy `"$obsSrc`" -> `"$Target\.obsidian`"   (your themes, plugins and Obsidian Git settings; the source is left as is)",
    "Then in Obsidian: vault switcher > Open folder as vault > $Target",
    "Then in the OLD vault: turn Obsidian Git's auto commit-and-sync off there (Settings > Obsidian Git), so only the notes clone syncs"
)
$i = 1; foreach ($s in $steps) { Write-Host ("  {0}. {1}" -f $i, $s); $i++ }

if (-not $Apply) { Write-Host "`nDry run: nothing changed. Rerun with -Apply after the owner approves." -ForegroundColor Yellow; exit 0 }
if (-not (Test-Path (Join-Path $DevRepo ".git"))) { Write-Host "Not a git clone: $DevRepo" -ForegroundColor Red; exit 1 }
if (Test-Path $Target) { Write-Host "Target already exists, leaving it alone: $Target" -ForegroundColor Red; exit 1 }
$answer = Read-Host "Create $Target now? [y/N]"
if ($answer -notmatch '^(y|yes)$') { Write-Host "Cancelled."; exit 0 }

& git clone $RepoUrl $Target
if ($LASTEXITCODE -ne 0) { Write-Host "clone failed" -ForegroundColor Red; exit 1 }
& git -C $Target config core.hooksPath dev/git-hooks
& git -C $Target config fetch.prune true
if (Test-Path $obsSrc) {
    Copy-Item -Recurse -Force $obsSrc (Join-Path $Target ".obsidian")
    Write-Host "Copied Obsidian settings."
} else { Write-Host "No .obsidian folder in the dev clone: Obsidian will start with default settings; reinstall Obsidian Git there." -ForegroundColor Yellow }
Write-Host "`nDone. Next: open $Target as a vault in Obsidian, check Obsidian Git shows branch 'main', then turn auto-sync off in the old vault." -ForegroundColor Green
