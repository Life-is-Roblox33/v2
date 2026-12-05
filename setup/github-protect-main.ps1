# GitHub-side safeguards for a studio repo (DECISIONS D-007: equal administrators, no required reviews).
# Either admin (username34577 or djacheta) may run it. Dry run by default. Idempotent: existing rulesets are updated.
#
#   powershell -ExecutionPolicy Bypass -File setup\github-protect-main.ps1                          # show current state and the rules
#   ... -Apply                    # apply the rulesets (asks to type APPLY; -Yes skips the prompt)
#   ... -Apply -RequireChecks     # also require the always-on CI checks on main (only when GitHub Actions runs on the repo)
#   ... -Remove                   # undo: delete these rulesets and main's classic protection rule
#
# Rulesets (bind everyone, admins included; nobody can bypass):
#   main: no force push or deletion   default branch: non_fast_forward + deletion
#   task branches: no force push      refs/heads/task/**: non_fast_forward (nobody overwrites the other developer's branch)
# Required checks use classic branch protection with admin bypass, so the owner's notes sync can still push to main.
# No approving review is required: either developer merges their own PR once validation passes (gh pr merge --auto).
param([switch]$Apply, [switch]$RequireChecks, [switch]$Remove, [switch]$Yes, [string]$Repo = "Life-is-Roblox33/v2")

$checks = @("checks", "studio", "lune", "windows-onboarding")  # always-running jobs (vault-checks.yml, studio-checks.yml).
# game-checks.yml only runs when games/ or dev/ change, so it can't be required without blocking other PRs.
$rulesets = @(
    [ordered]@{
        name = "main: no force push or deletion"; target = "branch"; enforcement = "active"
        conditions = [ordered]@{ ref_name = [ordered]@{ include = @("~DEFAULT_BRANCH"); exclude = @() } }
        rules = @(@{ type = "non_fast_forward" }, @{ type = "deletion" })
    },
    [ordered]@{
        name = "task branches: no force push"; target = "branch"; enforcement = "active"
        conditions = [ordered]@{ ref_name = [ordered]@{ include = @("refs/heads/task/**"); exclude = @() } }
        rules = @(@{ type = "non_fast_forward" })
    }
)
$protection = [ordered]@{
    required_status_checks = [ordered]@{ strict = $false; contexts = $checks }
    enforce_admins = $false
    required_pull_request_reviews = $null
    restrictions = $null
    allow_force_pushes = $false
    allow_deletions = $false
}

function Invoke-GhJson($method, $path, $body) {
    $tmp = New-TemporaryFile
    Set-Content -Path $tmp -Value ($body | ConvertTo-Json -Depth 8) -Encoding ASCII
    & gh api -X $method $path -H "Accept: application/vnd.github+json" --input $tmp.FullName | Out-Null
    $code = $LASTEXITCODE
    Remove-Item $tmp
    return $code
}

Write-Host "Repository: $Repo"
$existing = @(& gh api "repos/$Repo/rulesets" 2>$null | ConvertFrom-Json)
Write-Host "Current rulesets: $(@($existing | ForEach-Object { $_.name }) -join ', ')"
Write-Host "Current classic protection on main:"
& gh api "repos/$Repo/branches/main/protection" 2>&1 | Select-Object -First 1 | ForEach-Object { Write-Host "  $_" }

if ($Remove) {
    if (-not $Yes -and (Read-Host "Type REMOVE to delete the studio rulesets and main's protection") -ne "REMOVE") { Write-Host "Cancelled."; exit 0 }
    foreach ($r in $existing) { if ($rulesets.name -contains $r.name) { & gh api -X DELETE "repos/$Repo/rulesets/$($r.id)" } }
    & gh api -X DELETE "repos/$Repo/branches/main/protection" 2>$null
    exit 0
}

Write-Host "Rulesets to apply:"; $rulesets | ForEach-Object { Write-Host "  $($_.name): $($_.conditions.ref_name.include -join ',') -> $(($_.rules | ForEach-Object { $_.type }) -join ', ')" }
if ($RequireChecks) { Write-Host "Required checks on main (admins may bypass): $($checks -join ', ')" }
if (-not $Apply) { Write-Host "Dry run: nothing changed. Rerun with -Apply." -ForegroundColor Yellow; exit 0 }
if (-not $Yes -and (Read-Host "Type APPLY to change $Repo's rules") -ne "APPLY") { Write-Host "Cancelled."; exit 0 }

$code = 0
foreach ($rs in $rulesets) {
    $old = $existing | Where-Object { $_.name -eq $rs.name } | Select-Object -First 1
    if ($old) { $c = Invoke-GhJson "PUT" "repos/$Repo/rulesets/$($old.id)" $rs } else { $c = Invoke-GhJson "POST" "repos/$Repo/rulesets" $rs }
    if ($c -ne 0) { $code = $c; Write-Host "Failed: $($rs.name)" -ForegroundColor Red }
}
if ($RequireChecks -and $code -eq 0) { $code = Invoke-GhJson "PUT" "repos/$Repo/branches/main/protection" $protection }
& gh api -X PATCH "repos/$Repo" -F allow_auto_merge=true | Out-Null
if ($LASTEXITCODE -ne 0) { $code = $LASTEXITCODE }
if ($code -eq 0) { Write-Host "Applied. Auto-merge enabled." -ForegroundColor Green } else { Write-Host "Failed (exit $code)." -ForegroundColor Red }
exit $code
