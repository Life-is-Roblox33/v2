---
date: 2026-12-01
developer: username34577
task: collaboration infrastructure (no issue: Issues were disabled)
branch: claude/ecstatic-bohr-vtonxy
---

# Handoff 2026-12-01 · username34577 · collaboration infrastructure

## Task
Set up the two-developer studio (shared memory, task system, git workflow, guard hooks, onboarding, CI) on `claude/ecstatic-bohr-vtonxy`. No gameplay changes.

## Done
- `studio/` shared memory (state, decisions, ownership map, workflow, onboarding, Studio collaboration, asset, Obsidian and security policies, generated skill registry, handoffs).
- `dev/studio/` tools: `studio.py` (GitHub Issues tasks, claim/branch/conflicts/handoff/start/end), `checks.py` (docs, ownership, pins, secrets, file sizes, notes-only), tests; `dev/git-hooks/` guard hooks.
- `setup/onboard.ps1` (Windows onboarding), `start-rojo.ps1`, `obsidian-sync-clone.ps1` (opt-in), `github-protect-main.ps1` (owner, dry run by default); portable `Rojo Autostart.bat`.
- Research SessionStart hook: no more date-only rewrites; `RESEARCH_HOOK=readonly|off`.
- CLAUDE.md / AGENTS.md: multi-developer rules replace "commit to main". Lune pinned in rokit.toml. 28 labels created on GitHub.

## Verified
- Adversarial review: `reviews/2026-12-01-collaboration-infrastructure-adversarial-review.md` (13 findings fixed, verified-vs-untested table).
- Linux: checks all ok; test_studio 57/57, claim race 8/8, two-developer 16/16, read-only 15/15, research 38/38, rbxtest OK, vault checks pass.
- Clean Windows (CI): onboarding -CheckOnly and -Install -Yes (pinned tools, lint new 0, Lune 263 passed, all studio tests).
- Not verified: real GitHub issue claims (Issues disabled), Studio/MCP/sign-ins, two physical PCs.

## Not done / next
- Owner: enable Issues; decide D-004 (branch protection), D-005 (visibility), D-006 phase 2 (Obsidian clone); add djacheta to the repo.
- djacheta: run onboarding and post the report (studio/ONBOARDING.md).

## Watch out
- Guard hooks are active only after `setup/onboard.ps1` (or `git config core.hooksPath dev/git-hooks`) in each clone.
- `consistency.py` still rewrites its report with only a new date: restore it before committing.
