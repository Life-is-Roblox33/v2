---
title: Developer Onboarding
tags: [studio, onboarding, setup, windows]
---

# Developer onboarding (Windows)

One script sets up a developer PC and is safe to rerun: `setup/onboard.ps1`. It checks everything, repairs what's missing, asks before every install or download, never needs administrator rights (winget may show its own prompt, which you may refuse), and never touches uncommitted work.

## Before you start (an admin)

1. Give the new developer access to the repository with **their own GitHub account** (organization member or repo collaborator with the Write role). Never share a login or token.
2. Create an onboarding issue for them (`studio.py new "Onboard <login>" --area infra --type infra`).

## Run it (new developer)

In PowerShell (not as administrator):

```powershell
winget install --id Git.Git -e --source winget
git clone https://github.com/Life-is-Roblox33/v2.git "$HOME\GitHub\v2-vault"
cd "$HOME\GitHub\v2-vault"
powershell -ExecutionPolicy Bypass -File setup\onboard.ps1 -Install -ExpectedLogin <your-github-login>
```

(`-ExecutionPolicy Bypass` applies only to that one run and changes no system setting. Reopen PowerShell after Git installs so `git` is on PATH. Use exactly `~\GitHub\v2-vault`: the media tools, the plugin hook and the private `~\GitHub\studio-intel` clone expect it, and `Documents` is often inside OneDrive, which can corrupt a git clone.)

## One prompt for your Claude Code (new developer)

After the commands above, open Claude Code **in `~\GitHub\v2-vault`**, signed in with **your own** Claude account, and paste this once:

```text
I'm a developer in this studio (my GitHub login: <your-github-login>). Set this PC up so you work exactly like the
other developer's Claude (we are equal admins: studio/DECISIONS.md D-007), then prove it. Follow CLAUDE.md, studio/ONBOARDING.md and studio/MEDIA_LEARNING.md. Report only what
actually ran; mark anything simulated as simulated. Never ask for or store passwords, tokens or cookies: I sign in
myself in my browser.
1. /studio-start. Confirm `gh api user --jq .login` is my login and origin is Life-is-Roblox33/v2.
2. If onboarding says studio-intel has "no access yet": stop and tell me to accept the GitHub invitation to
   Life-is-Roblox33/studio-intel (an admin sends it), then continue.
3. Run /media-setup. It runs onboard.ps1 -Install: git guard hooks, V2_REPO, the LihFolk plugin from this clone
   (skills, commands, agents, hooks), Pillow, FFmpeg, STUDIO_DEVELOPER, the local media intake, the private
   studio-intel clone, the Obsidian link and the hourly fast-forward-only pull. Show me the report; fix every
   non-OK item it can.
4. Obsidian: open ~\GitHub\v2-vault as the vault (not a OneDrive copy). Keep Obsidian Git manual only in this clone
   (studio/OBSIDIAN_SYNC.md). Enable Settings > General > Advanced > Command line interface, wait until
   app.metadataCache.inProgressTaskCount is 0 (the first index takes ~10 min), then verify with the CLI that
   studio-intel notes appear in `files` and `search` and as backlinks of public notes.
5. Post .studio-local/onboarding-report.md on my onboarding issue (#4).
6. Tell me to restart Claude Code. After the restart, run the live tests in studio/MEDIA_LEARNING.md ("Live tests",
   rows 1 to 4 here, row 5 on my phone, row 6 with the other developer) and write
   studio/handoffs/<date>-<my-login>-media-setup.md.
```

From then on: attach Roblox screenshots or videos to any Claude Code session in this clone and they are researched, de-duplicated and filed as **private** studio intelligence without being asked. Findings reach the other developer through `studio-intel` (sync at every session start and end, plus an hourly pull); skills, instructions and public notes arrive through `main` (`/studio-start` merges it; the `post-merge` hook updates the plugin when its version rises).

What it does, in order:

| Step | Detail |
|---|---|
| Git, GitHub CLI | Installs with winget if missing; `gh auth login` with **your** account; `gh auth setup-git` |
| Repository | Clones if missing; fixes an old `username34577/v2` remote; reports (never touches) uncommitted work; checks your git author |
| Repo settings (this clone only) | `core.hooksPath dev/git-hooks` (guard hooks), `fetch.prune true`, `merge.conflictStyle diff3`; user env var `V2_REPO` |
| Python, Node.js, Claude Code | winget / npm (`@anthropic-ai/claude-code`); sign in to Claude with **your own** account |
| Rokit + pinned tools | Rokit from its GitHub release (SHA-256 verified), then `rokit install`: rojo, selene, stylua, luau-lsp, lune at the versions in `rokit.toml` |
| Luau compiler | `luau-compile` at the CI version into `tools\luau` (git-ignored, verified) |
| Roblox Studio | Studio installed; MCP server enabled (`mcp.bat`); `Roblox_Studio` registered in Claude Code; Rojo Studio plugin |
| Blender | Optional (modelling skills) |
| Skills | LihFolk plugin installed **from this clone** (all `skills/`, commands, agents, Luau check hook); external `roblox-vfx` skill (`studio/external-skills.json`) |
| Self-tests | Studio checks, guard hook tests, rbxtest self-test, research hook test, lint gate, Lune offline tests, reading the GitHub task board |
| Report | `.studio-local\onboarding-report.md` and `.json` (git-ignored; user-folder paths shown as `~`) |

Modes: no flag = check + repo settings, no installs · `-Install` = also offer installs · `-CheckOnly` = read-only, changes nothing · `-Yes` = don't ask (only if you've read what it installs) · `-SkipStudio`, `-SkipTests`.

## Verify and report back

Onboarding is done only when the report has no `FAIL`/`MISSING` for required items and the developer has posted it. Until then PROJECT_STATE says the developer is **not onboarded**. Post the report on the onboarding issue:

```powershell
gh api repos/Life-is-Roblox33/v2/issues/<issue>/comments -F "body=@.studio-local/onboarding-report.md"
```

Then in Studio (manual, can't be scripted): open a new Baseplate, `setup\start-rojo.ps1 -Game grow-a-monster`, Plugins → Rojo → Connect, and in Claude Code run `/rbx-test grow-a-monster`. Post the result (suite names and PASS/FAIL counts) on the issue too.

## After onboarding: daily use

```
/studio-start            (in Claude Code, at the start of every session)
/studio-end              (at the end)
python dev/studio/studio.py tasks
```

Rerun `setup\onboard.ps1` any time something seems broken: it only repairs what's missing.
