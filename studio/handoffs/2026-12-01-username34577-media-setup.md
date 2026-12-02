---
date: 2026-12-01
developer: username34577
task: PR #20 (local completion of the cloud session's work)
branch: claude/upbeat-cerf-wiw6au
---

# Handoff 2026-12-01 · username34577 · media setup + PR #20 on the owner PC

## Task
Finish on the Windows PC what the cloud session could not: CI, review, Windows validation, private repo, media setup, Obsidian, recordings, sync, second-developer prompt.

## Done
- PR #20 checked out locally; Windows-only bugs fixed (test cleanup of read-only git objects).
- **PR #18 had been merged before its review-fix commit** (`399b2bb`, 6 important fixes) and handoff: merged into this branch (PROJECT_STATE: both sides kept).
- Adversarial review of PR #20 at high effort: 7 important + 3 nit findings, all fixed, each with a regression test.
- `studio-intel` verified private (not a fork, forking off; access: owner admin, djacheta write; no teams). Cloned with `intel init`; `/media-setup` ran (`onboard.ps1 -Install -SkipStudio`: FIXED 3, OK 29).
- Automatic private sync: SessionEnd hook (`intel sync`), session start syncs unshared work first, hourly pull-only scheduled task (now part of `onboard.ps1`).
- Seven recordings: titles verified on screen; private notes in `studio-intel/research/Games/` via `scaffold --private` (fingerprints, provenance), deeper pass with `frames:36` (even + scene changes) for the three relevant games. Synced (remote head `7b00461`).
- Obsidian: CLI enabled (global setting `cli: true`), vault opened, private graph group `path:studio-intel` added through the graph plugin API.
- ONBOARDING: clone path `~\GitHub\v2-vault`; one paste-in prompt for djacheta's Claude.

## Verified (actually ran, on this PC)
- PowerShell 5.1 parser: every `setup/`, `games/`, `hooks/` script, 0 errors (incl. the new onboard section).
- Windows, ffmpeg + Pillow present: test_media_learning 44/44 (video scenarios real), test_upload_batch 27/27, test_media_intake 47/47, test_research_index 40/40, test_readonly 16/16, test_studio 57/57, test_collab 16/16, test_new_game_repo 10/10, test_claim_race 9/9; checks all/secrets/plugin-version ok; lint new 0.
- Real private repo: `intel sync` (session end) and recovery sync at session start moved the remote head; scheduled task Last Result 0.
- Hooks with a real Roblox frame file: project hook (v2) and installed plugin 2.6.0 hook (another project) both detect, pre-scan and instruct.
- Obsidian (via its CLI and `eval` on `app.metadataCache`, the data Graph view and backlinks use): private notes listed in `files` and found by `search`; after the first full index (644 s for 1,612 notes on a fresh vault) 10/11 private notes have resolved links (the 11th has only a relative markdown link), private notes link to public notes and appear as **backlinks** of public notes, 0 unresolved links. Before indexing finished, `links`/`backlinks` returned nothing: wait for `app.metadataCache.inProgressTaskCount` = 0 before judging.

## Only simulated / not verified
- A human drag-and-drop in a live Windows session (needs the developer; the hooks were fed the real file through the same event fields).
- Android Code and cloud uploads (no phone connected; not testable from this PC).
- GitHub Actions on PR #20: **Actions is disabled for the v2 repository** (dispatch API: HTTP 422 "Actions has been disabled for this repository", while the repo setting reads enabled; the org's other repo ran at 00:42). No CI has run since 2026-12-02 00:15 UTC.

## Not done / next
1. Re-enable Actions for `Life-is-Roblox33/v2` (Settings → Actions → General; if it is already "allow all", check the organization's Actions policy or GitHub support). My attempt to re-assert it through the API was blocked by the session's permission policy.
2. Then: let CI run on PR #20 (push or re-run), merge after green.
3. Branch protection: `powershell -File setup\github-protect-main.ps1 -Apply -TaskBranches` and type APPLY yourself (the script requires a human confirmation). Do it **after** Actions works, or every non-admin merge is blocked by required checks that can't run.
4. Restart Claude Code (plugin 2.6.0, STUDIO_DEVELOPER), then the live drag-and-drop test.

## Watch out
- `/studio-intel` junction is excluded locally in `.git/info/exclude` too, so it stays ignored on branches whose `.gitignore` lacks it (main until PR #20 merges).
- Obsidian global config: `cli: true` added (backup `obsidian.json.pre-cli`).
- The marketplace serves the clone's working tree: plugin 2.6.0 came from this branch before merge.

## Session 2 (same day): finishing items
- **Verified, real:** Obsidian local graph of a private note rendered in Obsidian (screenshot via its CLI) with edges to public notes; backlinks shown. Leak guard `private-paths` refused a `git add -f` gitlink and a copied private file at commit (throwaway clone); pre-push and CI run it too. Sync failure logging and recovery with real git (local bare remote): failed push logged with trigger, finding kept, pushed at next session start. Plugin 2.6.1 installed from this branch.
- **Not verified:** the hourly scheduled task. Task Scheduler reports success (result 0) for it and even for a trivial `cmd /c echo` task, yet no output appears, in the same Windows session and user; Task Scheduler history is off and needs admin to inspect. Possibly a security policy on task-launched processes. Session start/end sync (verified) do not depend on it.
- Competitive research is private by default (`scaffold` → studio-intel; `--public` opt-in).
- Live-test kit: `~\Roblox Media Intake\Pending Analysis\live-test\` (screenshot + 20 s clip from own recordings); checklist in MEDIA_LEARNING → Live tests.
- Still blocked: GitHub Actions disabled for v2 (HTTP 422 on dispatch; repo setting reads enabled), so no CI and no merge of PR #20; branch protection waits for it.
