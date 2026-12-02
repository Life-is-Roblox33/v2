---
title: Developer Onboarding
tags: [studio, onboarding, setup, windows]
---

# Developer onboarding (Windows)

One script sets up a developer PC and is safe to rerun: `setup/onboard.ps1`. It checks everything, repairs what's missing, asks before every install or download, never needs administrator rights (winget may show its own prompt, which you may refuse), and never touches uncommitted work.

## Before you start (owner)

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
I'm a developer in this studio (my GitHub login: <your-github-login>). Set up this PC so you work exactly like the
owner's Claude, then prove it. Follow CLAUDE.md, studio/ONBOARDING.md and studio/MEDIA_LEARNING.md; report only what
actually ran, and never ask for or store passwords, tokens or cookies (I sign in myself in my browser).
1. /studio-start. Confirm `gh api user --jq .login` is my login and origin is Life-is-Roblox33/v2.
2. Run /media-setup (onboard.ps1 -Install: git hooks, V2_REPO, LihFolk plugin from this clone, Pillow, FFmpeg,
   STUDIO_DEVELOPER, local media intake, private studio-intel clone, Obsidian link). Accept the GitHub invitation to
   Life-is-Roblox33/studio-intel first if onboarding says "no access yet" (the owner sends it).
3. Install the hourly private-notes pull (fast-forward only) the same way as the owner's PC:
   schtasks task "Studio Intel pull (fast-forward only)" running `upload_batch.py intel pull` with pythonw.
4. Obsidian: open ~\GitHub\v2-vault as the vault (not a OneDrive copy). Keep Obsidian Git manual only in this clone
   (studio/OBSIDIAN_SYNC.md). Verify with the Obsidian CLI (Settings > General > Advanced > Command line interface)
   that studio-intel notes appear in `files`, `search` and in app.metadataCache.resolvedLinks.
5. Post .studio-local/onboarding-report.md on my onboarding issue (#4).
6. Live test: I will drag one Roblox screenshot into this chat with no words. Run the media research workflow
   (skill game-research section D) and answer in the 6-line format; then I drag it again: expect Duplicates: 1.
7. Restart Claude Code once at the end so the plugin and STUDIO_DEVELOPER load; write the handoff.
```

From then on: attach Roblox screenshots or videos to any Claude Code session in this clone and they are researched, de-duplicated and filed without being asked; your private findings reach the owner's PC (and theirs reach yours) through `studio-intel` at every session start and end and hourly in between.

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
