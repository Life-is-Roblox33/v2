---
date: 2026-12-03
developer: djacheta
task: /media-setup (cloud session)
branch: claude/sweet-newton-cto64i
---

# Handoff 2026-12-03 · djacheta · media setup (cloud session, not the PC)

## Task
Run `/media-setup` for djacheta. This session ran in a **Claude Code cloud container (Linux)**, not on djacheta's Windows PC, so `setup\onboard.ps1` could not run. The checks below cover the cloud side only.

## Verified (actually ran, in the cloud container)
- Identity: `gh api user` → `djacheta` (listed in `studio/ownership.json`).
- Pillow 13.0.0, ffmpeg 6.1.1, yt-dlp 2026.11.23 (installed this session with pip) present in the container.
- Private `studio-intel`: attached to the session and cloned to `/home/user/studio-intel`. With `STUDIO_INTEL` set: `intel status` → 17 notes, 0 uncommitted, ahead/behind 0/0. djacheta has **push access** (commit `f8b4d85`, Sardoinky stub, pushed to `main` after `tools/guard.py` passed).
- Self-tests (with `STUDIO_DEVELOPER=djacheta`, `STUDIO_INTEL` set): `test_media_learning.py` 44/44, `test_upload_batch.py` 31/31, 0 skipped.

## Found
- YouTube links can't be researched from cloud sessions. YouTube answers "Sign in to confirm you're not a bot" even with `www.youtube.com` allowed (personal environment `v2` created this session). A Gemini key would avoid this, but it has to be added by hand under Network secrets (header `x-goog-api-key`), because the in-session key form only supports `Authorization: Bearer`. Workaround: run `/watch <url>` in Claude Code on the PC.
- In cloud sessions, `STUDIO_DEVELOPER` is unset and studio-intel isn't at `~/GitHub/studio-intel`. Set `STUDIO_INTEL=/home/user/studio-intel` after attaching it.

## Only simulated / not verified
- `onboard.ps1 -Install -SkipStudio` on djacheta's Windows PC (git hooks, `V2_REPO`, LihFolk plugin version, winget FFmpeg, `STUDIO_DEVELOPER`, local intake, Obsidian link): **not run**.
- Live drag-and-drop test (screenshot, then the same file again → `Duplicates: 1`): pending, see below.
- Guard hooks are not active in this cloud clone (`core.hooksPath` unset).

## Next (djacheta, on the PC)
1. In `~/GitHub/v2-vault`, run `claude`, then `/media-setup` there (runs `onboard.ps1`).
2. Live test: drag one Roblox screenshot in with no words, then drag the same file in again.
3. `/watch https://www.youtube.com/watch?v=Y4pWtFFGdiQ` and fill in `studio-intel/research/Games/Sardoinky.md` (currently a metadata-only stub).
