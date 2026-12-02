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
- Final: onboard.ps1 -CheckOnly all OK (no WARN/FAIL): studio 57/57, claim race 9/9, collab 16/16, read-only 15/15, skills update 7/7, research hook 40/40, rbxtest OK, lint new 0, lune Grow a Monster 263 passed. test_media_intake 47/47 (Windows); CI green on 399b2bb (6 Linux-only SKIPs).
- Code review (high): 6 important + 3 nit findings fixed with tests; the 4th nit (shared-area agreement) is open: djacheta asked on PR #18.
- Guard hooks in the new clone: source commit on main refused, notes commit allowed (throwaway clone test).
- Workspace: V2_REPO, LihFolk marketplace (OK "points at this clone"), Studio MCP (user scope, Connected), Rojo 7.7.1 sourcemap build, all from `~/GitHub/v2-vault`.
- FFmpeg 9.0.2 essentials (winget). 7 recordings: titles verified on screen, analysis partial (1 frame/3 s first minute, then 1/min, no audio); notes kept in the local intake (private).
- Claude Code auto-update: was timing out on a slow link (~320 KB/s); now "success -> 2.1.334".

## Not done / next
- Merge PR #18 after djacheta agrees (or the owner explicitly waives the shared-area rule).
- Owner: approve or decline the local promotion proposal (fill Throw Food For Animals note, add Break and Steal an Egg to Steal An Egg, new Net a Fish note).
- Phone not connected: `media_intake.py phone --list`, then `--import` (Roblox-named files only by default).
- Optional: denser frame passes or audio review to turn partial analyses into full ones.

## Watch out
- Old OneDrive clones are backups (not deleted); local-only files archived in `.studio-local/migration/` (do NOT run its .bat files: one does `git reset --hard origin/main`).
- Obsidian opens the dev clone with Obsidian Git manual only; notes are committed through task branches.
- winget now uses the wininet downloader (Delivery Optimization stalled); settings in DesktopAppInstaller LocalState.