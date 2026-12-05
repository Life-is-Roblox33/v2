---
title: Obsidian Sync
tags: [studio, obsidian, git, sync]
---

# Obsidian Git sync: audit and strategy

## Audit (2026-12-01)

| Finding | Evidence |
|---|---|
| Obsidian opens the **repo root** as its vault (root `.obsidian/` is git-ignored, so its settings, including Obsidian Git's, live only on the owner's PC) | `.gitignore` line `/.obsidian/`; `LihFolk Vault V2/.obsidian/` is the published LihFolk look |
| Obsidian Git auto-commits **everything** changed in the repo every 10 minutes and pushes to the checked-out branch (`main`) | CLAUDE.md (old rule); commits titled `vault backup: ...` by username34577 |
| It has already pushed unfinished game code to `main` | `9a4f1c8 vault backup: 2026-11-19` changed 4 files in `games/grow-a-monster/src/` |
| Its auto-pull merges others' pushes into whatever branch is checked out, mid-task | Obsidian Git pulls the current branch's upstream |
| Phone access exists, but **how it syncs is not verified**: Obsidian Git on the phone (through GitHub) or OneDrive (the dev clone is inside OneDrive) | Check on the phone: Settings → Community plugins → is Obsidian Git enabled? |
| The dev clone is inside OneDrive | Path recorded in `reviews/` (2026-11-21); OneDrive syncing `.git` can corrupt it and create conflict copies |

With two developers and task branches, the risks are: notes sync pushes half-finished code to `main`; it auto-commits on top of a task branch; and its pulls or commits collide with a running Claude session.

## Strategy

**Phase 1: guard hooks (in place once `setup/onboard.ps1` runs; no change to Obsidian itself).**
`dev/git-hooks/pre-commit` refuses commits on `main` that touch anything outside the notes paths (`studio/ownership.json` → `knowledge_paths`: vault/research/learning markdown and images; never `_tools/`, scripts, Luau, or `studio/` (agents read it as instructions, so it goes through review)). `pre-push` refuses pushes to `main` containing non-notes files and all force pushes. Notes-only commits and pushes to `main` keep working, so desktop and phone sync are unchanged.
What you'll see: if code is dirty in the clone Obsidian syncs while it's on `main`, the 10-minute backup fails with a `studio-guard` message instead of pushing the code. Move that code to a task branch (`python dev/studio/studio.py branch <issue>`).
Hooks don't run on the phone (isomorphic-git), so the phone can still push anything; in practice the phone only edits notes. GitHub branch protection (D-004) is the server-side backstop.

**Phase 2 (recommended, either admin decides): give Obsidian its own clone.**

```powershell
powershell -ExecutionPolicy Bypass -File setup\obsidian-sync-clone.ps1            # dry run: prints every step
powershell -ExecutionPolicy Bypass -File setup\obsidian-sync-clone.ps1 -Apply     # does it
```

It clones the repo again into `%USERPROFILE%\Obsidian\v2-notes` (**outside OneDrive** on purpose), keeps it on `main`, installs the guard hooks there, and copies your root `.obsidian` folder (themes, plugins, Obsidian Git settings) into it. Then in Obsidian: **Open folder as vault → v2-notes**. Nothing is deleted or moved; the old vault stays in Obsidian's vault list until you remove it.
Result: Obsidian commits and pulls only in `v2-notes` (always `main`, notes only); Claude and you develop in the dev clone on task branches; they meet through GitHub. Notes edited in the dev clone are committed on the task branch like any other change.
Phone: unchanged **if** it uses Obsidian Git (it syncs `main` on GitHub). If the phone reads the vault through OneDrive instead, don't do phase 2 yet: tell Claude, and we'll plan the phone first (moving the vault would cut it off).
Impact: Obsidian now shows the `v2-notes` copy; game code there is read-only in practice (the hooks refuse code commits on `main`). Disk: one more ~65 MB clone.

