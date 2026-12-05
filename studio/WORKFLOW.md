---
title: Studio Workflow
tags: [studio, git, workflow]
---

# Git and task workflow (two developers, two Claude accounts)

Short version: **claim an issue → work on `task/<issue>-<slug>` → validate → push the branch → pull request → merge to `main` (auto-merge once validation passes).** `main` is the stable integration branch and only receives source through PRs.

**Authority (D-007, 2026-12-04):** `username34577` and `djacheta` are equal studio administrators. Either developer, and either one's Claude account, may independently commit, push, merge, change infrastructure, CI, hooks and skills, manage repositories, develop games, install tools and expand the knowledge vault. No change needs the other developer's approval. What stays: task claims, conflict checks, validation, secret scanning, public/private separation, and the no-force-push, no-history-rewrite, no-deletion, no-overwrite rules below.

## Tasks (GitHub Issues)

| Field | Where it lives |
|---|---|
| Unique id | Issue number (`#12`) |
| Assigned developer | Issue assignee (set by `studio.py claim`) |
| Status | One `status:*` label: `ready`, `in-progress`, `blocked`, `review`; closed = done |
| Priority | `priority:P0`..`P3` |
| Affected systems | `area:*` labels (from `studio/ownership.json`) + "Files and systems" section |
| Dependencies | "Dependencies" section with `#numbers` (claim warns while they are open) |
| Acceptance criteria | Checklist in the issue |
| Branch | `task/<issue>-<slug>`, written into the claim comment |
| Testing requirements | Checklist in the issue form |

Commands (both developers, any machine with `gh` signed in to **their own** account):

```
python dev/studio/studio.py tasks                     # the board
python dev/studio/studio.py new "Add egg shop UI" --area game-grow-a-monster --priority P2
python dev/studio/studio.py claim 12                  # refuses if someone else holds it or works in the same area
python dev/studio/studio.py conflicts                 # your changed files vs others' active tasks and open PRs
python dev/studio/studio.py status 12 review --note "PR #34"
python dev/studio/studio.py release 12                # give it back (either admin: release 12 --for <login> for an abandoned task)
```

The lock lives on GitHub, never in local files. **How a claim works** (race-safe, tested by `dev/studio/test_claim_race.py`): `claim` checks the assignee, then posts a claim comment carrying a hidden `studio-claim:<login>` marker and reads the comments back. The earliest live marker (comment ids only grow) wins. The loser deletes its own marker and is refused before it assigns or labels anything. Only markers posted by a studio developer for themselves count (anyone can comment on a public repo); `release` posts a `studio-release` marker. With the old assign-only approach, 40/40 forced simultaneous claims ended with two holders; with tickets, 40/40 ended with exactly one.

Lag: GitHub's lists really do lag a few seconds behind writes (observed 2026-12-01: an immediate rerun of `drill setup` duplicated four issues). So `claim` looks again ~4 s after assigning (`STUDIO_CLAIM_CONFIRM_S`); if another ticket is first, it undoes itself. Tested with stale first reads: without the second look 40/40 races left two holders; with it, 40/40 left one. A lag longer than the confirmation delay could still slip through; it would show as two claim comments, and `start` lists the task under both developers.

## Ownership and shared systems

`studio/ownership.json` maps every path to an area (CI fails if a tracked file has none). Areas marked `shared` (game `src/shared`, the test harness, infra, knowledge) are used by more than one system:

- Before changing a shared area, comment on your task and on the other developer's active task in that area (a heads-up so work doesn't collide; no approval needed). If they are mid-change on the same interface, sequence the work instead of editing over it.
- `claim` refuses when the other developer is active in the same area; rerun with `--ack-conflict` once you have said on both tasks who changes what. This is a concurrency control, not an approval.
- Infra (`.github/`, `dev/`, `setup/`, `.claude/`, `hooks/`, `CLAUDE.md`, `AGENTS.md`, toolchain files) can be changed by either developer. `.github/CODEOWNERS` lists both, so GitHub requests a review from the other one for visibility; it never blocks a merge.

## Git rules

1. **Fetch before work**: `git fetch origin --prune` (`studio.py start` does it).
2. **Check the working tree before switching or integrating**: `git status`. `studio.py branch/claim` refuse to switch with uncommitted changes. Never `git stash drop`, `git checkout -- .`, `git reset --hard` or `git clean` work you didn't create.
3. **One branch per task**, created from `origin/main`: `task/<issue>-<slug>`. Cloud Claude sessions may use their assigned `claude/*` branch.
4. **Stay current**: `git merge origin/main` into your task branch (no rebase of pushed branches).
5. **Conflicts**: resolve only the hunks whose intent is clear. If both sides changed the same logic, or it's another developer's area, stop and ask; never pick "ours/theirs" wholesale. Append-only logs (`learning/Lessons Log.md`, `studio/DECISIONS.md`, `research/.../Reference Log.md`) use git's `union` merge, so both sides' lines are kept.
6. **Never force-push**, never delete `main`, never rewrite pushed history. The `pre-push` guard refuses non-fast-forward pushes.
7. **Commit only what you reviewed**: `git add <paths>`. Don't commit date-only churn from generated reports.
8. **Validate before a PR**: `python dev/studio/checks.py all`, `python dev/lint/lint.py` (new 0), the game's Lune tests, the `/rbx-test` suites that apply. Report only checks that actually ran.
9. **Push**: task-branch pushes after validation need no approval.
10. **Pull request**: use the template; link the issue (`Closes #n`). Set the task to `status:review`. Write in the PR which checks ran and their results.
11. **Merge without waiting for the other developer**: after validation passes, the author merges their own PR: `gh pr merge <n> --auto --merge` (merge commits, never squash or rebase shared history). When required CI checks are configured, auto-merge waits for them; when they aren't, the command merges at once, so run the validation in rule 8 first. Label architecture, security-control, destructive, permission, paid-service or publishing changes `high-impact` and attach a review packet (`dev/review/make_review.py`): visibility for the other developer, not a gate. The other developer may review after the merge and fix forward through a new PR.
12. **Attribution**: commits use your own git identity (`git config user.name/email`); Claude adds its `Co-Authored-By` trailer. Never commit as the other developer.
13. **Human in the loop for irreversible actions**: paid services, Roblox production publishing, repository deletion or visibility changes, and deleting branches or data the other developer uses need a yes from the human developer running the session (either developer; not both).

