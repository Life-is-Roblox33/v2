---
title: Project State
tags: [studio, state]
---

# Project state

**Last updated:** 2026-12-02 by username34577's Claude (automatic media learning, both developers)

Keep this page short (CI fails above 150 lines). Facts only, each with where it was verified. Details go in game docs, DECISIONS or handoffs.

## Studio

| Item | State | Evidence |
|---|---|---|
| Repo | `Life-is-Roblox33/v2`, **public**, fork of `lihfolk-cy/v2-vault`. Old name `username34577/v2` redirects | GitHub API, 2026-12-01 |
| Developers | username34577 (owner); djacheta: Write access, **not onboarded yet** (issue #4) | GitHub collaborator permission API |
| Workflow | Task branches + PRs into `main`; GitHub Issues as task locks. Infrastructure merged (PR 3, merge d2071b1) | studio/WORKFLOW.md |
| Branch protection on main | **Not enabled**: cloud sessions can't write it; owner runs `setup/github-protect-main.ps1 -Apply -TaskBranches` (D-004) | API 403 from the cloud session |
| Issues | Enabled; task #5 claimed through `studio.py claim` (real GitHub) | issue #5 comments |
| CI | Vault checks, Game checks (compile + lint gate), Studio checks (docs, ownership, secrets, Lune, research hook tests, Windows onboarding dry run) | `.github/workflows/` |
| Milestone: two PCs as one studio | **Not demonstrated yet**: run studio/INTEGRATION_TEST.md after djacheta's onboarding | - |
| Validation | Adversarial review + verified/untested matrix | `reviews/2026-12-01-collaboration-infrastructure-adversarial-review.md` |
| Media intake | Private, outside git (`media_intake.py`); everything starts private, only `promote` publishes one public-safe image; phone import takes Roblox-named files only. Owner PC: no Roblox screenshots; 7 recordings (ffmpeg 9.0.2 installed) | test_media_intake 47/47 (task #17) |
| Automatic media learning | Attach screenshots or videos in a Claude Code session: the prompt hook flags and pre-scans them, `upload_batch.py` dedups (exact / similar / overlap / incomplete; video fingerprints via ffmpeg), records provenance and classification, stages non-public findings in the private repo `Life-is-Roblox33/studio-intel` (created 2026-12-02; `intel sync`, session-start fast-forward; djacheta's access pending), audits duplicate rows in CI; the session hook lists recent research by contributor. Guide: `studio/MEDIA_LEARNING.md`. Live Windows and Android runs still to do | test_media_learning 37/37, test_upload_batch 19/19 (simulated developers, real files/ffmpeg/git) |
| Workspaces (owner PC) | Single workspace `~/GitHub/v2-vault`: V2_REPO, LihFolk marketplace, Studio MCP (user scope, connected), guard hooks and Rojo 7.7.1 all verified there. Old OneDrive clones kept as backups (local-only files archived in `.studio-local/migration/`) | onboard.ps1: OK 27, FIXED 1; hook test (task #17) |
| Obsidian Git | Owner PC: Obsidian opens the dev clone; Obsidian Git there is **manual only** (no timed commit/push/pull); the old clone's auto-sync is turned off too. Guard hooks keep source off main | studio/OBSIDIAN_SYNC.md (task #17) |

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
