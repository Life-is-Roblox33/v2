# Studio onboarding for Windows (idempotent: safe to rerun; it repairs what is missing and changes nothing that is fine).
#
#   First time, from any folder (clones the repo if needed):
#     powershell -ExecutionPolicy Bypass -File .\onboard.ps1 -Install
#   Later, from the repo:
#     powershell -ExecutionPolicy Bypass -File setup\onboard.ps1            # check + repo settings (no installs)
#     powershell -ExecutionPolicy Bypass -File setup\onboard.ps1 -Install   # also offer to install what is missing
#     powershell -ExecutionPolicy Bypass -File setup\onboard.ps1 -CheckOnly # read-only: changes nothing at all
#
# Every install or download asks first (y/N) unless -Yes. Nothing runs as administrator; winget may show its own
# UAC prompt for some installers, which you can refuse. Downloads come only from the official sources in
# setup/tool-pins.json and are checked against the SHA-256 digest GitHub publishes for the release asset.
# Writes a verification report to <repo>\.studio-local\onboarding-report.json and .md (git-ignored).
[CmdletBinding()]
param(
    [string]$RepoPath = "",
    [string]$ExpectedLogin = "",
    [switch]$Install,
    [switch]$Yes,
    [switch]$CheckOnly,
    [switch]$NonInteractive,
    [switch]$SkipStudio,
    [switch]$SkipTests,
    [switch]$WithBlender
)

# "Continue": in Windows PowerShell 5.1, "Stop" turns any stderr line of a native command (git, gh) into a terminating error.
$ErrorActionPreference = "Continue"
Set-StrictMode -Version 1
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$RepoSlug = "Life-is-Roblox33/v2"
$RepoUrl = "https://github.com/$RepoSlug.git"
$script:Results = New-Object System.Collections.ArrayList

function Add-Result([string]$Item, [string]$Status, [string]$Detail = "", [string]$Fix = "") {
    [void]$script:Results.Add([pscustomobject]@{ Item = $Item; Status = $Status; Detail = $Detail; Fix = $Fix })
    $color = @{ OK = "Green"; FIXED = "Cyan"; INSTALLED = "Cyan"; WARN = "Yellow"; MISSING = "Red"; FAIL = "Red"; SKIP = "DarkGray" }[$Status]
    if (-not $color) { $color = "White" }
    Write-Host ("[{0,-9}] {1}: {2}" -f $Status, $Item, $Detail) -ForegroundColor $color
    if ($Fix -and $Status -ne "OK") { Write-Host ("            -> {0}" -f $Fix) -ForegroundColor DarkYellow }
}

function Confirm-Step([string]$Message) {
    if ($CheckOnly) { return $false }
    if ($Yes) { return $true }
    if ($NonInteractive) { return $false }
    $answer = Read-Host "$Message [y/N]"
    return ($answer -match '^(y|yes)$')
}

function Find-Exe([string]$Name) {
    $c = Get-Command $Name -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($c) { return $c.Source }
    return $null
}

function Get-FirstLine([string]$Exe, [string[]]$Arguments) {
    try {
        $out = & $Exe @Arguments 2>&1 | Select-Object -First 1
        if ($null -eq $out) { return "" }
        return $out.ToString().Trim()
    } catch { return "" }
}

function Get-Ver([string]$Text) {
    $m = [regex]::Match($Text, '(\d+)\.(\d+)(?:\.(\d+))?')
    if (-not $m.Success) { return $null }
    $patch = 0
    if ($m.Groups[3].Success) { $patch = [int]$m.Groups[3].Value }
    return New-Object Version ([int]$m.Groups[1].Value), ([int]$m.Groups[2].Value), $patch
}

function Update-SessionPath {
    $machine = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $user = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = "$machine;$user;$env:USERPROFILE\.rokit\bin"
}

function Install-Winget([string]$Id, [string]$What) {
    if (-not (Find-Exe "winget")) {
        Add-Result $What "MISSING" "winget not available" "Install '$What' by hand from its official site, then rerun"
        return $false
    }
    if (-not (Confirm-Step "Install $What with winget ($Id, from the winget community repository)?")) { return $false }
    & winget install --id $Id --exact --source winget --accept-package-agreements --accept-source-agreements
    Update-SessionPath
    return ($LASTEXITCODE -eq 0)
}

