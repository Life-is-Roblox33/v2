---
date: 2026-12-02
developer: username34577
task: research infra (no issue, owner request in chat) · automatic media learning for both developers
branch: claude/upbeat-cerf-wiw6au
---

# Handoff 2026-12-02 · username34577 · automatic media learning

## Task
Make attached Roblox screenshots and videos turn into shared, deduplicated research automatically for both developers, extending PR #18 (intake) and PR #19 (chat screenshots). Cloud session. No game work.

## Done
- Prompt hook (`research_index.py --hook prompt`) detects attachments from the prompt text (`@"path"` uploads, `[Image #N]`, dragged paths, failed attachments), pre-scans them by hash, and triggers skill section D. A LihFolk plugin hook (`hooks/scripts/media-attach.py`) covers sessions outside the v2 clone.
- `media_intake.video_fp` (12-frame dHash via ffmpeg) fills the previously empty `video_fp` slot. Intake `relations` reports near-duplicate videos.
- `upload_batch.py`: videos (exact / similar / overlap), `frames` (even spacing + scene changes, plus `coverage.json`, written outside the repo), provenance rows (contributor, date, source, class, completeness), `--private` staging in `~/GitHub/studio-intel` (`intel init|status|link`), `incomplete` (resume interrupted analysis), `audit` (CI; duplicate researched rows after parallel work), `recent`. Intake files that were never analysed no longer count as "exact" (fixes a #19 gap).
- Session hook: research added in the last 7 days by contributor, unfinished rows, and a "private notes NOT shared" warning. `--consult` also searches private notes on this PC.
- Skill `game-research` section D, `/research-screenshots`, `/studio-end` step 4b, batch template (Provenance), CLAUDE.md, `studio/MEDIA_LEARNING.md`, `studio/claude-ai-project-instructions.md`, OBSIDIAN_SYNC (one vault through a git-ignored link), PRIVATE_REPO_ARCHITECTURE, README, PROJECT_STATE. Plugin 2.6.0.

## Verified (cloud container, Linux)
- test_media_learning 37/37 (12 scenarios: real files, ffmpeg and git merges; developers and chat events **simulated**). test_upload_batch 19/19, test_media_intake 40/41 (1 Windows-only skip), test_research_index 40/40, test_readonly 15/15, test_studio 57/57, test_collab 16/16, test_new_game_repo 10/10, `checks.py all` ok, secrets ok, plugin-version ok, `upload_batch.py audit` 0 duplicates.
- Plugin propagation, real but one account on Linux: installed 2.5.2 from `main`, then `marketplace update` + `plugin update` gave 2.6.0 with the new skill and hook. The installed hook fired from the cache for a session in another folder, and stayed silent with no v2 clone.
- Not run: `dev/lint/lint.py` (selene not installed; no Luau changed); any live upload, Windows paste or Android run (none possible from this session).

## Phase 2 (same day, owner approved in chat)
- Adversarial review: 8 findings fixed (`tiktok_index --has` crash, recordings scanned before ffmpeg now get fingerprints, fewer false attachment matches, frames guards, pasted-image ids, CLI flags, `--has` classes, review packet `reviews/2026-12-02-automatic-media-learning-for-both-developers.md`).
- **Created `Life-is-Roblox33/studio-intel`**: private, not a fork, forking disabled, default branch main. Layout from `intel init`, plus CLAUDE.md, README, `tools/guard.py` (no media, files over 1 MB, credentials or local paths) and a Guard workflow (first run: success). No earlier private notes existed to migrate: the folder had never been created on any PC.
- `upload_batch.py intel init` clones it; `intel pull` (session start, fast-forward only); `intel sync` (guard, commit, merge, push; stops on a conflict). Real run against the private repo: `synchronized`. Test: two clones sharing one bare remote, concurrent notes both arrive, guard refuses media (44/44).
- `onboard.ps1`: media section (plugin version, Pillow, FFmpeg via winget, STUDIO_DEVELOPER, intake, studio-intel clone, Obsidian link). New command `/media-setup` for djacheta.

## Blocked from the cloud session
- Adding djacheta as a collaborator, and repo settings (delete branch on merge, branch protection): the session's GitHub proxy refuses them. Branch protection on a private repo needs GitHub Team anyway.
- v2 CI produced no runs for this branch (3 pushes; workflows active; only the Claude app's check suite). PR #20 is **not merged**: it waits for CI or the owner's explicit OK to merge without it. The `onboard.ps1` change is not parse-checked (no PowerShell here).
- The owner PC isn't reachable (Remote Control offers no usable folder), so FFmpeg, the 7 recordings, Studio MCP and Rojo weren't checked.

## Not done / next
1. Live checks per developer (MEDIA_LEARNING → *Live checks still to do*): Windows drag-in, a repeat upload, Android Code upload, cross-developer retrieval after merge.
2. Owner decisions: create private `Life-is-Roblox33/studio-intel` (until then, private findings stay on one PC); install ffmpeg on the owner PC (pending since #17).
3. djacheta: plugin update to 2.6.0, Pillow, ffmpeg, `STUDIO_DEVELOPER=djacheta`.

## Watch out
- The `[Image #N]` image-cache lookup (`~/.claude/image-cache/<session>`) is a best-effort guess, not confirmed on Windows. Without it, pasted images get "fingerprint pending".
- Existing notes have no Provenance table, so `recent` only shows research added from now on.
- Shared areas: research tools, skills, hooks, CLAUDE.md, CI. This needs owner approval (`needs-owner-approval`); djacheta should review.
