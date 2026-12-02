---
title: Automatic Media Learning
tags: [studio, research, media, obsidian, workflow]
---

# Automatic media learning (both developers)

Attach a Roblox screenshot or gameplay video to a Claude Code session in the v2 repo. You don't need to say anything else. Claude checks it for duplicates, studies it, merges what's new into the shared notes, and reports in six lines. This page explains how that works, where it works, and where it doesn't.

Built on existing pieces: skill `game-research` section D, `upload_batch.py` + `media_intake.py` (one registry, one set of hashes), the research hooks in `.claude/settings.json`, the LihFolk plugin, and the PR workflow. No second system.

## What happens when you attach media

1. **Hook.** `research_index.py --hook prompt` reads the prompt text. Uploads appear there as `@"<path>"`, CLI pastes as `[Image #N]`, dragged files as plain paths. The hook pre-scans the files by hash and tells Claude to run section D. The hook only reads files and the notes. It writes nothing.
2. **Duplicates.** `upload_batch.py scan` compares each file with every fingerprint cited in notes (public notes, plus private studio-intel notes on this PC), the repo media registry and the local intake. It also catches rows an interrupted analysis left unfilled. Then `--consult` checks for overlapping knowledge.
3. **Analysis.** Claude reads each image. For a video, it reads timestamped frames from `upload_batch.py frames`. Findings are labelled Observed, Inferred, Verified or Unverified.
4. **Knowledge.** `scaffold` adds rows (fingerprint, relation) and a provenance row (date, contributor, source, items, class, completeness). Claude fills in the findings, merges techniques into `research/Visual Playbook.md` and the game or vault notes with backlinks, and reruns the indexes.
5. **Classification (default private).** Competitive research goes to the private studio-intel folder by default (`scaffold` without flags; `--class confidential` for our own unreleased games). Only a general, public-safe technique goes to the public repo, with `scaffold --public` and a reviewed PR (owner decision 2026-12-01). Media files never go into any repo.
6. **Sharing.** Commit, push the session branch, then open or update the research PR. After the merge, the other developer's `/studio-start` pulls it in. Their session hook then lists the new research by contributor (`upload_batch.py recent`), and their `--consult` finds it.
7. **Reply.** Six lines: Research processed / Game / New discoveries / Duplicates / Knowledge / Shared status. Claude claims only what actually succeeded.

## Where it works (checked 2026-12-02)

