---
title: Project State
tags: [studio, state]
---

# Project state

**Last updated:** 2026-12-01 by username34577's Claude (task #17, media intake + workspace audit)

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
| Media intake | Private, outside git (`media_intake.py`); everything starts private, only `promote` publishes one public-safe image. Owner PC: no Roblox screenshots found; 7 recordings wait for ffmpeg | test_media_intake 37/37 (task #17) |
| Chat screenshot research | Attach screenshots in a Claude chat, `/research-screenshots` (`upload_batch.py` on top of `media_intake.py`): exact / similar / in-batch by hash, same-subject by looking; only fingerprints and findings are committed. First batch: `research/TikTok Notes/screenshots-2026-12-01.md` | test_upload_batch 17/17 (needs PR #18 first) |
| Workspaces (owner PC) | New clone `~/GitHub/v2-vault`. V2_REPO, LihFolk marketplace and Studio MCP still point at the old OneDrive clone, and the guard hooks are off in the new clone (owner approval pending) | task #17 audit |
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
