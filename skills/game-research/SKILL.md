---
name: game-research
description: 'Roblox game research: consult reference games before design decisions, learn from screenshots and recordings, and log which references influenced each feature. Use automatically whenever a developer attaches Roblox screenshots, images or design references (no command or explanation needed), for "analyze the new references", "what do top games do for X", and before designing or changing a feature, economy, monetization, UI, art style or onboarding.'
---

# Game research

Hub: `research/Roblox Game Research/Roblox Game Research.md`. Tool: `research/Roblox Game Research/_tools/research_index.py`.

## A. Before a major game-development decision (required by CLAUDE.md)
1. `python "research/Roblox Game Research/_tools/research_index.py" --consult "<the decision in plain words>"`. It searches our game notes, the market and TikTok notes, and the LihFolk teardowns. Read the top 3-5 hits that actually match (the TL;DR first, then the matching section).
2. In your reply, name the references you used and what each says about this exact case, including where they disagree with our own results (tests, design docs). If nothing matches, say so. References are evidence, not rules: the owner and the game's design doc decide.
3. After the decision, add one row to `Reference Log.md` (date, project, feature, references as wikilinks, how they influenced it, status), then rerun the tool so the game notes show it.

## B. Analyze new references (when the owner asks)
1. Run the tool (it also runs at session start). Open `Research Index.md` → *Needs analysis*.
2. For each file: images, read the image; videos, read the frame sheets in `Media/<Game>/_frames/<video>/` (`frames.json` gives the seconds between frames; grid 4x3, left to right, top to bottom). For long or important videos, extract more frames with ffmpeg into a scratch folder, never into the vault.
3. Write observations into the game note's sections (Core loop, Mechanics, UI and UX, Progression and rewards, Economy and monetization, Social and multiplayer, First 60 seconds, Steal and avoid). **Cite the file name** next to each observation; that marks the file analyzed. Give timings from frames (frame N × seconds between frames).
4. Label anything not seen in our own media: **Verified** (official source), **Partially verified**, **Unverified**. Don't copy the LihFolk teardown: link it and add only what our footage shows or contradicts.
5. Rerun the tool; report in 3 lines: files analyzed, biggest new insight, open questions for the next capture.

## D. Images attached in a Claude chat (automatic; `/research-screenshots` by hand)
Runs **without being asked** whenever Roblox-related images arrive, even with no words. The developer's only job is sending them. Tool: `_tools/upload_batch.py` (built on `media_intake.py`; same hashes, same registry).
0. **Learn, don't describe.** For each image ask: what makes it appealing or effective (shape, colour, contrast, hierarchy, readability at phone size, motion and feedback, reward and price framing), what technique produced it, how we would do it in Roblox, and its status (Observed in the image, Verified by docs or our tests, Unverified creator claim). Write techniques, not captions. Merge each one into `research/Visual Playbook.md` (one row per technique; add evidence to an existing row) and into the matching vault note when it adds something.
1. `upload_batch.py scan <paths>`: **exact** (already in a note, the repo media or the local intake) → name the note and stop; **similar** (dHash ≤ 6 bits: re-save, resize, crop) → look and add only what is new; **new** → research it. Duplicates inside the upload are reported as in-batch.
2. Same subject, different view (another camera angle, the asset in Blender and then in Studio) is **not** detectable by hashes. Measured 2026-12-01: dHash 27 for same-scene pairs against a median of 28 for unrelated ones; colour histograms and ORB keypoints matched the Blender viewport and the watermark, not the subject. Compare what you see with `upload_batch.py subjects --creator @x` and write `same-subject:<sha256 prefix>` in *Relation*.
3. `upload_batch.py scaffold --note <note> --creator @x <paths>` adds rows only for fingerprints not yet in the note (idempotent). Fill the rows, merge new points into existing notes as short labelled field notes, and fill *Actionable knowledge* with Verified / Partially verified / Unverified.
4. Images never go into the repo (it is public), and personal screenshots get no row at all. The originals stay in the chat or on the phone; the handoff tells the local session to save them into the local intake (`~/Roblox Media Intake/TikTok References/`) and run `upload_batch.py pending`, which lists the cited screenshots still missing there and the `mark` commands for the rest.
5. Finish: `tiktok_index.py`, `test_upload_batch.py`, `checks.py all`, and vault `build_index.py` if a vault note changed. Commit, push the session branch, open or update one research PR, and write the handoff for the originals. **Reply in at most 5 lines** (new / duplicate counts, the biggest lesson, the PR); write more only if something needs the developer (a privacy issue, a failed check, a decision).
6. Unverified creator claims never go into a production skill. Propose a skill change in the note; edit `skills/` only for Verified findings, through a PR the owner approves.

## C. Rules
- Never edit inside the `<!-- research:auto -->` block, `Research Index.md`, `research-index.json` or `_tools/media-registry.json`: they are generated.
- Never delete media. To re-file, move it within `Media/` (the tool follows).
- Don't commit files over 95 MB (the tool puts them in the git-ignored `Media/_large/`).
- Changing the tool: run `_tools/test_research_index.py` (all checks must pass).
