---
title: Project State
tags: [studio, state]
---

# Project state

**Last updated:** 2026-12-01 by username34577's Claude (collaboration infrastructure, branch `claude/ecstatic-bohr-vtonxy`)

Keep this page short (CI fails above 150 lines). Facts only, each with where it was verified. Details go in game docs, DECISIONS or handoffs.

## Studio

| Item | State | Evidence |
|---|---|---|
| Repo | `Life-is-Roblox33/v2`, **public**, fork of `lihfolk-cy/v2-vault`. Old name `username34577/v2` redirects | GitHub API, 2026-12-01 |
| Developers | username34577 (owner); djacheta: **not onboarded yet** (no verification report) | studio/ONBOARDING.md |
| Workflow | Task branches + PRs into `main`; GitHub Issues as task locks | studio/WORKFLOW.md |
| Branch protection on main | **Not enabled** (waiting for owner approval; see DECISIONS D-004) | `GET .../branches/main/protection` → 404 |
| Issues | **Disabled**: owner must enable (Settings → General → Features → Issues); task labels already created (28) | `has_issues: false`; settings writes blocked for cloud sessions |
| CI | Vault checks, Game checks (compile + lint gate), Studio checks (docs, ownership, secrets, Lune, research hook tests, Windows onboarding dry run) | `.github/workflows/` |
| Milestone: two PCs as one studio | **Not demonstrated yet**: run studio/INTEGRATION_TEST.md after djacheta's onboarding | - |
| Validation | Adversarial review + verified/untested matrix | `reviews/2026-12-01-collaboration-infrastructure-adversarial-review.md` |
| Obsidian Git | Vault root = whole repo; auto-commits every 10 min to the checked-out branch. Guard hooks now keep source off main; separate sync clone waits for approval | studio/OBSIDIAN_SYNC.md |

## Games

| Game | Version | State | Docs |
|---|---|---|---|
| Grow a Monster | v0.5 | Studio-verified suites smoke/loop/stealth/multi (2026-11-21); 263 offline checks passed | `games/grow-a-monster/TESTING-v0.5.md` |
| VFX Lab | - | Studio local 30/30, replication 6/6 (2026-11-19) | `games/vfx-lab/README.md` |
| Snatch the Sun | design only | No code | `games/snatch-the-sun/DESIGN.md` |

## Open decisions for the owner

See [DECISIONS](DECISIONS.md) entries marked **Proposed**: repo visibility, branch protection, Obsidian sync clone, adding djacheta, GitHub secret scanning.

## Known issues

Live list: GitHub Issues with label `type:bug`. Lint baseline: 68 known findings (`dev/lint/baseline.json`).