**Phase 3 (if branch protection blocks direct pushes for non-admins):** djacheta's notes sync pushes to `vault-sync/djacheta`; CI ("Studio checks → notes-only") verifies a `vault-sync/*` PR touches only notes paths, and either developer merges it.

## What not to do

- Don't silently turn Obsidian Git off or change its interval: the phone and the owner rely on it.
- Don't point two Obsidian vaults at one clone, and don't run Obsidian Git in the clone a Claude session is editing.
- Never let auto-sync resolve merge conflicts in code; the hooks stop it reaching `main`, and conflicts in notes are fixed by hand.

## Owner PC configuration (2026-12-01, task #17)

- **One workspace:** Obsidian opens the dev clone `%USERPROFILE%\GitHub\v2-vault` (outside OneDrive). The two older clones in OneDrive stay as backups, still listed in Obsidian but not open.
- **Obsidian Git in the dev clone is manual only:** auto commit, push and pull intervals are 0, and pull on startup is off. Claude works on task branches in this clone and the repo is public, so nothing should commit or push behind its back. Notes edited in Obsidian are committed on the task branch like any other change (`/studio-end`). Shared updates arrive through `main`: approved PRs, pulled in by `/studio-start` (fetch + `git merge origin/main`). The guard hooks are active here and refuse source commits on `main`.
- The old clone's Obsidian Git (it used to commit and push every 10 minutes) has the same manual settings now (backup `data.json.pre-migration`), so it can't compete if that vault is ever reopened.
- Private media never sits in this clone: it goes to the local intake outside git (see the research hub, *Local media intake*).
- Phase 2 (a separate notes-only clone with automatic sync) is still available if hands-free sync is wanted again; don't run automatic sync in the dev clone.

## One vault for public, private and game knowledge (prepared 2026-12-02)

The v2 clone stays the only vault. Private knowledge joins it by a **git-ignored link**, not a second vault: `python "research/Roblox Game Research/_tools/upload_batch.py" intel link` makes `studio-intel/` (a Windows junction or a symlink) point at `~/GitHub/studio-intel`, the clone of the private repo `Life-is-Roblox33/studio-intel`. The session hook fast-forwards that clone at session start, and `intel sync` pushes it, so each developer's Obsidian shows the other's private notes after their next session. Obsidian indexes it in the same graph and search; git in v2 ignores it (`/studio-intel` in `.gitignore`), so nothing private can be committed to the public repo, and the private repo keeps its own history, branches and recovery. Suggested graph group: `path:studio-intel` (orange `#E67E22`, private studio intelligence), placed first. Private game repos can be linked the same way when wanted. Media-learning workflow: [MEDIA_LEARNING](MEDIA_LEARNING.md).

## Graph View colour groups (local setting; configured on the owner PC)

Graph View groups are stored in the vault's local `.obsidian/graph.json`, which is git-ignored and rewritten by Obsidian while it's open. Add them by hand in Obsidian: **Graph view → Settings (gear) → Groups → New group**, in this order (the first match wins):

| Order | Query | Colour | Meaning |
|---|---|---|---|
| 1 | `path:reviews` | pink `#E91E63` | Development reviews |
| 2 | `path:learning` | gold `#F1C40F` | Learning |
| 3 | `path:skills OR path:agents OR path:commands` | blue `#3498DB` | Claude skills |
| 4 | `path:research` | green `#2ECC71` | Research |
| 5 | `path:games` | red `#E74C3C` | Game development |
| 6 | `path:studio OR path:dev OR path:setup OR path:docs` | cyan `#00BCD4` | Studio infrastructure |
| 7 | `path:"LihFolk Vault V2"` | purple `#8E44AD` | Core knowledge |

No community plugin is needed. The LihFolk vault's own graph plugin (`LihFolk Vault V2/.obsidian/plugins/lihfolk-graph`) is separate and unchanged.

## Recommended Obsidian Git settings (sync clone)

Auto commit-and-sync interval 10 min (unchanged) · Pull on startup: on · Push on commit-and-sync: on · Commit message `vault backup: {{date}}` (unchanged) · "Disable push" off. All of these can stay as they are today; only the folder changes.
