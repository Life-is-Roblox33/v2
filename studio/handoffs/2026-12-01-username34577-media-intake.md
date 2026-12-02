---
date: 2026-12-01
developer: username34577
task: #17
branch: task/17-local-media-intake-dedup-and-storage-aud
---

# Handoff 2026-12-01 · username34577 · #17

## Task
#17 on `task/17-local-media-intake-dedup-and-storage-aud`. Goal: discover, dedup and stage Roblox media in a private intake outside the public repo; audit the new workspace.

## Done
- `media_intake.py`: private intake outside git (default `%USERPROFILE%\Roblox Media Intake`). Incremental scan, SHA-256 plus quick fingerprints for big recordings, perceptual image hashes, text similarity, confidentiality classes (default private), promotion gate to `_inbox/`, Android MTP detection with a manual fallback, storage report and recovery proposal, lock, atomic registry with `.prev` recovery.
- Session hook prints one intake status line (counts only, read-only).
- Fix: the research index changed order between Windows and Linux (index churn on every Windows session) and was written with CRLF. Lesson logged.
- Docs: research hub *Local media intake*; PRIVATE_REPO_ARCHITECTURE *Studio intelligence layers and knowledge promotion*; OBSIDIAN_SYNC Graph View groups (configured on the owner PC; broken LihFolk query fixed); studio README rows. CI runs the new self-test.
- Owner PC run: 26 distinct items (7 Roblox recordings, 1 skill zip, 18 screenshots). The screenshots were all reviewed visually: none are Roblox; they're marked sensitive locally. The skill zip is 170/170 files identical to `skills/`. Details stay in the local intake `_reports/`, not here.

## Verified
- test_media_intake 37/37 (Pillow present); test_research_index 38/38; test_readonly 15/15; test_studio 57/57; test_collab 16/16; test_new_game_repo 10/10; checks all ok; secrets ok; lint new 0.
- Not run: phone import (no phone connected; detection and the "not connected" path were tested); video frame analysis (ffmpeg not installed).

## Not done / next
- Owner approvals: install ffmpeg (video fingerprints and frames); point V2_REPO and the LihFolk marketplace at the new clone; set core.hooksPath in the new clone; register Studio MCP for the new clone path.
- Analyse the 7 recordings once ffmpeg is installed (game-research skill); write the findings into the game notes, not the media.
- Connect the phone in File transfer mode and run `media_intake.py phone`.

## Watch out
- The new clone isn't fully migrated: the old OneDrive clone still holds the only copies of `.studio-local/`, `tools/` and the root `.obsidian/` (Obsidian Git settings). Don't delete it.
- Obsidian has a third clone open (inside OneDrive) with no Obsidian Git plugin. Desktop auto-sync is probably not running; check before relying on it.
- Shared areas touched (research, infra, studio-knowledge): djacheta should review the PR.