function Get-VerifiedGithubAsset([string]$Repo, [string]$Tag, [string]$AssetName, [string]$AssetPattern, [string]$OutDir) {
    # Downloads one release asset and checks it against the SHA-256 digest GitHub publishes for it.
    $headers = @{ "User-Agent" = "v2-studio-onboarding"; "Accept" = "application/vnd.github+json" }
    $rel = $null
    foreach ($t in @($Tag, "v$Tag")) {
        try { $rel = Invoke-RestMethod -ErrorAction Stop -Headers $headers -Uri "https://api.github.com/repos/$Repo/releases/tags/$t"; break } catch { $rel = $null }
    }
    if (-not $rel) { throw "release $Tag not found in $Repo" }
    $asset = $null
    foreach ($a in $rel.assets) {
        if (($AssetName -and $a.name -eq $AssetName) -or ($AssetPattern -and $a.name -like "*$AssetPattern")) { $asset = $a; break }
    }
    if (-not $asset) { throw "no matching asset in $Repo $Tag" }
    New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
    $file = Join-Path $OutDir $asset.name
    # GitHub's release CDN occasionally answers with a transient error (seen: HTTP 618 "jwt:expired"): retry.
    for ($try = 1; $try -le 4; $try++) {
        try { Invoke-WebRequest -ErrorAction Stop -UseBasicParsing -Headers @{ "User-Agent" = "v2-studio-onboarding" } -Uri $asset.browser_download_url -OutFile $file; break }
        catch { if ($try -eq 4) { throw }; Write-Host "download failed ($($_.Exception.Message)), retry $try of 3" -ForegroundColor Yellow; Start-Sleep -Seconds (5 * $try) }
    }
    $actual = (Get-FileHash -Algorithm SHA256 -Path $file).Hash.ToLowerInvariant()
    $expected = ""
    if ($asset.PSObject.Properties.Name -contains "digest" -and $asset.digest) { $expected = ($asset.digest -replace '^sha256:', '').ToLowerInvariant() }
    if (-not $expected) {
        Write-Host "GitHub publishes no digest for $($asset.name). SHA-256 of the download: $actual" -ForegroundColor Yellow
        # Never accepted by -Yes or -NonInteractive: an unverified binary needs a person to say yes.
        $ok = $false
        if (-not $Yes -and -not $NonInteractive -and -not $CheckOnly) { $ok = ((Read-Host "Use it anyway (only if you trust $Repo)? [y/N]") -match '^(y|yes)$') }
        if (-not $ok) { Remove-Item $file -Force; throw "unverified download refused" }
    } elseif ($expected -ne $actual) {
        Remove-Item $file -Force
        throw "SHA-256 mismatch for $($asset.name): expected $expected, got $actual (download deleted)"
    }
    return $file
}

function Redact([string]$Text) {
    # Longest, most specific values first; case-insensitive literal replacement.
    $pairs = New-Object System.Collections.ArrayList
    foreach ($kv in @(@($RepoPath, "<repo>"), @($env:OneDrive, "<OneDrive>"), @($env:LOCALAPPDATA, "<LOCALAPPDATA>"),
                      @($env:APPDATA, "<APPDATA>"), @($env:USERPROFILE, "~"), @($env:TEMP, "<TEMP>"))) {
        if ($kv[0]) { [void]$pairs.Add($kv) }
    }
    foreach ($kv in ($pairs | Sort-Object { $_[0].Length } -Descending)) {
        $Text = [regex]::Replace($Text, [regex]::Escape($kv[0]), $kv[1], "IgnoreCase")
    }
    $Text = [regex]::Replace($Text, '(?i)([a-z]:\\users\\)[^\\/ ]+', '$1<user>')
    foreach ($kv in @(@($env:USERNAME, "<user>"), @($env:COMPUTERNAME, "<pc>"))) {
        if ($kv[0] -and $kv[0].Length -ge 3) { $Text = [regex]::Replace($Text, "(?i)\b" + [regex]::Escape($kv[0]) + "\b", $kv[1]) }
    }
    return [regex]::Replace($Text, '[\w.+-]+@[\w-]+\.[\w.]+', '<email hidden>')
}

# ------------------------------------------------------------------------------------------------ start
Write-Host "== Studio onboarding ($RepoSlug) ==" -ForegroundColor White
$mode = "configure"
if ($CheckOnly) { $mode = "check-only (read-only)" } elseif ($Install) { $mode = "configure + install (asks first)" }
Write-Host "Mode: $mode"
Update-SessionPath
Add-Result "Windows / PowerShell" "OK" ("{0} / PowerShell {1}" -f [Environment]::OSVersion.VersionString, $PSVersionTable.PSVersion)

# ------------------------------------------------------------------------------------------------ git + gh
$git = Find-Exe "git"
if (-not $git -and $Install) { if (Install-Winget "Git.Git" "Git") { $git = Find-Exe "git" } }
if ($git) {
    $gv = Get-FirstLine $git @("--version")
    $status = "OK"; if ((Get-Ver $gv) -lt (New-Object Version 2, 40, 0)) { $status = "WARN" }
    Add-Result "Git" $status $gv "Update Git: winget upgrade Git.Git"
} else { Add-Result "Git" "MISSING" "git not on PATH" "Rerun with -Install, or install Git for Windows (winget install Git.Git)" }

$gh = Find-Exe "gh"
if (-not $gh -and $Install) { if (Install-Winget "GitHub.cli" "GitHub CLI") { $gh = Find-Exe "gh" } }
$login = ""
if ($gh) {
    Add-Result "GitHub CLI" "OK" (Get-FirstLine $gh @("--version"))
    $login = (& $gh api user --jq .login 2>$null)
    if ($LASTEXITCODE -ne 0 -or -not $login) {
        $login = ""
        if (-not $CheckOnly -and -not $NonInteractive -and (Confirm-Step "Sign in to GitHub now with YOUR OWN account (gh auth login opens a browser)?")) {
            & $gh auth login --hostname github.com --git-protocol https --web
            $login = (& $gh api user --jq .login 2>$null)
        }
    }
    if ($login) {
        $st = "OK"; $d = "signed in as $login"
        if ($ExpectedLogin -and $login -ne $ExpectedLogin) { $st = "WARN"; $d += " (expected $ExpectedLogin)" }
        Add-Result "GitHub sign-in" $st $d "gh auth logout; gh auth login   (use your own account)"
        & $gh auth setup-git 2>$null | Out-Null
    } else { Add-Result "GitHub sign-in" "MISSING" "gh is not signed in" "gh auth login   (your own account; never share tokens)" }
} else { Add-Result "GitHub CLI" "MISSING" "gh not on PATH" "Rerun with -Install (winget install GitHub.cli)" }

