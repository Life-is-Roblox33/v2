---
date: 2026-12-01
developer: username34577
task: research (no issue) · TikTok screenshot batch
branch: claude/roblox-screenshots-research-lvfw0j
---

# Handoff 2026-12-01 · username34577 · TikTok screenshot research

## Task
Analyse 19 phone screenshots of Roblox-dev TikTok posts and merge the findings into the shared knowledge base, on `claude/roblox-screenshots-research-lvfw0j` (cloud session). No game development. No images committed.

## Done
Files:
- `research/TikTok Notes/screenshots-2026-12-01.md` (new): every file with its SHA-256 and dHash, duplicates, outcomes, the waspes.com shop-template and @bennettbenito multiplier analysis.
- `research/TikTok Notes/creator-jodietess.md` (new): 13 distinct asset showcases and what they teach.
- `research/TikTok Notes/TikTok Notes.md`: hub entry for the batch.
- `research/TikTok Notes/_tools/tiktok_index.py`: notes can cite `sha256:` / `dhash:` fingerprints for screenshots without a URL; `--has <image|sha256>` finds exact or near (≤ 6 bits) matches. Regenerated `TikTok Research Index.md` and `.json`.
- `LihFolk Vault V2/11 …/Pricing and Store Design.md`: new labelled section *Repeatable multipliers with rising prices*.
- `LihFolk Vault V2/45 …/Stylised Weapons From a Concept.md`: one-line field example under *Rarity readability*.

## Verified
- Duplicates: SHA-256 and dHash from `media_intake.py` (PR #18 branch, run read-only from a scratch worktree with `ROBLOX_MEDIA_INTAKE` in a temp folder outside git). Result: 4 exact duplicates in the batch, 0 near duplicates against ~1,500 images in `LihFolk Vault V2/` and `research/`.
- `tiktok_index.py --has`: exact (duplicate file) → match; re-cropped and rescaled image → near match (3 bits); unrelated vault image → "not researched yet", exit 1; video ID lookup unchanged.
- Every wikilink in the changed notes resolves.
- `checks.py all`: all pass. `lint.py`: not run (selene not installed in the cloud container); no Luau files changed.

## Not done / next (local Claude Code session on the PC)
The originals were attached in the cloud chat only. They are not in the repo and must not be. To keep private copies in the local intake (PR #18; after it merges, or from its branch):
1. Save the 19 images from the chat or phone into `~/Roblox Media Intake/TikTok References/2026-12-01 batch/`. **Not** `research/.../_inbox/`: the inbox files into the public repo.
2. `python "research/Roblox Game Research/_tools/media_intake.py" scan`. Four should go to `Duplicate Candidates/`; IDs should match the `sha256:` values in `research/TikTok Notes/screenshots-2026-12-01.md`.
3. For each remaining ID: `media_intake.py mark <id> --relevance roblox --class private --analysis full --note "screenshots-2026-12-01"`. Keep `private`. Screenshot 01 also shows the phone's TikTok header with a location tab and notification counts.
4. Before analysing future screenshots: `python "research/TikTok Notes/_tools/tiktok_index.py" --has <file>`.

Also open: post URLs or IDs for the three creators (they would add rows to the video index), and the unseen slides (waspes.com 1–3, @bennettbenito 2+).

## Watch out
- Shared areas touched: `research/**` and `LihFolk Vault V2/**` (small, labelled edits). Owner review through the PR.
- No design decision was made, so there is no new row in `Reference Log.md`. The rising-price multiplier is now documented, not adopted; log it if a game uses it.
- The research inbox (`_inbox/` → `Media/<Game>/`) still commits media into this **public** repo. Third-party TikTok screenshots should go through the local intake instead (issue #17 / PR #18).
