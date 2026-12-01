---
description: Research screenshots attached to this chat (phone or PC) into the shared notes, without committing the images
argument-hint: [note name, e.g. screenshots-2026-12-05] [@creator ...]
allowed-tools: Read, Edit, Write, Bash(python:*), Bash(python3:*), Bash(py:*), Bash(git status:*), Bash(git diff:*)
---

Research the screenshots attached to this conversation. Workflow and rules: skill `game-research`, section D. Report only what actually happened.

1. **Collect.** Use the file paths the chat gave for the attachments (cloud sessions save uploads outside the repo). Never copy an image into the repo, `_inbox/` or `Media/`: the repo is public.
2. **Scan.** `python "research/Roblox Game Research/_tools/upload_batch.py" scan <paths>`. `exact` = already researched (name the note, do nothing else); `in-batch exact` = duplicate inside this upload; `similar` = a re-save or crop of earlier research (look, then add only what is new); `new` = not seen by hash.
3. **Look.** Read every `new` and `similar` image. Before writing, run `upload_batch.py subjects --creator @x` and compare: the same subject from another view is invisible to hashes, so record it as `same-subject:<sha256 prefix>` in the row's *Relation*.
4. **Privacy first.** A screenshot whose subject is personal (the developer's own account, messages, location, notifications) gets no row and no fingerprint. A public post captured with personal phone UI around it may keep its fingerprint (SHA-256 and the 64-bit dHash cannot reveal text), but never describe that UI. Never write private people's usernames, locations, device details or file paths into notes. Creator handles of public posts are fine.
5. **Rows.** `upload_batch.py scaffold --note "research/TikTok Notes/<note>.md" --creator @x <paths of that creator's images>` (gameplay of a specific game: cite it in that game's note under `research/Roblox Game Research/Games/` instead). It only adds rows for fingerprints not in the note yet, so a repeated upload adds nothing.
6. **Findings.** Fill *Subject*, *Outcome*, *Findings*. Search the vault first (`research_index.py --consult "<topic>"`) and link what exists; merge genuinely new points into the existing note in a short labelled field note, not a copy. Create a new note only for a new creator or topic.
7. **Actionable knowledge.** Fill the table: each finding with **Verified / Partially verified / Unverified**. Propose skill changes only for Verified findings, as a proposal in the note (not an edit to `skills/`), unless the owner asks for the edit.
8. **Index and checks.** `python "research/TikTok Notes/_tools/tiktok_index.py"`, `python "research/Roblox Game Research/_tools/test_upload_batch.py"`, `python dev/studio/checks.py all`. Run `git diff` and confirm that no image and no personal detail is in it.
9. **Handoff.** Write `studio/handoffs/<date>-<developer>-screenshots.md` stating that the originals are only in the chat or on the phone, and that the local session should save them into `~/Roblox Media Intake/TikTok References/<batch>/` and then run `upload_batch.py pending`.
10. **Report** in 5 lines: images (new / similar / duplicate / already researched), notes changed, biggest new insight, verification status, what the local session must do.