# ------------------------------------------------------------------------------------------------ repository
if (-not $RepoPath) {
    $here = Split-Path -Parent $PSScriptRoot
    if (Test-Path (Join-Path $here "studio\ownership.json")) { $RepoPath = $here }
    else { $RepoPath = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "GitHub\v2" }
}
if (-not (Test-Path (Join-Path $RepoPath ".git"))) {
    if ($git -and (Confirm-Step "Clone $RepoUrl into $RepoPath ?")) {
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $RepoPath) | Out-Null
        & $git clone $RepoUrl $RepoPath
    }
}
if (-not (Test-Path (Join-Path $RepoPath ".git"))) {
    Add-Result "Repository" "MISSING" "no clone at $RepoPath" "Rerun with -Install, or: git clone $RepoUrl `"$RepoPath`""
} else {
    $RepoPath = (Resolve-Path $RepoPath).Path
    Push-Location $RepoPath
    try {
        $origin = (& $git remote get-url origin 2>$null)
        if ($origin -match 'username34577/v2(\.git)?$') {
            if (-not $CheckOnly) {
                & $git remote set-url origin $RepoUrl
                Add-Result "Git remote" "FIXED" "origin was the old name ($origin); now $RepoUrl (GitHub redirected it anyway)"
            } else { Add-Result "Git remote" "WARN" "origin uses the old name $origin" "git remote set-url origin $RepoUrl" }
        } elseif ($origin -match [regex]::Escape($RepoSlug)) { Add-Result "Git remote" "OK" $origin }
        else { Add-Result "Git remote" "WARN" "origin is '$origin'" "Expected $RepoUrl. Check you are in the right clone." }

        if ($env:OneDrive -and $RepoPath.StartsWith($env:OneDrive, [StringComparison]::OrdinalIgnoreCase)) {
            Add-Result "Clone location" "WARN" "the clone is inside OneDrive (its sync can corrupt .git and create conflict copies)" "Recommended: a clone outside OneDrive, e.g. `$env:USERPROFILE\GitHub\v2 (move only when nothing is uncommitted; studio/OBSIDIAN_SYNC.md)"
        } else { Add-Result "Clone location" "OK" "not inside OneDrive" }
        $dirty = @(& $git status --porcelain)
        $branch = (& $git symbolic-ref --short -q HEAD)
        if ($dirty.Count -gt 0) { Add-Result "Local changes" "WARN" "$($dirty.Count) uncommitted file(s) on $branch (left untouched)" "Commit them on a task branch or stash them; onboarding never touches them" }
        else { Add-Result "Local changes" "OK" "clean on $branch" }

        $name = (& $git config user.name); $email = (& $git config user.email)
        if ($name -and $email) { Add-Result "Git author" "OK" "$name <$email>" }
        else { Add-Result "Git author" "MISSING" "user.name/user.email not set" "git config --global user.name `"Your Name`"; git config --global user.email `"you@users.noreply.github.com`"" }

        $want = [ordered]@{ "core.hooksPath" = "dev/git-hooks"; "fetch.prune" = "true"; "merge.conflictStyle" = "diff3" }
        foreach ($k in $want.Keys) {
            $cur = (& $git config --local --get $k)
            if ($cur -eq $want[$k]) { Add-Result "git $k" "OK" $cur }
            elseif ($CheckOnly) { Add-Result "git $k" "WARN" "is '$cur'" "git config --local $k $($want[$k])" }
            else { & $git config --local $k $want[$k]; Add-Result "git $k" "FIXED" "set to $($want[$k]) (this clone only)" }
        }
        # V2_REPO always means "the clone that holds the LihFolk vault": a private game repo's onboarding must not
        # repoint it (its CLAUDE.md finds the vault through V2_REPO).
        if (-not (Test-Path (Join-Path $RepoPath "LihFolk Vault V2"))) {
            $cur = [Environment]::GetEnvironmentVariable("V2_REPO", "User")
            if ($cur -and (Test-Path (Join-Path $cur "LihFolk Vault V2"))) { Add-Result "V2_REPO" "OK" "points at the vault clone (left as is)" }
            else { Add-Result "V2_REPO" "MISSING" "no V2 vault clone registered" "Run setup\onboard.ps1 in your v2 clone first" }
        } elseif (-not $CheckOnly) {
            if ([Environment]::GetEnvironmentVariable("V2_REPO", "User") -ne $RepoPath) {
                [Environment]::SetEnvironmentVariable("V2_REPO", $RepoPath, "User")
                Add-Result "V2_REPO" "FIXED" "user environment variable -> $RepoPath (used by Rojo Autostart.bat)"
            } else { Add-Result "V2_REPO" "OK" $RepoPath }
        }
    } finally { Pop-Location }
}

# ------------------------------------------------------------------------------------------------ runtimes
$pins = $null
if (Test-Path (Join-Path $RepoPath "setup\tool-pins.json")) { $pins = Get-Content -Raw (Join-Path $RepoPath "setup\tool-pins.json") | ConvertFrom-Json }

