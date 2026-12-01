---
title: Collaboration infrastructure, adversarial review (PR 3)
tags: [review, studio, security, collaboration]
---

# Collaboration infrastructure: adversarial review before merging PR 3

Date: 2026-12-01 · Reviewer: Claude (username34577's session) · Scope: everything PR 3 adds (`studio/`, `dev/studio/`, `dev/git-hooks/`, `setup/`, workflows, CLAUDE.md/AGENTS.md, research hook change). No gameplay code changed.

**Owner decision:** pending (do not merge until the owner approves).

## Findings (found by attacking the design, then fixed and tested)

| # | Finding | Severity | Fix | Evidence |
|---|---|---|---|---|
| 1 | **Simultaneous claims both win.** "Check assignee, then assign" with GitHub allowing several assignees | High | Claim tickets: marked comment, read back, earliest live marker from a studio developer wins; loser deletes its marker | Old code: 40/40 forced races ended with two holders. New: `test_claim_race.py` 8/8, 40/40 one holder |
| 2 | **Forged claim markers.** Anyone can comment on a public repo | Medium | Markers count only from a listed developer, for themselves (owner may release for others) | `test_claim_race.py` "markers from non-developers ... ignored" |
| 3 | **Rename loophole.** `git mv games/x.luau learning/x.md` on main passed as notes-only, deleting game code | High | Path policies diff with `--no-renames` | Reproduced (commit exit 0); now refused (`test_studio.py` 57/57) |
| 4 | **Agent-instruction files via auto-sync.** `studio/PROJECT_STATE.md`, `DECISIONS.md` were notes paths, so an unreviewed push could steer both Claudes | Medium | Removed from the notes allowlist; `studio/` only through PRs | `test_collab.py` "agent-instruction files (studio/) can't be auto-synced" |
| 5 | **Skill changes don't reach the other developer.** Installed plugin is cached per version; `claude plugin update` says "already latest" without a bump | High (silent drift) | CI `checks.py plugin-version` on PRs; `studio.py start` warns when installed < repo; plugin 2.5.1 | Isolated-config test: cache 2.5.0 kept old file; 2.5.1 got the change |
| 6 | **External skill licence dropped.** rxz `LICENSE.txt` is at the repo root, outside the copied skill folder | Licensing | Onboarding copies `license_files`, pins commit `b2a2a1d` | Windows install job: skill installed at b2a2a1d, licence file present |
| 7 | **Unpinned third-party code.** External skill cloned from HEAD | Medium | Pinned ref in `studio/external-skills.json`, checked after checkout | Same job |
| 8 | **`-Yes` would accept unverified binaries.** | Medium | Unverified downloads need an interactive yes, never `-Yes`/`-NonInteractive` | Code review (no digest-less asset hit in CI) |
| 9 | **Read-only checks wrote files.** `consistency.py` rewrote its report daily (date only); research hook rewrote 6 files daily | Medium (churn, conflicts) | Compare ignoring the date | `test_readonly.py` 15/15 with committed dates older than today |
| 10 | **Invisible work in progress.** Conflict check missed pushed branches without a PR | Low | `conflicts` scans `origin/task/*` | `test_collab.py` "pushed branch touching my files is reported" |
| 11 | **Clones without guards.** Hooks are per clone | Low | SessionStart warns when `core.hooksPath` isn't set | Manual run: warning shown after unsetting |
| 12 | `onboard.ps1` stderr on PowerShell 5.1, read-only git objects on Windows, `gh auth login` hanging non-interactive | Bugs | Fixed | Windows CI jobs green |
| 13 | Existing CI downloads fail on GitHub CDN hiccups (HTTP 618, error page unzipped) | CI flake | `curl -f --retry 4 --retry-all-errors` | Re-run of the same job passed |

## Verified gaps that remain (documented in studio/WORKFLOW.md)

- `git push --force --no-verify` over another developer's branch works locally (`test_collab.py` KNOWN GAP). Only GitHub protection stops it: `setup/github-protect-main.ps1 -Apply -TaskBranches` (owner approval).
- Phone Obsidian Git runs no hooks. Branch protection on main is the backstop.
- Claim tickets assume GitHub's comment list is read-after-write consistent; a stale read shows up as two claim comments (visible, not silent).
- Merges done in GitHub's UI may not apply the `union` driver for the logs; resolve such conflicts locally with `git merge origin/main`.

## Verified vs untested

| Area | Verified (how) | Not verified (why) |
|---|---|---|
| Guard hooks | Real git in temp repos: code on main refused, notes allowed, force push / delete main / secrets / place files / renames refused (`test_studio.py` 57/57, Linux; 53/53 on Windows before the last 4 tests were added) | Inside Obsidian's own git process on Windows (no desktop); phone (no hooks by design) |
| Two developers | `test_collab.py` 16/16: rejected overwrites, conflicts stop for a human, union log merge, dirty-tree switch refused, Obsidian-style commit blocked | Two physical PCs |
| Task claims | Fake GitHub, threads, worst interleaving (`test_claim_race.py`) | Real GitHub Issues: **Issues are disabled on the repo** |
| GitHub reads | `studio.py start/tasks/conflicts` against the real repo (empty board); 28 labels created and idempotent | Creating, claiming, releasing real issues |
| Read-only sessions | `test_readonly.py` 15/15: every hook in settings.json, plugin hook, checks, vault tools | Claude Code itself invoking the hooks (commands run exactly as configured) |
| Onboarding | Clean `windows-latest`: `-CheckOnly` (no tracked changes) and `-Install -Yes`: Rokit (digest-verified), rojo/selene/stylua/luau-lsp/lune at pinned versions, Luau 0.744, Claude Code, plugin from clone, external skill with licence, lint gate new 0, Lune 263 passed, all studio tests; rerun installs nothing | `gh auth login`, Claude sign-in, Roblox Studio, MCP registration, Rojo Studio plugin, Blender, a real user profile with OneDrive Documents |
| Skills/instructions | Plugin from this clone in an empty config: 89 skills, 3 agents, 1 hook; project commands `/studio-start` `/studio-end` load (seen in this session); update needs a version bump (verified) | CLAUDE.md content in a *new* session on djacheta's PC |
| Studio tests | Unchanged `/rbx-test` tooling; rbxtest self-test passes | Studio runs (no Studio in cloud) |
| Branch protection script | Parses in PowerShell 5.1 | Applying it (owner approval; settings writes blocked for cloud sessions) |
| Obsidian sync clone script | Dry run changes nothing (Windows CI) | `-Apply` (owner approval) |

## Security, portability, licensing of the new scripts

- No secrets read or stored; GitHub auth via each developer's `gh`. `fetch_release.py` sends a token only to api.github.com. Workflows have `contents: read`.
- Downloads: GitHub release assets verified against GitHub's SHA-256 digest; winget/npm verify their own packages; external skill pinned by commit.
- No admin rights; `-ExecutionPolicy Bypass` applies to one process only; every install asks unless `-Yes`.
- Portability: ASCII-only `.ps1`, Windows PowerShell 5.1 and pwsh; hooks are POSIX sh (Git for Windows); Python stdlib only; no personal paths (CI `personal-paths`).
- Licensing: new scripts are original work (no licence file covers `dev/studio`, `setup/`, `studio/` yet: owner decision). Third-party tools are downloaded, not redistributed (Rojo/Rokit/Lune MPL-2.0, Luau MIT). rxz licence kept with the copy. LihFolk CC BY 4.0 unchanged.
