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
- `python dev/studio/checks.py all`: all ok. `dev/studio/test_studio.py`: 53/53 (real commits/pushes against a temp origin). Research hook test 38/38. rbxtest self-test OK. Vault checks (index, API names, consistency, eval) pass. `claude plugin validate .` passes (1 old warning).
- Not run here: lint gate and Luau compile (tool downloads blocked in the cloud session), PowerShell scripts (no PowerShell here): CI `Studio checks → windows-onboarding` runs them on Windows.

## Not done / next
- Owner: enable Issues; decide D-004 (branch protection), D-005 (visibility), D-006 phase 2 (Obsidian clone); add djacheta to the repo.
- djacheta: run onboarding and post the report (studio/ONBOARDING.md).

## Watch out
- Guard hooks are active only after `setup/onboard.ps1` (or `git config core.hooksPath dev/git-hooks`) in each clone.
- `consistency.py` still rewrites its report with only a new date: restore it before committing.