$py = $null
foreach ($cand in @("py", "python", "python3")) {
    $p = Find-Exe $cand
    if ($p) {
        $v = Get-FirstLine $p @("--version")
        if ($v -match 'Python \d') { $py = $p; break }
    }
}
if (-not $py -and $Install) { if (Install-Winget "Python.Python.3.12" "Python 3.12") { $py = Find-Exe "py"; if (-not $py) { $py = Find-Exe "python" } } }
if ($py) {
    $pv = Get-FirstLine $py @("--version")
    $st = "OK"; if ((Get-Ver $pv) -lt (New-Object Version 3, 10, 0)) { $st = "WARN" }
    Add-Result "Python" $st "$pv ($py)" "Python 3.10+ needed: winget install Python.Python.3.12"
} else { Add-Result "Python" "MISSING" "no python/py on PATH (the Microsoft Store alias does not count)" "Rerun with -Install (winget install Python.Python.3.12)" }

$node = Find-Exe "node"
if (-not $node -and $Install) { if (Install-Winget "OpenJS.NodeJS.LTS" "Node.js LTS") { $node = Find-Exe "node" } }
if ($node) {
    $nv = Get-FirstLine $node @("--version")
    $st = "OK"; if ((Get-Ver $nv) -lt (New-Object Version 18, 0, 0)) { $st = "WARN" }
    Add-Result "Node.js" $st $nv "Node 18+: winget install OpenJS.NodeJS.LTS"
} else { Add-Result "Node.js" "MISSING" "node not on PATH" "Rerun with -Install (winget install OpenJS.NodeJS.LTS)" }

$claude = Find-Exe "claude"
if (-not $claude -and $Install -and (Find-Exe "npm")) {
    if (Confirm-Step "Install Claude Code from npm (@anthropic-ai/claude-code, Anthropic's official package)?") {
        & npm install -g "@anthropic-ai/claude-code"
        Update-SessionPath
        $claude = Find-Exe "claude"
    }
}
if ($claude) { Add-Result "Claude Code" "OK" (Get-FirstLine $claude @("--version")) "Sign in with YOUR OWN Claude account: run claude" }
else { Add-Result "Claude Code" "MISSING" "claude not on PATH" "Install per https://docs.claude.com/en/docs/claude-code (or rerun with -Install after Node.js)" }

# ------------------------------------------------------------------------------------------------ Luau toolchain (Rokit)
$rokit = Find-Exe "rokit"
if (-not $rokit -and $Install -and $pins) {
    if (Confirm-Step "Download Rokit $($pins.rokit.version) from github.com/$($pins.rokit.github) (verified by SHA-256) and run 'rokit self-install' (user folder, no admin)?") {
        try {
            $tmp = Join-Path $env:TEMP "v2-rokit"
            $zip = Get-VerifiedGithubAsset $pins.rokit.github $pins.rokit.version "" $pins.rokit.asset_pattern $tmp
            Expand-Archive -ErrorAction Stop -Force -Path $zip -DestinationPath $tmp
            $exe = Get-ChildItem -Path $tmp -Recurse -Filter "rokit.exe" | Select-Object -First 1
            & $exe.FullName self-install
            Update-SessionPath
            $rokit = Find-Exe "rokit"
        } catch { Add-Result "Rokit download" "FAIL" $_.Exception.Message "Install by hand: https://github.com/rojo-rbx/rokit (releases)" }
    }
}
if ($rokit) {
    Add-Result "Rokit" "OK" (Get-FirstLine $rokit @("--version"))
    if ((Test-Path (Join-Path $RepoPath "rokit.toml")) -and -not $CheckOnly -and (-not $NonInteractive -or $Yes)) {
        if (Confirm-Step "Run 'rokit install' in the repo (installs the versions pinned in rokit.toml; Rokit asks you to trust each tool)?") {
            # -Yes means the person already accepted the tools pinned in rokit.toml (reviewed in git), so Rokit's
            # per-tool trust prompt is skipped only then.
            $rokitArgs = @("install"); if ($Yes) { $rokitArgs += "--no-trust-check" }
            Push-Location $RepoPath
            try {
                for ($try = 1; $try -le 3; $try++) {  # Rokit downloads from GitHub too; retry transient failures
                    & $rokit @rokitArgs
                    if ($LASTEXITCODE -eq 0) { break }
                    Write-Host "rokit install failed (exit $LASTEXITCODE), retry $try of 2" -ForegroundColor Yellow
                    Start-Sleep -Seconds (10 * $try)
                }
            } finally { Pop-Location }
            Update-SessionPath
        }
    }
} else { Add-Result "Rokit" "MISSING" "rokit not on PATH" "Rerun with -Install, or see dev/lint/README.md" }

if (Test-Path (Join-Path $RepoPath "rokit.toml")) {
    $toml = Get-Content -Raw (Join-Path $RepoPath "rokit.toml")
    foreach ($m in [regex]::Matches($toml, '(?m)^([\w-]+)\s*=\s*"[^"@]+@([^"]+)"')) {
        $tool = $m.Groups[1].Value; $pin = $m.Groups[2].Value.TrimStart("v")
        $exe = Find-Exe $tool
        if (-not $exe) { Add-Result $tool "MISSING" "pinned $pin, not installed" "rokit install   (in the repo folder)"; continue }
        Push-Location $RepoPath
        try { $line = Get-FirstLine $exe @("--version") } finally { Pop-Location }
        if ($line -match [regex]::Escape($pin)) { Add-Result $tool "OK" $line }
        else { Add-Result $tool "WARN" "found '$line', pinned $pin" "rokit install   (run inside the repo so Rokit uses the pinned version)" }
    }
}