| Environment | How media reaches Claude | Automatic? | Duplicate check | Notes written | Status |
|---|---|---|---|---|---|
| **Claude Code cloud session** on v2 (claude.ai/code, or the Claude app's Code tab on **Android**) | Uploads are saved as files and prefixed `@"<path>"` in the prompt | Yes (project hook) | Yes, with the files | Yes, on the session branch, then the PR | Prefix format read from the Claude Code 2.1.334 source. File paths worked with real uploads in the 2026-12-01 session. The hook was tested with simulated events, not yet with a live upload |
| **Claude Code on Windows** (terminal, VS Code, desktop app's Code tab) in `~/GitHub/v2-vault` | Dragged file: its path. Ctrl+V paste: `[Image #N]`, no path in the prompt | Yes (project hook) | Dragged files: yes. Pasted images: only if the CLI's image cache is found, otherwise "fingerprint pending" | Yes | Owner PC (2026-12-01): project hook and installed plugin 2.6.0 hook verified with a real Roblox frame file in the event a dragged file produces; test suites pass on Windows with ffmpeg + Pillow. Still to do: a human drag-and-drop (below). **Prefer drag-and-drop over paste** so hashing can run |
| Claude Code in **another repo** (a private game repo) with the LihFolk plugin | As above | The plugin hook points Claude at the v2 clone (`V2_REPO`, else `~/GitHub/v2-vault`) | Yes, using the v2 clone's tool | In the v2 clone, or private | Tested with a simulated event |
| **Ordinary Claude chat** (claude.ai or the app, not Code) | The image is visible to Claude, but there is no repo, no files and no hooks | No hooks. A Claude Project with [claude-ai-project-instructions](claude-ai-project-instructions.md) analyses media without being asked | No | **No.** Nothing is saved or shared. Forward the research card, or the media, to a Code session | Platform limit |
| Videos | Claude can't watch video. It reads frames that ffmpeg extracts | Yes, when ffmpeg is installed (the cloud container has it) | SHA-256 always; video fingerprint needs ffmpeg | Completeness is recorded as `frames:<n>`, never "full" for a sample | Upload size limits in the app were not checked. Too big: save it into the local intake and research it on the PC |

Not possible, so not claimed: a hook can't see image pixels (it gets prompt text only), Claude can't listen to audio here (it's detected, not transcribed), and ordinary chats can't reach GitHub or local files.

## Duplicate detection: what each class means

| Class | Meaning | What Claude does |
|---|---|---|
| exact | Same SHA-256 as a cited fingerprint, repo media, or an analysed intake file | Names the note and stops |
| incomplete | Already has a row, but an interrupted analysis left it unfilled | Finishes that row. Doesn't add a second one |
| similar | Image dHash ≤ 6 bits (re-save, resize, mild crop, recompression). Video: aligned fingerprint ≤ 8 bits (re-encode, resize) | Looks, then adds only what's new |
| overlap | Video: at least half of its frames appear in an earlier video (a trimmed highlight, or a cut from a longer recording) | Looks before calling it a duplicate |
| new | None of the above. It **may still show the same subject from another view**, which hashes can't detect | Researches it and compares against `subjects`, recording `same-subject:<sha>` where it applies |

Measured limits: heavy crops (more than about 10% per side) fall through to `new`. Same-scene pairs from different camera angles score like unrelated images (measured 2026-12-01). Static menus can produce `overlap` between unrelated videos.

## Shared memory and concurrency

- **One batch note per developer per day** (`screenshots-<date>-<developer>.md`), so two developers never edit the same file. This is tested with a real git merge.
- **Same media researched twice in parallel:** both PRs pass on their own. After the merge, `upload_batch.py audit` (run in CI) flags the duplicate researched row. The fix is to keep the fuller row and set the other row's *Relation* to `exact:<sha prefix>`.
- **Shared notes** (Visual Playbook, game notes): append rows instead of rewriting them. Resolve conflicts by hand, never automatically.
- **Generated files** (`Research Index.md`, `media-registry.json`, the `research:auto` blocks): rerun `research_index.py` after a merge. Don't edit them by hand.
- **Recovery:** git history for notes; `.prev` copies for the intake registry.
- **Retrieval:** the session hook lists research either developer added in the last 7 days. `--consult` searches game notes, TikTok notes, the LihFolk vault and the private studio-intel notes on this PC.

## Private studio intelligence (`Life-is-Roblox33/studio-intel`, created 2026-12-02)

A private, non-fork repository that holds **notes only** (media types are git-ignored there, and its CI `tools/guard.py` refuses media, files over 1 MB, credentials and local user paths). Each developer clones it to `~/GitHub/studio-intel`, next to the v2 clone (`upload_batch.py intel init` clones it; `onboard.ps1 -Install` does it for you).

- **Write:** `scaffold` (default) or `scaffold --class confidential` writes into it, with the same rows and provenance as public notes. It refuses until `intel init` has made a real clone, so private notes always reach the other developer.
- **Sync, automatic (no one has to ask):** session start fast-forwards the clone (`intel pull`), or, when this PC has unshared private notes (an interrupted session, a failed push), runs the guarded `intel sync` first. A `SessionEnd` hook runs `intel sync` when a session ends (status in `.studio-local/intel-sync.log`). An hourly scheduled task (`Studio Intel pull (fast-forward only)`, installed by `onboard.ps1`) keeps Obsidian current between sessions; it never commits or merges. `intel sync` runs the guard, commits only `research/`, merges `origin/main` (no rebase, no force) and pushes; a real conflict stops it with the files named, nothing is pushed, and the next session reports it. Verified against the real private repo on the owner PC (2026-12-01).
- **Boundaries:** nothing private enters v2. `scaffold --public` accepts only class public-safe, and the `private-paths` check (pre-commit, pre-push, CI) refuses anything under the `studio-intel/` link on every branch. `audit` and the public tools never read the private folder. Promotion to v2 happens only as a rewritten, public-safe technique through a v2 PR (PRIVATE_REPO_ARCHITECTURE → promotion workflow).
- **Recovery:** git history on GitHub plus every clone. Never force-push, never rewrite history.
- **Plan limits (GitHub Free organization):** branch protection, rulesets and required reviews on **private** repositories, and secret-scanning push protection, need a paid plan (GitHub Team, or Advanced Security for push protection). Until then the CI guard reports problems after a push but can't block it, and the local tools block them before commit.

**One Obsidian graph, two repos:** `upload_batch.py intel link` creates `v2-vault/studio-intel` as a junction (Windows) or symlink to the private clone. Obsidian shows public and private notes in one vault and graph. The link is git-ignored (`/studio-intel` in `.gitignore`), so the public repo never commits it. Game-specific private repos can be linked the same way.

## Usage (both developers)

- **Attach and send.** Words are optional. In Windows Claude Code, drag the file in rather than pasting, so the duplicate check can hash it.
- Want the full analysis? Ask "details". Want to skip research? Say "just X", or attach a bug or error screenshot (Claude handles those as normal requests).
- Not public-safe (our own unreleased game, a confidential idea)? Say "private". Claude classifies anyway and defaults to the more private class when unsure.
- Phone, outside Code: use the Claude Project from [claude-ai-project-instructions](claude-ai-project-instructions.md) for quick analysis, then resend the media in a Code session to save it.
- `/research-screenshots` runs the same steps by hand.

## Setup per developer

| Step | username34577 | djacheta |
|---|---|---|
| Pull `main` after this PR merges (`/studio-start`) | yes | yes |
| `claude plugin marketplace update lihfolk`, then `claude plugin update lihfolk@lihfolk` (2.6.0 or later), then restart Claude Code | yes | yes |
| Python 3 and `python -m pip install pillow` (image fingerprints; without Pillow only exact matches work) | done (#17) | **check** |
| ffmpeg (`winget install Gyan.FFmpeg`) for video frames and fingerprints | done (9.0.2 essentials, 2026-12-01) | **install** |
| User environment variable `STUDIO_DEVELOPER=<your GitHub login>` (otherwise the `gh` login is cached in `.studio-local/developer`) | optional | recommended |
| `V2_REPO` = your v2 clone, if it isn't `~/GitHub/v2-vault` (used by the plugin hook in other repos) | done (`~/GitHub/v2-vault`) | if different |
| Android: Claude app → Code → choose repo `Life-is-Roblox33/v2`, with GitHub connected on **your own** Claude account | | yes |
| Collaborator access to `Life-is-Roblox33/studio-intel` (owner adds djacheta with Write; djacheta accepts the invitation) | owner | accept invite |
| Everything above in one go: Claude Code command `/media-setup` (runs `setup\onboard.ps1 -Install -SkipStudio`, then a live test) | yes | yes |

## Live tests (each developer, once, on their own PC; real sessions, not simulations)

Restart Claude Code after setup first (plugin 2.6.1+, `STUDIO_DEVELOPER`). Use a Roblox screenshot and a short clip of your own; the owner's PC has ready-made ones in `~\Roblox Media Intake\Pending Analysis\live-test\` (a gameplay screenshot and a 20 s clip cut from a longer recording). Never use personal screenshots.

| # | Where | Do | Expect (pass) |
|---|---|---|---|
| 1 | Windows Claude Code in `~\GitHub\v2-vault` | Drag the screenshot in. No words | Six-line reply without being asked; `Duplicates: 0`; a new row with your login in a **private** studio-intel note; `Shared status: synchronized privately` (or why not) |
| 2 | same session | Drag the same screenshot again | `Duplicates: 1` (exact, names the note); no new row |
| 3 | same | Drag the 20 s clip | Frames extracted with timestamps; completeness `frames:<n>`, never "full"; `overlap` with an earlier recording if one is registered |
| 4 | same | Paste a screenshot with Ctrl+V instead | Analysed; the reply says the duplicate check could not run (no file path) unless the image cache was found |
| 5 | Android: Claude app → Code → repo `Life-is-Roblox33/v2` | Attach one Roblox screenshot | Same six-line reply in the cloud session; private finding staged; `intel sync` works only if that session can reach `studio-intel` (else "staged privately, not shared": resend on the PC) |
| 6 | Other developer's PC, next session | Start Claude Code | Session hook lists your research by contributor; Obsidian shows the note (after its first index) |

Record results in `studio/handoffs/<date>-<you>-media-setup.md`, marked **Verified** only for what you actually saw.
**Live checks still to do** (each developer, once): (1) in Windows Claude Code inside the v2 clone, drag in one Roblox screenshot with no words, and confirm the reply has six lines and the note gains a provenance row with your login; (2) attach the same file again, and confirm `Duplicates: 1`; (3) on Android Code, attach one screenshot; (4) after the other developer's PR merges, confirm `/studio-start` shows their research.
