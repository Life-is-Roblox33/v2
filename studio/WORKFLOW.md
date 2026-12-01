---
title: Studio Workflow
tags: [studio, git, workflow]
---

# Git and task workflow (two developers, two Claude accounts)

Short version: **claim an issue → work on `task/<issue>-<slug>` → validate → push the branch → pull request → review → merge to `main`.** `main` is the stable integration branch and only receives source through reviewed PRs.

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
```

The assignee and status label on GitHub are the lock. Local files are never used as locks.

## Ownership and shared systems

`studio/ownership.json` maps every path to an area (CI fails if a tracked file has none). Areas marked `shared` (game `src/shared`, the test harness, infra, knowledge) are used by more than one system:

- Before changing a shared area, comment on your task and on the other developer's active task in that area, and wait for agreement on anything that changes an interface.
- `claim` refuses when the other developer is active in the same area; rerun with `--ack-conflict` only after you have agreed who changes what.
- Infra (`.github/`, `dev/`, `setup/`, `.claude/`, `hooks/`, `CLAUDE.md`, `AGENTS.md`, toolchain files) needs the owner's review (`.github/CODEOWNERS`).

## Git rules

1. **Fetch before work**: `git fetch origin --prune` (`studio.py start` does it).
2. **Check the working tree before switching or integrating**: `git status`. `studio.py branch/claim` refuse to switch with uncommitted changes. Never `git stash drop`, `git checkout -- .`, `git reset --hard` or `git clean` work you didn't create.
3. **One branch per task**, created from `origin/main`: `task/<issue>-<slug>`. Cloud Claude sessions may use their assigned `claude/*` branch.
4. **Stay current**: `git merge origin/main` into your task branch (no rebase of pushed branches).
5. **Conflicts**: resolve only the hunks whose intent is clear. If both sides changed the same logic, or it's another developer's area, stop and ask; never pick "ours/theirs" wholesale. Append-only logs (`learning/Lessons Log.md`, `studio/DECISIONS.md`, `research/.../Reference Log.md`) use git's `union` merge, so both sides' lines are kept.
6. **Never force-push**, never delete `main`, never rewrite pushed history. The `pre-push` guard refuses non-fast-forward pushes.
7. **Commit only what you reviewed**: `git add <paths>`. Don't commit date-only churn from generated reports.
8. **Validate before a PR**: `python dev/studio/checks.py all`, `python dev/lint/lint.py` (new 0), the game's Lune tests, the `/rbx-test` suites that apply. Report only checks that actually ran.
9. **Push**: routine task-branch pushes after validation need no extra approval.
10. **Pull request**: use the template; link the issue (`Closes #n`). Set the task to `status:review`.
11. **Human review required** before merge for architecture, security, destructive, permission, paid-service or publishing changes (`needs-owner-approval` label). Routine changes: the other developer reviews; the owner may merge.
12. **Attribution**: commits use your own git identity (`git config user.name/email`); Claude adds its `Co-Authored-By` trailer. Never commit as the other developer.

## Local guard hooks (installed by onboarding)

`git config core.hooksPath dev/git-hooks` (`setup/onboard.ps1` sets it):

| Hook | Refuses |
|---|---|
| `pre-commit` | Commits on `main`/`master` that touch anything outside the notes paths (`ownership.json` → `knowledge_paths`); staged secrets and credential files; place files and oversized binaries |
| `pre-push` | Force (non-fast-forward) pushes to any branch; deleting `main`; pushes to `main` containing non-notes files; pushed commits that add secrets |

Notes-only pushes to `main` stay allowed so the existing Obsidian Git sync and phone access keep working (see [OBSIDIAN_SYNC](OBSIDIAN_SYNC.md)). `STUDIO_GUARD=off` disables the hooks for one command: owner-approved emergencies only.

## GitHub-side enforcement

Branch protection is supported on this plan (public repo) but **not enabled yet**: it needs the owner's approval because it changes how notes reach `main` (DECISIONS D-004). When approved, the owner runs:

```powershell
powershell -ExecutionPolicy Bypass -File setup\github-protect-main.ps1          # shows the rules (dry run)
powershell -ExecutionPolicy Bypass -File setup\github-protect-main.ps1 -Apply   # applies them
```

It requires a PR with 1 approving review and the CI checks, blocks force pushes and deletion, and lets admins bypass (owner's notes sync) unless `-IncludeAdmins` is passed. Until then, the local hooks, CI and this procedure are the enforcement.

## CI (pull requests and pushes)

| Workflow | Checks |
|---|---|
| Vault checks | Index/TL;DR current, API names real, snippets compile, no contradicting numbers, search eval |
| Game checks | Every game script compiles, rbxtest self-test, lint gate (selene, luau-lsp, StyLua: no new findings) |
| Studio checks | Docs and links, skill registry, ownership coverage, tool pins, personal paths, secret scan, notes-only rule for `vault-sync/*`, research hook self-test, Lune offline tests, Windows onboarding dry run |
