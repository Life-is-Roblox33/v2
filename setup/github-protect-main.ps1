# Branch protection for main (DECISIONS D-004). OWNER ONLY, and only after approving it: this changes
# repository security settings. Dry run by default.
#
#   powershell -ExecutionPolicy Bypass -File setup\github-protect-main.ps1                    # show the rules and current state
#   powershell -ExecutionPolicy Bypass -File setup\github-protect-main.ps1 -Apply             # apply (asks to type APPLY)
#   ... -Apply -IncludeAdmins     # also bind admins (blocks the owner's direct notes pushes to main: do Obsidian phase 2/3 first)
#   ... -Remove                   # undo: delete the protection rule
#
# Rules: changes reach main only through a pull request with 1 approving review (code owners for infra paths),
# the always-on CI checks must pass, conversations resolved, no force pushes, no deletion.
#   ... -Apply -TaskBranches     # also add a ruleset that blocks force pushes on task/** branches (someone running
#                                 git push --force --no-verify can't overwrite the other developer's branch)
param([switch]$Apply, [switch]$IncludeAdmins, [switch]$Remove, [switch]$TaskBranches, [string]$Repo = "Life-is-Roblox33/v2")

$checks = @("checks", "studio", "lune", "windows-onboarding")  # always-running jobs (vault-checks.yml, studio-checks.yml).
# game-checks.yml only runs when games/ or dev/ change, so it can't be required without blocking other PRs.
$rules = [ordered]@{
    required_status_checks = [ordered]@{ strict = $false; contexts = $checks }
    enforce_admins = [bool]$IncludeAdmins
    required_pull_request_reviews = [ordered]@{ required_approving_review_count = 1; require_code_owner_reviews = $true; dismiss_stale_reviews = $true }
    restrictions = $null
    allow_force_pushes = $false
    allow_deletions = $false
    required_conversation_resolution = $true
}
$json = $rules | ConvertTo-Json -Depth 5
Write-Host "Repository: $Repo (branch main)"
Write-Host "Current protection:"
& gh api "repos/$Repo/branches/main/protection" 2>&1 | Select-Object -First 3 | ForEach-Object { Write-Host "  $_" }
if ($Remove) {
    if ((Read-Host "Type REMOVE to delete main's protection rule") -ne "REMOVE") { Write-Host "Cancelled."; exit 0 }
    & gh api -X DELETE "repos/$Repo/branches/main/protection"
    exit $LASTEXITCODE
}
Write-Host "Rules to apply:"; Write-Host $json
if (-not $Apply) { Write-Host "Dry run: nothing changed. Rerun with -Apply after approving." -ForegroundColor Yellow; exit 0 }
if (-not $IncludeAdmins) { Write-Host "Admins can still bypass (owner's notes sync keeps pushing to main)." -ForegroundColor Yellow }
if ((Read-Host "Type APPLY to change $Repo's branch protection") -ne "APPLY") { Write-Host "Cancelled."; exit 0 }
$tmp = New-TemporaryFile
Set-Content -Path $tmp -Value $json -Encoding ASCII
& gh api -X PUT "repos/$Repo/branches/main/protection" -H "Accept: application/vnd.github+json" --input $tmp.FullName
$code = $LASTEXITCODE
Remove-Item $tmp
if ($code -eq 0 -and $TaskBranches) {
    $rs = [ordered]@{
        name = "task branches: no force push"; target = "branch"; enforcement = "active"
        conditions = [ordered]@{ ref_name = [ordered]@{ include = @("refs/heads/task/**"); exclude = @() } }
        rules = @(@{ type = "non_fast_forward" })
    }
    $tmp2 = New-TemporaryFile
    Set-Content -Path $tmp2 -Value ($rs | ConvertTo-Json -Depth 6) -Encoding ASCII
    & gh api -X POST "repos/$Repo/rulesets" --input $tmp2.FullName
    $code = $LASTEXITCODE
    Remove-Item $tmp2
}
if ($code -eq 0) { Write-Host "Branch protection applied." -ForegroundColor Green } else { Write-Host "Failed (exit $code). Nothing else changed." -ForegroundColor Red }
exit $code