# Luau compiler (CI compile check). Pinned to the version CI uses; installed into <repo>\tools\luau (git-ignored).
$luauDir = Join-Path $RepoPath "tools\luau"
$luauc = Join-Path $luauDir "luau-compile.exe"
if (-not (Test-Path $luauc) -and (Find-Exe "luau-compile")) { $luauc = Find-Exe "luau-compile" }
if (-not (Test-Path $luauc) -and $Install -and $pins) {
    if (Confirm-Step "Download Luau $($pins.luau.version) (luau-compile, luau-analyze) from github.com/$($pins.luau.github) into tools\luau (verified by SHA-256)?") {
        try {
            $zip = Get-VerifiedGithubAsset $pins.luau.github $pins.luau.version $pins.luau.asset "" (Join-Path $env:TEMP "v2-luau")
            Expand-Archive -ErrorAction Stop -Force -Path $zip -DestinationPath $luauDir
            $luauc = Join-Path $luauDir "luau-compile.exe"
        } catch { Add-Result "Luau download" "FAIL" $_.Exception.Message "" }
    }
}
$luauPin = "?"; if ($pins) { $luauPin = $pins.luau.version }
if (Test-Path $luauc) { Add-Result "Luau compiler" "OK" "$luauc (CI pins $luauPin)" }
else { Add-Result "Luau compiler" "MISSING" "luau-compile not found" "Rerun with -Install (goes to tools\luau, git-ignored)" }

