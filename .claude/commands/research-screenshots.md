---
description: Research screenshots or videos attached to this chat (phone or PC) into the shared notes, without committing the media (runs automatically when media is attached; this is the manual trigger)
argument-hint: [note name, e.g. screenshots-2026-12-05-username34577] [@creator ...]
allowed-tools: Read, Edit, Write, Bash(python:*), Bash(python3:*), Bash(py:*), Bash(git status:*), Bash(git diff:*)
---

Research the media attached to this conversation. Workflow and rules: skill `game-research`, section D; environments and limits: `studio/MEDIA_LEARNING.md`. Report only what actually happened.

1. **Collect.** Use the file paths the chat gave (cloud and app sessions save uploads outside the repo and prefix them as `@"<path>"`; the prompt hook lists them). Never copy media into the repo, `_inbox/` or `Media/`: the repo is public.
2. **Scan.** `python "research/Roblox Game Research/_tools/upload_batch.py" scan <paths>`: `exact` = already researched (name the note, stop); `incomplete` = an interrupted analysis, finish that row; `similar` / `overlap` = look, add only what is new; `in-batch` = duplicate inside this upload; `new` = not seen by hash. Then `research_index.py --consult "<topic>"` for overlapping knowledge.
3. **Look.** Read every `new`, `similar` and `overlap` image. Videos: `upload_batch.py frames <video>`, read the frames, note timestamps. Compare subjects with `upload_batch.py subjects --creator @x`; same subject from another view → `same-subject:<sha256 prefix>` in *Relation*.
4. **Privacy first.** Personal screenshots (own account, messages, location, notifications): no row, no fingerprint. Never write private people's usernames, locations, device details or file paths. Our own unreleased work or anything not public-safe: `--private` (studio-intel, this PC only until the private repo exists).
5. **Rows.** `upload_batch.py scaffold --note "research/TikTok Notes/screenshots-<date>-<developer>.md" --creator @x [--analysis frames:<n>] <paths>` (gameplay of a specific game: that game's note under `research/Roblox Game Research/Games/`). Adds rows for unseen fingerprints and a provenance row (contributor, date, source, class, completeness).
6. **Findings.** Fill *Subject*, *Outcome*, *Findings* (Observed / Inferred / Verified / Unverified), merge new techniques into `research/Visual Playbook.md` and existing notes with backlinks; a new note only for a new creator, game or topic.
7. **Actionable knowledge.** Each finding with its status. Skill changes only for Verified findings, as a proposal in the note, unless a developer asks for the edit.
8. **Index and checks.** `python "research/TikTok Notes/_tools/tiktok_index.py"`, `python "research/Roblox Game Research/_tools/test_upload_batch.py"`, `python "research/Roblox Game Research/_tools/upload_batch.py" audit`, `python dev/studio/checks.py all`. Run `git diff` and confirm no media and no personal detail is in it.
9. **Share.** Commit, push the session branch, open or update the research PR. Handoff `studio/handoffs/<date>-<developer>-media.md` if originals should go into the local intake (`upload_batch.py pending` on the PC).
10. **Report** in the 6-line format of section D step 7.
