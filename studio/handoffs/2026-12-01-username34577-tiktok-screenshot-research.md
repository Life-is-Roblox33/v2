---
date: 2026-12-01
developer: username34577
task: research (no issue) · TikTok screenshot batch + chat screenshot workflow
branch: claude/roblox-screenshots-research-lvfw0j
---

# Handoff 2026-12-01 · username34577 · TikTok screenshot research

## Task
Part 1: analyse 19 phone screenshots of Roblox-dev TikTok posts and merge the findings into the shared knowledge base. Part 2: make "attach screenshots in a Claude chat" a permanent research workflow on top of PR #18's local media intake. Cloud session; no game development; no images committed.

## Merge order
**PR #18 (issue #17) first, then this PR.** This branch merges `task/17-…` because `upload_batch.py` imports `media_intake.py`. No file is changed by both PRs. If #18 changes before merging, merge `origin/task/17-…` into this branch again and rerun the tests.

## Done
- `research/Roblox Game Research/_tools/upload_batch.py` (new): `scan` (exact / similar / in-batch / new against every fingerprint cited in notes, the repo media registry and the local intake), `scaffold` (adds rows only for unseen fingerprints, so it is idempotent), `subjects` (earlier rows per creator, for same-subject review), `pending` (PC: cited screenshots missing from the local intake, plus `mark` commands). It reuses `media_intake` hashing; there is no second implementation.
- `test_upload_batch.py` (new, 17 checks); CI step added, and Pillow installed in CI so perceptual tests run instead of SKIP.
- `_templates/Screenshot Batch.md`; `.claude/commands/research-screenshots.md`; `skills/game-research` section D; hub and `_inbox/README.md` (inbox = public media only); `CLAUDE.md` one line; `PROJECT_STATE.md` row.
- `research/TikTok Notes/_tools/tiktok_index.py`: lists screenshot fingerprints; `--has <image|sha256>` delegates to `upload_batch.py`.
- Notes: `screenshots-2026-12-01.md` (rows, same-subject relations, *Actionable knowledge* with verification status), `creator-jodietess.md`, TikTok hub entry, two small labelled vault field notes.

## Verified
- Duplicate methods measured on this batch against ~1,500 repo images. dHash: same-scene pairs 27 bits, unrelated median 28, so it cannot see same subject from another view. Colour histogram: 0.98 for the same scene, but up to 0.94 for unrelated Blender shots. Tile dHash: 0. ORB keypoints (OpenCV, scratch install only): matched the watermark and viewport, with an unrelated pair tying the real one. No dependency added; same-subject is judged by looking and recorded as `same-subject:<sha>`.
- Re-uploading the same 19 images: `scan` → 19 exact, 0 new (nothing to write).
- Tests and checks: see the PR description for the exact results of this run.

## Not done / next (local Claude Code session on the PC)
1. After both PRs merge: save the 19 originals from the chat or phone into `~/Roblox Media Intake/TikTok References/2026-12-01 batch/` (not `_inbox/`: it publishes).
2. `python "research/Roblox Game Research/_tools/media_intake.py" scan`, then `python "research/Roblox Game Research/_tools/upload_batch.py" pending`. It lists anything still missing and prints the `mark … --analysis full` commands; keep the class `private`. Screenshot 01 includes personal phone UI.
3. Owner decisions: the proposal to add "no real logos or trademarked designs" to the `roblox-asset-import` audit step (in the batch note's *Actionable knowledge*); post URLs for the three creators, if wanted.

## Watch out
- Plugin bumped to 2.5.2 (skill `game-research` changed). After merge, both developers run `claude plugin update lihfolk@lihfolk` (or `studio.py start`, which warns when the installed plugin is older) so their Claude gets skill section D (`/research-screenshots` itself comes with the repo checkout).
- Shared areas touched: `research/**`, `LihFolk Vault V2/**` (two labelled lines), `skills/game-research`, and infra (`CLAUDE.md`, `.claude/commands/`, CI). Owner approval is required (`needs-owner-approval`).
- No design decision was made, so there is no `Reference Log.md` row.
- `upload_batch.py` fingerprints only what Claude passes to it. The privacy rule (no row for personal screenshots) is in the command and skill, not enforced by code.
