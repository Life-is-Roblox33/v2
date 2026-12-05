---
title: Decisions
tags: [studio, decisions, adr]
---

# Decisions (architecture and game design)

Append-only. New entries at the **bottom** with the next number (merges stay clean: this file uses git's `union` merge). Status: **Proposed** (needs the owner), **Accepted**, **Superseded by D-n**. Game design decisions also get a row in `research/Roblox Game Research/Reference Log.md` naming the references used.

Format:

```
## D-NNN: title
- Date / by: YYYY-MM-DD, <github login> (+ Claude)
- Status: Proposed | Accepted | Superseded by D-n
- Context: why a decision was needed (1-3 lines)
- Decision: what we do
- Consequences: what it costs, what it changes, how to undo
- Evidence: links (issue, PR, test report, doc)
```

## D-001: Task branches and pull requests replace direct commits to main
- Date / by: 2026-12-01, username34577 (+ Claude)
- Status: Accepted (requested by the owner)
- Context: a second developer joins; `CLAUDE.md` told every agent to commit straight to `main`.
- Decision: `main` is the stable integration branch. Work happens on `task/<issue>-<slug>` branches, merged by pull request after checks. Routine task-branch commits and pushes need no extra approval once validation passes. No force pushes, no automatic resolution of ambiguous conflicts.
- Consequences: local guard hooks (`dev/git-hooks/`) refuse code commits/pushes to `main` and force pushes. Undo: `git config --unset core.hooksPath`.
- Evidence: studio/WORKFLOW.md

## D-002: Shared memory in `studio/`, reusing existing systems
- Date / by: 2026-12-01, username34577 (+ Claude)
- Status: Accepted
- Context: both Claude accounts need the same project memory without duplicating `learning/`, `reviews/`, research and the vault.
- Decision: `studio/` holds only what was missing (state, decisions, ownership, handoffs, workflow docs, generated skill registry); everything else stays where it was and is linked from `studio/README.md`.
- Consequences: `python dev/studio/checks.py all` keeps it consistent in CI.
- Evidence: studio/README.md

## D-003: GitHub Issues are the task system and the lock
- Date / by: 2026-12-01, username34577 (+ Claude)
- Status: Accepted; Issues enabled by the owner (2026-12-01); first real claim: #5
- Context: local files can't be a real-time lock between two PCs.
- Decision: one issue per task; assignee + `status:*` label = lock; `area:*` labels map to `studio/ownership.json`; `studio.py claim` refuses tasks held by someone else and warns on same-area work.
- Consequences: issues on a **public** repo are public (see D-005). Undo: disable Issues in repo settings (history stays).
- Evidence: .github/ISSUE_TEMPLATE/task.yml, dev/studio/studio.py

## D-004: Branch protection on main
- Date / by: 2026-12-01, username34577 (+ Claude)
- Status: **Proposed** (owner approval needed)
- Context: the workflow should be enforced on GitHub, not only by local hooks. But Obsidian Git pushes notes straight to `main` today; requiring PRs for everyone would break that sync.
- Decision (proposed): run `setup/github-protect-main.ps1` after D-006 is settled: require a PR, required checks, no force pushes, no deletion; admins may bypass so the owner's notes sync keeps working, or move notes sync to a branch first.
- Consequences: djacheta's phone/desktop notes sync must then go through a branch + PR.
- Evidence: studio/WORKFLOW.md, studio/OBSIDIAN_SYNC.md

## D-005: Repository visibility
- Date / by: 2026-12-01, username34577 (+ Claude)
- Status: **Proposed** (owner decision)
- Context: the repo is public and a fork of a public repo. Game source, design docs, issues, handoffs and research are readable by anyone. GitHub does not let a fork of a public repo be made private.
- Decision (proposed): keep the public LihFolk knowledge here; before commercial game code grows, move each commercial game into a new **private** repo in the organization (history can be carried over with `git subtree split`), or create a private non-fork copy of this repo. Nothing is changed until the owner decides.
- Consequences: see studio/PRIVATE_REPO_ARCHITECTURE.md (layout, plan, licensing), studio/SECURITY.md and studio/ASSET_POLICY.md.
- Evidence: GitHub API `fork: true, visibility: public` (2026-12-01)

## D-006: Separate the Obsidian notes sync from source development
- Date / by: 2026-12-01, username34577 (+ Claude)
- Status: Phase 1 Accepted (guard hooks); Phase 2 **Proposed** (owner approval: moves where Obsidian opens the vault)
- Context: the Obsidian vault root is the whole repo; Obsidian Git committed in-progress game code to `main` (commit 9a4f1c8, 2026-11-19).
- Decision: Phase 1, guard hooks: main accepts only notes-path commits; code waits on task branches. Phase 2: Obsidian opens a dedicated sync clone that stays on `main` (`setup/obsidian-sync-clone.ps1`), the code clone is used for development only.
- Consequences: studio/OBSIDIAN_SYNC.md
- Evidence: `git show --stat 9a4f1c8`

## D-007: Equal developer authority; auto-merge after validation
- Date / by: 2026-12-04, username34577 (+ Claude, run from username34577's account at their written instruction)
- Status: **Accepted**. Supersedes D-004 and the owner-approval rules in CLAUDE.md, studio/WORKFLOW.md (old rule 11), studio/SECURITY.md, studio/ownership.json, .github/CODEOWNERS and the `needs-owner-approval` label.
- Context: username34577 authorized djacheta as an equal studio administrator across the Life-is-Roblox33 organization. Both developers and both Claude accounts have equal authority and no longer need each other's approval for development or infrastructure changes.
- Decision:
  - Both developers are `admin` in `studio/ownership.json` with every approval category; either may commit, push, merge their own PR, change infra/CI/hooks/skills, manage repositories, develop games, install tools and expand the vault.
  - Merging: after validation (WORKFLOW rule 8) the author merges with `gh pr merge <n> --auto --merge`. Repo auto-merge is on. Required CI checks are added with `github-protect-main.ps1 -Apply -RequireChecks` once GitHub Actions runs on v2 again (disabled as of 2026-12-04).
  - `needs-owner-approval` becomes `high-impact`: a visibility label with a review packet, not a gate. CODEOWNERS lists both admins, for review routing only.
  - Kept: task claims and `--ack-conflict`, heads-up on shared areas, validation, secret scanning, public/private separation (studio-intel), and a human yes from the developer running the session for paid services, production publishing, repo deletion/visibility and deleting shared data.
  - GitHub enforcement (applied 2026-12-04): rulesets `main: no force push or deletion` and `task branches: no force push`, no bypass actors, so admins are bound too.
- Consequences: the same policy applies to every org repo. studio-intel follows v2's CLAUDE.md; rulesets there need GitHub Team (private repo on the Free plan). New repos inherit it through `dev/studio/new_game_repo.py` (admins in ownership.json, both admins in CODEOWNERS).
- Evidence: issue #27; rulesets 28806538 and 28806539 (`gh api repos/Life-is-Roblox33/v2/rulesets`); `allow_auto_merge: true`.