# ------------------------------------------------------------------------------------------------ Roblox Studio + MCP + Rojo plugin
if (-not $SkipStudio) {
    $studio = Get-ChildItem "$env:LOCALAPPDATA\Roblox\Versions\*\RobloxStudioBeta.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($studio) { Add-Result "Roblox Studio" "OK" $studio.Directory.Name } else { Add-Result "Roblox Studio" "MISSING" "not installed for this user" "Install Studio from https://create.roblox.com (sign in with YOUR OWN Roblox account)" }
    $mcpBat = Join-Path $env:LOCALAPPDATA "Roblox\mcp.bat"
    if (Test-Path $mcpBat) { Add-Result "Studio MCP server" "OK" "mcp.bat present" } else { Add-Result "Studio MCP server" "MISSING" "mcp.bat not found" "Studio: Assistant > ... > Manage MCP Servers > Enable Studio as MCP server" }
    if ($claude) {
        $mcpList = (& $claude mcp list 2>&1 | Out-String)
        if ($mcpList -match 'Roblox_Studio') { Add-Result "Claude MCP registration" "OK" "Roblox_Studio registered" }
        elseif ((Test-Path $mcpBat) -and (Confirm-Step "Register Studio's MCP server with Claude Code for your user (claude mcp add --scope user Roblox_Studio ...)?")) {
            & $claude mcp add --scope user Roblox_Studio -- cmd.exe /c "%LOCALAPPDATA%\Roblox\mcp.bat"
            Add-Result "Claude MCP registration" "FIXED" "Roblox_Studio added (restart Claude Code)"
        } else { Add-Result "Claude MCP registration" "MISSING" "Roblox_Studio not registered" "claude mcp add --scope user Roblox_Studio -- cmd.exe /c `"%LOCALAPPDATA%\Roblox\mcp.bat`"" }
    }
    $rojoPlugin = Join-Path $env:LOCALAPPDATA "Roblox\Plugins\RojoManagedPlugin.rbxm"
    $rojo = Find-Exe "rojo"
    if (Test-Path $rojoPlugin) { Add-Result "Rojo Studio plugin" "OK" "installed" }
    elseif ($rojo -and (Confirm-Step "Install the Rojo plugin into Studio (rojo plugin install; writes one file to your Studio plugins folder)?")) {
        Push-Location $RepoPath; try { & $rojo plugin install } finally { Pop-Location }
        Add-Result "Rojo Studio plugin" "FIXED" "installed (restart Studio)"
    } else { Add-Result "Rojo Studio plugin" "MISSING" "not installed" "rojo plugin install   (inside the repo, after rokit install)" }
} else { Add-Result "Roblox Studio checks" "SKIP" "-SkipStudio" }

# Blender (optional: modelling skills)
$blender = Find-Exe "blender"
if (-not $blender) { $b = Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1; if ($b) { $blender = $b.FullName } }
if (-not $blender -and $Install -and $WithBlender) { if (Install-Winget "BlenderFoundation.Blender" "Blender (optional, for modelling skills)") { $b = Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue | Select-Object -First 1; if ($b) { $blender = $b.FullName } } }
if ($blender) { Add-Result "Blender" "OK" $blender } else { Add-Result "Blender" "WARN" "not found (optional)" "Only needed for the Blender modelling skills: rerun with -Install -WithBlender" }

# ------------------------------------------------------------------------------------------------ skills
if ($claude -and (Test-Path (Join-Path $RepoPath ".claude-plugin\marketplace.json"))) {
    $mk = (& $claude plugin marketplace list 2>&1 | Out-String)
    $repoFwd = $RepoPath -replace '\\', '/'
    if ($mk -match [regex]::Escape($RepoPath) -or $mk -match [regex]::Escape($repoFwd)) { Add-Result "LihFolk plugin source" "OK" "marketplace points at this clone" }
    elseif ($mk -match 'lihfolk') { Add-Result "LihFolk plugin source" "WARN" "a 'lihfolk' marketplace exists but not from this clone (upstream lacks this studio's skills)" "claude plugin marketplace remove lihfolk; claude plugin marketplace add `"$RepoPath`"; claude plugin install lihfolk@lihfolk" }
    elseif (Confirm-Step "Add this clone as the LihFolk plugin marketplace and install the plugin (skills, commands, agents, Luau check hook)?") {
        & $claude plugin marketplace add $RepoPath
        & $claude plugin install "lihfolk@lihfolk"
        Add-Result "LihFolk plugin source" "FIXED" "installed from this clone (restart Claude Code)"
    } else { Add-Result "LihFolk plugin source" "MISSING" "plugin not installed from this clone" "claude plugin marketplace add `"$RepoPath`"; claude plugin install lihfolk@lihfolk" }
}

$extFile = Join-Path $RepoPath "studio\external-skills.json"
if (Test-Path $extFile) {
    foreach ($s in (Get-Content -Raw $extFile | ConvertFrom-Json).skills) {
        $dest = Join-Path $env:USERPROFILE (".claude\skills\" + $s.name)
        if (Test-Path (Join-Path $dest "SKILL.md")) { Add-Result "Skill $($s.name)" "OK" $dest; continue }
        if ($git -and (Confirm-Step "Install external skill '$($s.name)' from $($s.source) at commit $($s.ref) into $dest ? (licence: $($s.license))")) {
            $src = Join-Path $env:LOCALAPPDATA ("v2-studio\" + $s.name + "-src")
            if (-not (Test-Path (Join-Path $src ".git"))) { & $git init -q $src; & $git -C $src remote add origin $s.source }
            & $git -C $src fetch -q --depth 1 origin $s.ref
            & $git -C $src checkout -q --detach FETCH_HEAD
            $head = (& $git -C $src rev-parse HEAD)
            $inner = Get-ChildItem -Path $src -Recurse -Filter "SKILL.md" | Where-Object { $_.Directory.Name -eq $s.name } | Select-Object -First 1
            if ($head -ne $s.ref) { Add-Result "Skill $($s.name)" "FAIL" "could not check out pinned commit $($s.ref) (got $head)" "Install by hand: $($s.docs)" }
            elseif ($inner) {
                New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
                if (Test-Path $dest) { Move-Item $dest ("$dest.backup-" + (Get-Date).ToString("yyyyMMdd-HHmmss")) }
                Copy-Item -Recurse $inner.Directory.FullName $dest
                foreach ($lf in $s.license_files) { if (Test-Path (Join-Path $src $lf)) { Copy-Item (Join-Path $src $lf) (Join-Path $dest $lf) } }
                Add-Result "Skill $($s.name)" "INSTALLED" "$dest at $($s.ref.Substring(0, 7)), licence file kept (read its LOCAL.template.md; see $($s.docs))"
            } else { Add-Result "Skill $($s.name)" "FAIL" "no $($s.name)/SKILL.md in $($s.source)" "Install by hand: $($s.docs)" }
        } else { Add-Result "Skill $($s.name)" "MISSING" "not in ~\.claude\skills" "Rerun with -Install, or follow $($s.docs)" }
    }
}

# ------------------------------------------------------------------------------------------------ media learning (studio/MEDIA_LEARNING.md)
if ($claude -and (Test-Path (Join-Path $RepoPath ".claude-plugin\plugin.json"))) {
    $want = (Get-Content -Raw (Join-Path $RepoPath ".claude-plugin\plugin.json") | ConvertFrom-Json).version
    $have = Join-Path $env:USERPROFILE ".claude\plugins\cache\lihfolk\lihfolk\$want"
    if (Test-Path $have) { Add-Result "LihFolk plugin version" "OK" $want }
    elseif (Confirm-Step "Update the LihFolk plugin to $want (claude plugin marketplace update + plugin update)?") {
        & $claude plugin marketplace update lihfolk
        & $claude plugin update "lihfolk@lihfolk"
        Add-Result "LihFolk plugin version" "FIXED" "updated to $want (restart Claude Code)"
    } else { Add-Result "LihFolk plugin version" "WARN" "installed plugin is older than $want" "claude plugin marketplace update lihfolk; claude plugin update lihfolk@lihfolk; restart Claude Code" }
}
if ($py) {
    $pyArgs = @(); if ((Split-Path -Leaf $py) -eq "py.exe") { $pyArgs = @("-3") }
    $null = & $py @pyArgs -c "import PIL" 2>&1
    if ($LASTEXITCODE -eq 0) { Add-Result "Pillow" "OK" "perceptual image hashes available" }
    elseif (Confirm-Step "Install Pillow (python -m pip install --user pillow; image duplicate detection)?") {
        & $py @pyArgs -m pip install --user --quiet pillow
        if ($LASTEXITCODE -eq 0) { Add-Result "Pillow" "INSTALLED" "pip --user" } else { Add-Result "Pillow" "FAIL" "pip failed" "python -m pip install --user pillow" }
    } else { Add-Result "Pillow" "MISSING" "only exact duplicates are detected without it" "python -m pip install --user pillow" }
}
$ffmpeg = Find-Exe "ffmpeg"
if (-not $ffmpeg -and $Install) { if (Install-Winget "Gyan.FFmpeg" "FFmpeg (video frames and fingerprints)") { $ffmpeg = Find-Exe "ffmpeg" } }
if ($ffmpeg -and (Find-Exe "ffprobe")) { Add-Result "FFmpeg" "OK" $ffmpeg }
else { Add-Result "FFmpeg" "MISSING" "videos get no frames or fingerprints" "Rerun with -Install (winget install Gyan.FFmpeg), then open a new terminal" }
if ($login) {
    $dev = [Environment]::GetEnvironmentVariable("STUDIO_DEVELOPER", "User")
    if ($dev -eq $login) { Add-Result "STUDIO_DEVELOPER" "OK" $dev }
    elseif (-not $CheckOnly) {
        [Environment]::SetEnvironmentVariable("STUDIO_DEVELOPER", $login, "User")
        Add-Result "STUDIO_DEVELOPER" "FIXED" "user environment variable -> $login (research provenance; restart Claude Code)"
    } else { Add-Result "STUDIO_DEVELOPER" "WARN" "not set (research provenance falls back to the gh login)" "Rerun without -CheckOnly" }
}
if ($py -and (Test-Path (Join-Path $RepoPath "research\Roblox Game Research\_tools\upload_batch.py"))) {
    $ub = Join-Path $RepoPath "research\Roblox Game Research\_tools\upload_batch.py"
    $mi = Join-Path $RepoPath "research\Roblox Game Research\_tools\media_intake.py"
    $intel = Join-Path $env:USERPROFILE "GitHub\studio-intel"
    if ($env:STUDIO_INTEL) { $intel = $env:STUDIO_INTEL }
    if (-not $CheckOnly) { $null = & $py @pyArgs $mi init 2>&1; Add-Result "Local media intake" "OK" "~\Roblox Media Intake (outside git, private)" }
    if (Test-Path (Join-Path $intel ".git")) { Add-Result "studio-intel clone" "OK" $intel }
    elseif (Confirm-Step "Clone the PRIVATE studio-intel repository into $intel (needs access from an admin)?") {
        $null = & $py @pyArgs $ub intel init 2>&1
        $remote = $null
        if (Test-Path (Join-Path $intel ".git")) { $remote = (& $git -C $intel remote get-url origin 2>$null) }
        if ($remote) { Add-Result "studio-intel clone" "FIXED" "cloned to $intel" }
        else { Add-Result "studio-intel clone" "WARN" "no access yet: created a local-only folder" "Ask an admin (username34577 or djacheta) to add you to Life-is-Roblox33/studio-intel (Write), accept the invitation, then rerun (intel init attaches the existing folder; local notes are kept)" }
    } else { Add-Result "studio-intel clone" "MISSING" "private research is not available on this PC" "Rerun with -Install (needs access to Life-is-Roblox33/studio-intel)" }
    $link = Join-Path $RepoPath "studio-intel"
    if (Test-Path $link) { Add-Result "Obsidian: studio-intel link" "OK" "private notes appear in the v2 vault graph (git-ignored)" }
    elseif ((Test-Path (Join-Path $intel ".git")) -and -not $CheckOnly) {
        $null = & $py @pyArgs $ub intel link 2>&1
        if (Test-Path $link) { Add-Result "Obsidian: studio-intel link" "FIXED" "junction $link -> $intel (git-ignored)" } else { Add-Result "Obsidian: studio-intel link" "FAIL" "could not create the junction" "python `"$ub`" intel link" }
    } else { Add-Result "Obsidian: studio-intel link" "WARN" "not linked" "python `"$ub`" intel link   (after the clone)" }
    # Hourly fast-forward of the private notes, so Obsidian shows the other developer's research between Claude
    # sessions (session start and end already sync). Pull only: it never commits, merges or overwrites local edits.
    $taskName = "Studio Intel pull (fast-forward only)"
    $task = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
    $pyw = Join-Path (Split-Path (& $py @pyArgs -c "import sys;print(sys.executable)")) "pythonw.exe"
    if ($task) { Add-Result "Private notes: hourly pull" "OK" "scheduled task '$taskName'" }
    elseif (-not (Test-Path (Join-Path $intel ".git"))) { Add-Result "Private notes: hourly pull" "WARN" "skipped: no studio-intel clone yet" "rerun after the clone" }
    elseif ((Test-Path $pyw) -and (Confirm-Step "Schedule an hourly fast-forward-only pull of the private studio-intel notes (your user, no admin)?")) {
        $null = schtasks /Create /SC HOURLY /TN $taskName /TR "`"$pyw`" `"$ub`" intel pull --trigger hourly" /F 2>&1
        if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) { Add-Result "Private notes: hourly pull" "FIXED" "scheduled task '$taskName'" }
        else { Add-Result "Private notes: hourly pull" "WARN" "could not create the scheduled task" "schtasks /Create /SC HOURLY /TN `"$taskName`" /TR `"pythonw upload_batch.py intel pull`"" }
    } else { Add-Result "Private notes: hourly pull" "WARN" "not scheduled" "rerun with -Install" }
}

# ------------------------------------------------------------------------------------------------ repo self-tests
if (-not $SkipTests -and $py -and (Test-Path (Join-Path $RepoPath "dev\studio\checks.py"))) {
    Push-Location $RepoPath
    try {
        $env:RESEARCH_HOOK = "readonly"
        $tests = [ordered]@{
            "studio checks" = @("dev/studio/checks.py", "all")
            "studio tool tests" = @("dev/studio/test_studio.py")
            "claim race test" = @("dev/studio/test_claim_race.py")
            "two-developer test" = @("dev/studio/test_collab.py")
            "read-only test" = @("dev/studio/test_readonly.py")
            "skills update test" = @("dev/studio/test_skills_update.py")
            "rbxtest self-test" = @("dev/rbxtest/test_rbxtest.py")
            "research hook self-test" = @("research/Roblox Game Research/_tools/test_research_index.py")
            "lint gate" = @("dev/lint/lint.py")
        }
        foreach ($t in $tests.Keys) {
            $args2 = $tests[$t]
            if ((Split-Path -Leaf $py) -eq "py.exe") { $args2 = @("-3") + $args2 }
            # ForEach-Object "$_": PowerShell 5.1 wraps native stderr lines as error records; keep plain text only.
            $lines = @(& $py @args2 2>&1 | ForEach-Object { "$_" })
            $code = $LASTEXITCODE
            $last = ""
            if ($lines.Count -gt 0) { $last = $lines[-1].Trim() }
            $failed = @($lines | Where-Object { $_ -match '^(FAIL|\[FAIL\])' } | Select-Object -First 3)
            if ($failed.Count -gt 0) { $last = "$last; " + (($failed | ForEach-Object { $_.Trim() }) -join "; ") }
            if ($code -eq 0) { Add-Result "Test: $t" "OK" $last }
            elseif ($code -eq 2 -and $t -eq "lint gate") { Add-Result "Test: $t" "WARN" "not run: a lint tool is missing ($last)" "rokit install" }
            else { Add-Result "Test: $t" "FAIL" $last "Run it yourself: python $($tests[$t] -join ' ')" }
        }
        $lune = Find-Exe "lune"
        foreach ($suite in (Get-ChildItem "games\*\tests\run.luau" -ErrorAction SilentlyContinue)) {
            $rel = (Resolve-Path -Relative $suite.FullName) -replace '\\', '/' -replace '^\./', ''
            if (-not $lune) { Add-Result "Test: lune $rel" "WARN" "not run: lune missing" "rokit install"; continue }
            $out = & $lune run $rel 2>&1 | Out-String
            $last = (($out.Trim() -split "`n") | Select-Object -Last 1).Trim()
            if ($LASTEXITCODE -eq 0) { Add-Result "Test: lune $rel" "OK" $last } else { Add-Result "Test: lune $rel" "FAIL" $last "" }
        }
        if ($gh -and $login) {
            $null = & $py dev/studio/studio.py tasks 2>&1
            if ($LASTEXITCODE -eq 0) { Add-Result "GitHub task board" "OK" "studio.py tasks can read issues as $login" }
            else { Add-Result "GitHub task board" "FAIL" "studio.py tasks failed" "Ask an admin (username34577 or djacheta) for repository access (Write role) for $login" }
        }
    } finally { Remove-Item Env:RESEARCH_HOOK -ErrorAction SilentlyContinue; Pop-Location }
}

# ------------------------------------------------------------------------------------------------ report
$counts = @{}
foreach ($r in $script:Results) { if ($counts.ContainsKey($r.Status)) { $counts[$r.Status]++ } else { $counts[$r.Status] = 1 } }
$summary = ($counts.GetEnumerator() | Sort-Object Name | ForEach-Object { "$($_.Name) $($_.Value)" }) -join ", "
Write-Host ""
Write-Host "Summary: $summary" -ForegroundColor White
if (Test-Path (Join-Path $RepoPath ".git")) {
    $outDir = Join-Path $RepoPath ".studio-local"
    New-Item -ItemType Directory -Force -Path $outDir | Out-Null
    $report = [ordered]@{
        schema = 1; generated = (Get-Date).ToString("s"); developer = $login; mode = $mode
        repo = $RepoSlug; summary = $summary; results = $script:Results
    }
    $report | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 (Join-Path $outDir "onboarding-report.json")
    # The .md is meant to be posted on a PUBLIC issue: strip personal and machine details. The .json stays local.
    $md = @("## Onboarding verification: $login ($((Get-Date).ToString('yyyy-MM-dd')))", "", "Mode: $mode. Summary: $summary",
            "", "Redacted for a public repository: local paths, Windows user and PC names, emails and the git author.", "",
            "| Status | Item | Detail |", "|---|---|---|")
    foreach ($r in $script:Results) {
        $detail = $r.Detail
        if ($r.Item -eq "Git author" -and $r.Status -eq "OK") { $detail = "set (name and email hidden)" }
        $md += "| $($r.Status) | $($r.Item) | $(Redact ($detail -replace '\|', '/')) |"
    }
    $text = $md -join "`n"
    $leaks = @()
    foreach ($secret in @($env:USERNAME, $env:COMPUTERNAME, $RepoPath)) { if ($secret -and $text.IndexOf($secret, [StringComparison]::OrdinalIgnoreCase) -ge 0) { $leaks += "a local name or path" } }
    if ($text -match '[\w.+-]+@[\w-]+\.[\w.]+') { $leaks += "an email address" }
    if ($leaks.Count -gt 0) { Write-Host "Report still contains $($leaks -join ', '): don't post it; report this as a bug." -ForegroundColor Red }
    $text | Set-Content -Encoding UTF8 (Join-Path $outDir "onboarding-report.md")
    Write-Host "Report: $outDir\onboarding-report.md (redacted: safe to post after you read it). Never post the .json."
}
$bad = @($script:Results | Where-Object { $_.Status -in @("FAIL", "MISSING") }).Count
if ($bad -gt 0) { Write-Host "$bad item(s) need attention: rerun with -Install, or follow the -> hints." -ForegroundColor Yellow; exit 1 }
Write-Host "All required items OK." -ForegroundColor Green
exit 0