## Skills stay in sync automatically

Skills, commands, agents and the Luau hook come from the LihFolk plugin, installed from your own clone and **cached per version**. Rules:
- A PR that changes `skills/`, `agents/`, `commands/` or `hooks/` bumps `.claude-plugin/plugin.json` (CI `plugin-version` fails otherwise).
- After `git pull`, the `post-merge` hook runs `studio.py skills-update`, which updates the installed plugin when the version went up (only if it was installed from this clone). `studio.py start` does the same check. Restart Claude Code to load the new skills.
- Manual fallback: `python dev/studio/studio.py skills-update`.
Verified end to end with the real Claude CLI: `dev/studio/test_skills_update.py`.

## Local guard hooks (installed by onboarding)

`git config core.hooksPath dev/git-hooks` (`setup/onboard.ps1` sets it):

| Hook | Refuses |
|---|---|
| `pre-commit` | Commits on `main`/`master` that touch anything outside the notes paths (`ownership.json` → `knowledge_paths`); staged secrets and credential files; place files and oversized binaries |
| `post-merge` | Nothing: after a pull that changed the plugin version it updates your installed skills |
| `pre-push` | Force (non-fast-forward) pushes to any branch; deleting `main`; pushes to `main` containing non-notes files; pushed commits that add secrets |

Notes-only pushes to `main` stay allowed so the existing Obsidian Git sync and phone access keep working (see [OBSIDIAN_SYNC](OBSIDIAN_SYNC.md)). `STUDIO_GUARD=off` disables the hooks for one command: emergencies only, with the session's human developer's OK, and never to force-push or delete.

## GitHub-side enforcement

Rulesets on `Life-is-Roblox33/v2`, applied 2026-12-04 by `setup/github-protect-main.ps1 -Apply -Yes` (D-004 superseded by D-007). They bind everyone, admins included, and need no review from anyone:

| Ruleset | Branches | Blocks |
|---|---|---|
| `main: no force push or deletion` | default branch | force (non-fast-forward) pushes, deleting `main` |
| `task branches: no force push` | `task/**` | force pushes over a developer's task branch |

Notes-only Obsidian pushes to `main` still work (they are fast-forward). Auto-merge is enabled on the repo (`gh pr merge --auto --merge`).

**Required CI checks are not configured yet**, because GitHub Actions is disabled on v2 (checked 2026-12-04: workflow dispatch returns "Actions has been disabled for this repository", and nothing has run since 2026-12-02). Until it is back, validation is local (rule 8) and auto-merge merges immediately. Once Actions runs again, either admin runs:

```powershell
powershell -ExecutionPolicy Bypass -File setup\github-protect-main.ps1                          # dry run: current state and planned rules
powershell -ExecutionPolicy Bypass -File setup\github-protect-main.ps1 -Apply -RequireChecks    # adds the always-on CI checks as required
```

Then auto-merge waits for CI. The required checks allow admin bypass so the notes sync can keep pushing to `main`.

## What the local guards can't stop (verified gaps)

| Gap | Why | What closes it |
|---|---|---|
| `git push --force --no-verify` over another developer's branch | Local hooks are skippable by design | Closed on GitHub for `main` and `task/**` by the rulesets above. Other branch names (`claude/*`, forks) are still only covered by the local hooks |
| Obsidian Git on a phone pushing source to `main` | Mobile git runs no hooks | Rulesets stop force pushes and deletion only; keep phone sync notes-only (OBSIDIAN_SYNC) |
| A clone where onboarding never ran | Hooks are per clone (`core.hooksPath`) | The SessionStart hook warns that the guards are off |
| Work that's only local on the other PC | Nobody can see it | Push the task branch early; `conflicts` scans pushed `origin/task/*` branches |

## CI (pull requests and pushes)

| Workflow | Checks |
|---|---|
| Vault checks | Index/TL;DR current, API names real, snippets compile, no contradicting numbers, search eval |
| Game checks | Every game script compiles, rbxtest self-test, lint gate (selene, luau-lsp, StyLua: no new findings) |
| Studio checks | Docs and links, skill registry, ownership coverage, tool pins, personal paths, secret scan, notes-only rule for `vault-sync/*`, research hook self-test, Lune offline tests, Windows onboarding dry run |
