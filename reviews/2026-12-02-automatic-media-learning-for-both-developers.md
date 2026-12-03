# Review: Automatic media learning for both developers

**Verdict: READY FOR APPROVAL** · 2026-12-02 · base `origin/main` · head `5fbe835` (+ uncommitted)

## Changed files
```
.claude-plugin/plugin.json                         |   2 +-
 .claude/commands/media-setup.md                    |  12 +
 .claude/commands/research-screenshots.md           |  26 +-
 .claude/commands/studio-end.md                     |   1 +
 .claude/settings.json                              |   2 +-
 .github/workflows/studio-checks.yml                |   6 +
 .gitignore                                         |   3 +
 CLAUDE.md                                          |   2 +-
 dev/studio/new_game_repo.py                        |   3 +-
 hooks/hooks.json                                   |  13 +-
 hooks/scripts/media-attach.py                      |  59 ++
 learning/Lessons Log.md                            |   8 +
 .../Roblox Game Research/Roblox Game Research.md   |   3 +
 .../_templates/Screenshot Batch.md                 |  10 +-
 .../Roblox Game Research/_tools/media_intake.py    |  76 ++-
 .../Roblox Game Research/_tools/research_index.py  |  64 +-
 .../_tools/test_media_learning.py                  | 360 +++++++++++
 .../_tools/test_upload_batch.py                    |  10 +
 .../Roblox Game Research/_tools/upload_batch.py    | 655 +++++++++++++++++++--
 research/TikTok Notes/_tools/tiktok_index.py       |   5 +-
 ...automatic-media-learning-for-both-developers.md | 486 +++++++++++++++
 setup/onboard.ps1                                  |  54 ++
 skills/game-research/SKILL.md                      |  24 +-
 studio/MEDIA_LEARNING.md                           |  89 +++
 studio/OBSIDIAN_SYNC.md                            |   4 +
 studio/PRIVATE_REPO_ARCHITECTURE.md                |   4 +-
 studio/PROJECT_STATE.md                            |   4 +-
 studio/README.md                                   |   2 +
 studio/SKILLS.md                                   |   1 +
 studio/claude-ai-project-instructions.md           |  29 +
 .../2026-12-02-username34577-media-learning.md     |  33 ++
 31 files changed, 1954 insertions(+), 96 deletions(-)
```

**agent instructions**
- `A` .claude/commands/media-setup.md
- `M` .claude/commands/research-screenshots.md
- `M` .claude/commands/studio-end.md
- `M` .claude/settings.json
- `M` CLAUDE.md
- `M` skills/game-research/SKILL.md

**notes**
- `M` learning/Lessons Log.md
- `M` research/Roblox Game Research/Roblox Game Research.md
- `M` research/Roblox Game Research/_templates/Screenshot Batch.md
- `A` reviews/2026-12-02-automatic-media-learning-for-both-developers.md
- `A` studio/MEDIA_LEARNING.md
- `M` studio/OBSIDIAN_SYNC.md
- `M` studio/PRIVATE_REPO_ARCHITECTURE.md
- `M` studio/PROJECT_STATE.md
- `M` studio/README.md
- `M` studio/SKILLS.md
- `A` studio/claude-ai-project-instructions.md
- `M` studio/handoffs/2026-12-02-username34577-media-learning.md

**other**
- `M` .claude-plugin/plugin.json
- `M` .gitignore
- `M` research/Roblox Game Research/_tools/media_intake.py
- `M` research/Roblox Game Research/_tools/research_index.py
- `A` research/Roblox Game Research/_tools/test_media_learning.py
- `M` research/Roblox Game Research/_tools/test_upload_batch.py
- `M` research/Roblox Game Research/_tools/upload_batch.py
- `M` research/TikTok Notes/_tools/tiktok_index.py
- `M` setup/onboard.ps1

**tools / CI**
- `M` .github/workflows/studio-checks.yml
- `M` dev/studio/new_game_repo.py
- `M` hooks/hooks.json
- `A` hooks/scripts/media-attach.py

## Evidence
- (no code changed: notes/config only)

## Screenshots
- none

## High-stakes areas touched (read the vault notes' Common mistakes + Checklist)
- none detected

## Owner decision
- [ ] Approve  - [ ] Ask for changes  - [ ] Reject
- Notes:

## Diff (first 400 lines)
```diff
diff --git a/.claude-plugin/plugin.json b/.claude-plugin/plugin.json
index 894e50b..9bad47e 100644
--- a/.claude-plugin/plugin.json
+++ b/.claude-plugin/plugin.json
@@ -1,6 +1,6 @@
 {
   "name": "lihfolk",
-  "version": "2.5.2",
+  "version": "2.6.0",
   "description": "LihFolk Vault V2: a full Roblox game studio for Claude Code. 1,300+ expert notes, a knowledge router, drop-in Luau systems, combat VFX and premium SFX kits, an original asset pack finder, 8.5/10 blind quality scoring that learns, an anti-bias council and code-check hooks.",
   "author": {
     "name": "LihFolk"
diff --git a/.claude/commands/media-setup.md b/.claude/commands/media-setup.md
new file mode 100644
index 0000000..04f1fad
--- /dev/null
+++ b/.claude/commands/media-setup.md
@@ -0,0 +1,12 @@
+---
+description: One-time setup and verification of automatic media learning on this PC (plugin, Pillow, FFmpeg, identity, private studio-intel, Obsidian link), then a live test
+---
+
+Set up and verify automatic media learning for the developer at this keyboard (studio/MEDIA_LEARNING.md). Report only what actually ran. Never ask for, read or store passwords, tokens or cookies: sign-ins happen in the developer's own browser (`gh auth login`).
+
+1. Identity: `gh api user --jq .login` must be `username34577` or `djacheta` (studio/ownership.json). If gh isn't signed in, ask the developer to run `gh auth login` themselves.
+2. On Windows: `powershell -ExecutionPolicy Bypass -File setup\onboard.ps1 -Install -SkipStudio`. It asks before each install (y/N). It checks and repairs git hooks, `V2_REPO`, the LihFolk plugin and its version, Pillow, FFmpeg (winget), `STUDIO_DEVELOPER`, the local media intake, the private `studio-intel` clone (`~/GitHub/studio-intel`) and the Obsidian link. Elsewhere, run the same steps by hand from MEDIA_LEARNING → *Setup per developer*.
+3. Read `.studio-local/onboarding-report.md`. For each item that isn't OK, say what it blocks and the exact fix. If studio-intel says "no access yet", the owner adds the developer as a collaborator and the developer accepts the GitHub invitation.
+4. Self-tests: `python "research/Roblox Game Research/_tools/test_media_learning.py"` (and `test_upload_batch.py`). Report SKIPs as not verified.
+5. Live test (real, on this PC): ask the developer to drag one Roblox screenshot into this chat with no words. The workflow must run without further instructions (skill game-research, section D) and end with the 6-line reply. Then ask them to drag the same file again: expect `Duplicates: 1` and no new row.
+6. Write the result to `studio/handoffs/<date>-<developer>-media-setup.md`: what passed, what was only simulated, and what still needs the other developer.
diff --git a/.claude/commands/research-screenshots.md b/.claude/commands/research-screenshots.md
index bdb6db3..1b6dd52 100644
--- a/.claude/commands/research-screenshots.md
+++ b/.claude/commands/research-screenshots.md
@@ -1,18 +1,18 @@
 ---
-description: Research screenshots attached to this chat (phone or PC) into the shared notes, without committing the images
-argument-hint: [note name, e.g. screenshots-2026-12-05] [@creator ...]
+description: Research screenshots or videos attached to this chat (phone or PC) into the shared notes, without committing the media (runs automatically when media is attached; this is the manual trigger)
+argument-hint: [note name, e.g. screenshots-2026-12-05-username34577] [@creator ...]
 allowed-tools: Read, Edit, Write, Bash(python:*), Bash(python3:*), Bash(py:*), Bash(git status:*), Bash(git diff:*)
 ---
 
-Research the screenshots attached to this conversation. Workflow and rules: skill `game-research`, section D. Report only what actually happened.
+Research the media attached to this conversation. Workflow and rules: skill `game-research`, section D; environments and limits: `studio/MEDIA_LEARNING.md`. Report only what actually happened.
 
-1. **Collect.** Use the file paths the chat gave for the attachments (cloud sessions save uploads outside the repo). Never copy an image into the repo, `_inbox/` or `Media/`: the repo is public.
-2. **Scan.** `python "research/Roblox Game Research/_tools/upload_batch.py" scan <paths>`. `exact` = already researched (name the note, do nothing else); `in-batch exact` = duplicate inside this upload; `similar` = a re-save or crop of earlier research (look, then add only what is new); `new` = not seen by hash.
-3. **Look.** Read every `new` and `similar` image. Before writing, run `upload_batch.py subjects --creator @x` and compare: the same subject from another view is invisible to hashes, so record it as `same-subject:<sha256 prefix>` in the row's *Relation*.
-4. **Privacy first.** A screenshot whose subject is personal (the developer's own account, messages, location, notifications) gets no row and no fingerprint. A public post captured with personal phone UI around it may keep its fingerprint (SHA-256 and the 64-bit dHash cannot reveal text), but never describe that UI. Never write private people's usernames, locations, device details or file paths into notes. Creator handles of public posts are fine.
-5. **Rows.** `upload_batch.py scaffold --note "research/TikTok Notes/<note>.md" --creator @x <paths of that creator's images>` (gameplay of a specific game: cite it in that game's note under `research/Roblox Game Research/Games/` instead). It only adds rows for fingerprints not in the note yet, so a repeated upload adds nothing.
-6. **Findings.** Fill *Subject*, *Outcome*, *Findings*. Search the vault first (`research_index.py --consult "<topic>"`) and link what exists; merge genuinely new points into the existing note in a short labelled field note, not a copy. Create a new note only for a new creator or topic.
-7. **Actionable knowledge.** Fill the table: each finding with **Verified / Partially verified / Unverified**. Propose skill changes only for Verified findings, as a proposal in the note (not an edit to `skills/`), unless the owner asks for the edit.
-8. **Index and checks.** `python "research/TikTok Notes/_tools/tiktok_index.py"`, `python "research/Roblox Game Research/_tools/test_upload_batch.py"`, `python dev/studio/checks.py all`. Run `git diff` and confirm that no image and no personal detail is in it.
-9. **Handoff.** Write `studio/handoffs/<date>-<developer>-screenshots.md` stating that the originals are only in the chat or on the phone, and that the local session should save them into `~/Roblox Media Intake/TikTok References/<batch>/` and then run `upload_batch.py pending`.
-10. **Report** in 5 lines: images (new / similar / duplicate / already researched), notes changed, biggest new insight, verification status, what the local session must do.
+1. **Collect.** Use the file paths the chat gave (cloud and app sessions save uploads outside the repo and prefix them as `@"<path>"`; the prompt hook lists them). Never copy media into the repo, `_inbox/` or `Media/`: the repo is public.
+2. **Scan.** `python "research/Roblox Game Research/_tools/upload_batch.py" scan <paths>`: `exact` = already researched (name the note, stop); `incomplete` = an interrupted analysis, finish that row; `similar` / `overlap` = look, add only what is new; `in-batch` = duplicate inside this upload; `new` = not seen by hash. Then `research_index.py --consult "<topic>"` for overlapping knowledge.
+3. **Look.** Read every `new`, `similar` and `overlap` image. Videos: `upload_batch.py frames <video>`, read the frames, note timestamps. Compare subjects with `upload_batch.py subjects --creator @x`; same subject from another view → `same-subject:<sha256 prefix>` in *Relation*.
+4. **Privacy first.** Personal screenshots (own account, messages, location, notifications): no row, no fingerprint. Never write private people's usernames, locations, device details or file paths. Our own unreleased work or anything not public-safe: `--private` (studio-intel, this PC only until the private repo exists).
+5. **Rows.** `upload_batch.py scaffold --note "research/TikTok Notes/screenshots-<date>-<developer>.md" --creator @x [--analysis frames:<n>] <paths>` (gameplay of a specific game: that game's note under `research/Roblox Game Research/Games/`). Adds rows for unseen fingerprints and a provenance row (contributor, date, source, class, completeness).
+6. **Findings.** Fill *Subject*, *Outcome*, *Findings* (Observed / Inferred / Verified / Unverified), merge new techniques into `research/Visual Playbook.md` and existing notes with backlinks; a new note only for a new creator, game or topic.
+7. **Actionable knowledge.** Each finding with its status. Skill changes only for Verified findings, as a proposal in the note, unless the owner asks for the edit.
+8. **Index and checks.** `python "research/TikTok Notes/_tools/tiktok_index.py"`, `python "research/Roblox Game Research/_tools/test_upload_batch.py"`, `python "research/Roblox Game Research/_tools/upload_batch.py" audit`, `python dev/studio/checks.py all`. Run `git diff` and confirm no media and no personal detail is in it.
+9. **Share.** Commit, push the session branch, open or update the research PR. Handoff `studio/handoffs/<date>-<developer>-media.md` if originals should go into the local intake (`upload_batch.py pending` on the PC).
+10. **Report** in the 6-line format of section D step 7.
diff --git a/.claude/commands/studio-end.md b/.claude/commands/studio-end.md
index d18c3cb..9e0c165 100644
--- a/.claude/commands/studio-end.md
+++ b/.claude/commands/studio-end.md
@@ -8,6 +8,7 @@ Run the studio END checklist (studio/README.md → Session lifecycle). Report on
 2. Verified lessons: follow the `session-learning` skill (learning/). Skip if nothing was learned.
 3. Decisions made this session: append to `studio/DECISIONS.md` (and the research Reference Log for design choices). Update `studio/PROJECT_STATE.md` only if something it states changed.
 4. Handoff: `python dev/studio/studio.py handoff`, then fill in Done / Verified / Not done / Watch out (under ~40 lines).
+4b. Research from attached media (v2 clone only): `python "research/Roblox Game Research/_tools/upload_batch.py" audit` and `incomplete` must be clean; then `upload_batch.py intel sync` (private notes: guard, commit, merge, push to `Life-is-Roblox33/studio-intel`). Say whether they were synchronized.
 5. Commit on the task branch with explicit paths (`git add <paths>`, never blind `-A`), message says what changed. Never commit on main (the hook refuses source there anyway).
 6. Push the task branch: `git push -u origin <branch>` (routine; allowed once the checks pass). Never force-push.
 7. Open or update the PR with `.github/PULL_REQUEST_TEMPLATE.md`, `Closes #<issue>`. Major architecture, security, destructive, permission, paid or publishing changes: add the `needs-owner-approval` label and say so. Then `python dev/studio/studio.py status <issue> review --note "PR #<n>"`.
diff --git a/.claude/settings.json b/.claude/settings.json
index f67e907..eaa8990 100644
--- a/.claude/settings.json
+++ b/.claude/settings.json
@@ -22,7 +22,7 @@
           {
             "type": "command",
             "command": "echo `# <#` >/dev/null; for p in python python3; do \"$p\" -c 1 >/dev/null 2>&1 && exec \"$p\" \"$CLAUDE_PROJECT_DIR/research/Roblox Game Research/_tools/research_index.py\" --hook prompt; done; exit 0 #> >$null; python \"$env:CLAUDE_PROJECT_DIR\\research\\Roblox Game Research\\_tools\\research_index.py\" --hook prompt; exit 0",
-            "timeout": 15
+            "timeout": 30
           }
         ]
       }
diff --git a/.github/workflows/studio-checks.yml b/.github/workflows/studio-checks.yml
index 923d433..e058d0b 100644
--- a/.github/workflows/studio-checks.yml
+++ b/.github/workflows/studio-checks.yml
@@ -39,6 +39,12 @@ jobs:
         run: python "research/Roblox Game Research/_tools/test_media_intake.py"
       - name: Chat screenshot batches self-test (exact, similar, idempotent rows, privacy guard; SKIP without Pillow)
         run: python "research/Roblox Game Research/_tools/test_upload_batch.py"
+      - name: ffmpeg for the video scenarios (test-only; video checks SKIP without it)
+        run: command -v ffmpeg >/dev/null || (sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg)
+      - name: Media learning end-to-end scenarios (two developers simulated; real files, ffmpeg and git merges)
+        run: python "research/Roblox Game Research/_tools/test_media_learning.py"
+      - name: One researched row per media fingerprint across notes (concurrent contributions)
+        run: python "research/Roblox Game Research/_tools/upload_batch.py" audit
       - name: Secret scan (whole tree)
         run: python dev/studio/checks.py secrets --all
       - name: Secret scan and file sizes (this pull request's changes)
diff --git a/.gitignore b/.gitignore
index d05a442..24e2426 100644
--- a/.gitignore
+++ b/.gitignore
@@ -49,3 +49,6 @@ research/Roblox Game Research/Media/_large/
 .env.*
 !.env.example
 *.pem
+
+# private studio-intel notes linked into the vault for Obsidian (upload_batch.py intel link): never committed here
+/studio-intel
diff --git a/CLAUDE.md b/CLAUDE.md
index cd21def..9c8df74 100644
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -39,5 +39,5 @@ This repo is shared by `username34577` (owner) and `djacheta`, each with their o
 - Before a major game-development decision (a new feature or system, economy or monetization, UI redesign, onboarding or progression change), consult the references and say which ones you used: `python "research/Roblox Game Research/_tools/research_index.py" --consult "..."`, then follow the `game-research` skill. A UserPromptSubmit hook in `.claude/settings.json` adds the top matches to prompts that look like design decisions. For read-only audits or unrelated work, set `RESEARCH_HOOK=readonly` (report only) or `off` so the SessionStart hook writes nothing.
 - Log each such decision as a row in `research/Roblox Game Research/Reference Log.md` (which references influenced which feature).
 - New recordings and screenshots go in `research/Roblox Game Research/_inbox/`; the SessionStart hook files them and rebuilds the index. Hub: `research/Roblox Game Research/Roblox Game Research.md`.
-- **Attached images are research, automatically** (owner's instruction, 2026-12-01). Whenever a developer attaches Roblox-related screenshots, images or design references, with or without words, run skill `game-research` section D without being asked: deduplicate (`upload_batch.py`), study every image for what makes it work, merge new knowledge into the existing notes and `research/Visual Playbook.md`, label Observed, Verified or Unverified, commit and push to the session's branch, and open or update a research PR (merging follows the normal approval rules). Reply in at most 5 lines (counts, the biggest lesson, the PR) unless something needs the developer. Skip personal images. The images never enter this public repo; the `_inbox/` is only for media that may be public. `/research-screenshots` runs the same steps by hand.
+- **Attached media are research, automatically** (owner's instruction, 2026-12-01; videos and both developers 2026-12-02). Whenever a developer attaches Roblox-related screenshots, gameplay videos or design references, with or without words, run skill `game-research` section D without being asked (the prompt hook flags attachments and pre-scans them): duplicate check first (`upload_batch.py scan`, `--consult`), study every image or video frame for what makes it work, merge only new knowledge into existing notes and `research/Visual Playbook.md` with provenance (contributor, date, class, completeness), label Observed, Inferred, Verified or Unverified, then commit, push and open or update a research PR (merging follows the normal approval rules). Not public-safe → `--private`, then `upload_batch.py intel sync` (private repo `Life-is-Roblox33/studio-intel`; nothing private ever enters this repo). Reply in the 6-line format (Research processed / Game / New discoveries / Duplicates / Knowledge / Shared status) and claim only what succeeded. Skip personal images, bug reports and unrelated media. Media never enter this public repo. Guide and environment limits: `studio/MEDIA_LEARNING.md`; `/research-screenshots` runs it by hand.
 - **Apply what we learned:** before a style spec, UI, item, VFX, asset or monetization pass, read `research/Visual Playbook.md` and the `--consult` hits, and say which techniques you applied. References are inspiration: take the principle, never the asset, logo, character or exact design.
diff --git a/dev/studio/new_game_repo.py b/dev/studio/new_game_repo.py
index c859fa5..b6650f4 100644
--- a/dev/studio/new_game_repo.py
+++ b/dev/studio/new_game_repo.py
@@ -29,7 +29,8 @@ TOOLING = ["dev/lint", "dev/rbxtest", "dev/review", "dev/studio", "dev/git-hooks
            ".claude/commands/studio-end.md", ".github/ISSUE_TEMPLATE", ".github/PULL_REQUEST_TEMPLATE.md",
            "studio/README.md", "studio/WORKFLOW.md", "studio/ONBOARDING.md", "studio/OWNERSHIP.md", "studio/ASSET_POLICY.md",
            "studio/STUDIO_COLLAB.md", "studio/OBSIDIAN_SYNC.md", "studio/SECURITY.md", "studio/INTEGRATION_TEST.md",
-           "studio/PRIVATE_REPO_ARCHITECTURE.md", "studio/external-skills.json", "studio/handoffs/README.md",
+           "studio/PRIVATE_REPO_ARCHITECTURE.md", "studio/MEDIA_LEARNING.md", "studio/claude-ai-project-instructions.md",
+           "studio/external-skills.json", "studio/handoffs/README.md",
            "studio/handoffs/_template.md"]
 SKIP_NAMES = {"__pycache__", ".cache", "baseline.json"}
 
diff --git a/hooks/hooks.json b/hooks/hooks.json
index ce77e8e..851140d 100644
--- a/hooks/hooks.json
+++ b/hooks/hooks.json
@@ -1,5 +1,5 @@
 {
-  "description": "LihFolk Roblox check: scans every .lua/.luau file Claude writes or edits for well-known Roblox mistakes (deprecated APIs, unvalidated remotes, unsafe DataStore and ProcessReceipt code, leaks, client-owned currency) and feeds the findings back so Claude fixes them. One command line runs the POSIX sh engine under bash/sh and the PowerShell engine under PowerShell; see hooks/README.md.",
+  "description": "LihFolk Roblox check: scans every .lua/.luau file Claude writes or edits for well-known Roblox mistakes (deprecated APIs, unvalidated remotes, unsafe DataStore and ProcessReceipt code, leaks, client-owned currency) and feeds the findings back so Claude fixes them. One command line runs the POSIX sh engine under bash/sh and the PowerShell engine under PowerShell; see hooks/README.md. A second hook (UserPromptSubmit, Python when available) points Claude at the studio's media research workflow when screenshots or videos are attached in a session outside the v2 clone; it stays silent everywhere else.",
   "hooks": {
     "PostToolUse": [
       {
@@ -12,6 +12,17 @@
           }
         ]
       }
+    ],
+    "UserPromptSubmit": [
+      {
+        "hooks": [
+          {
+            "type": "command",
+            "command": "echo `# <#` >/dev/null; for p in python3 python; do \"$p\" -c 1 >/dev/null 2>&1 && exec \"$p\" \"${CLAUDE_PLUGIN_ROOT}/hooks/scripts/media-attach.py\"; done; exit 0 #> >$null; if (Get-Command python -ErrorAction SilentlyContinue) { python \"${CLAUDE_PLUGIN_ROOT}\\hooks\\scripts\\media-attach.py\" }; exit 0",
+            "timeout": 15
+          }
+        ]
+      }
     ]
   }
 }
diff --git a/hooks/scripts/media-attach.py b/hooks/scripts/media-attach.py
new file mode 100644
index 0000000..4404441
--- /dev/null
+++ b/hooks/scripts/media-attach.py
@@ -0,0 +1,59 @@
+#!/usr/bin/env python3
+"""LihFolk plugin UserPromptSubmit hook: media attached in a session that is NOT the studio's v2 clone (a private
+game repo, another folder). Points Claude at the v2 clone's research workflow so the studio still learns from it.
+
+Silent when: the session already runs in the v2 clone (its project hook in .claude/settings.json handles media
+fully), no media is attached, or no v2 clone is found (V2_REPO, else ~/GitHub/v2-vault): public LihFolk users who
+are not in the studio never see it. Never writes anything; never fails the prompt.
+"""
+import json
+import os
+import sys
+from pathlib import Path
+
+TOOL = Path("research") / "Roblox Game Research" / "_tools"
+
+
+def v2_clone():
+    for cand in (os.environ.get("V2_REPO"), str(Path.home() / "GitHub" / "v2-vault")):
+        if cand and (Path(cand).expanduser() / TOOL / "upload_batch.py").is_file():
+            return Path(cand).expanduser()
+    return None
+
+
+def main():
+    try:
+        event = json.load(sys.stdin)
+    except Exception:
+        return
+    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
+    if (project / TOOL / "upload_batch.py").is_file():
+        return  # the v2 clone's own hook handles it
+    v2 = v2_clone()
+    if v2 is None:
+        return
+    sys.path.insert(0, str(v2 / TOOL))
+    try:
+        from upload_batch import attachments
+        att = attachments(str(event.get("prompt", "")), event.get("session_id"), event.get("cwd"))
+    except Exception:
+        return
+    if not (att["media"] or att["pasted"] or att["failed"]):
+        return
+    files = " ".join(f'"{p}"' for p in att["media"] + att["pasted_files"])
+    tool = v2 / TOOL / "upload_batch.py"
+    text = (f"Media attached ({len(att['media'])} file(s), {len(att['pasted'])} pasted, {len(att['failed'])} not arrived). "
+            "This session is outside the studio's v2 clone. If it is Roblox research material, follow skill "
+            f"game-research section D without being asked: duplicate check `python \"{tool}\" scan {files or '<file>'}`; "
+            f"public-safe findings go into notes in {v2} (on its task branch), anything about this game's unreleased "
+            "work stays private (`scaffold --private`, or this repo's own design notes). If it is a bug report or "
+            "unrelated, just do what the developer asked. Report only what actually succeeded.")
+    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}}))
+
+
+if __name__ == "__main__":
+    try:
+        main()
+    except Exception:
+        pass
+    sys.exit(0)
diff --git a/learning/Lessons Log.md b/learning/Lessons Log.md
index 04f4a7b..9403145 100644
--- a/learning/Lessons Log.md	
+++ b/learning/Lessons Log.md	
@@ -212,3 +212,11 @@ Entry template:
 - Evidence: after the fix, a Windows rebuild leaves `git status` clean; `test_research_index.py` 38/38 includes an order test and an LF test (2026-12-01, task #17).
 - Label: Verified
 - Promoted to: not yet
+
+### 2026-12-02: Prompt hooks see attachment paths as text, never the image itself
+- Context: making attached screenshots and videos trigger research automatically.
+- What happened: Claude Code's `UserPromptSubmit` hook input has `prompt` (text), `session_id`, `cwd` and `transcript_path`, but no image data. Cloud and app sessions save each upload as a file and put `@"<path>"` before the prompt. The CLI shows a pasted image as `[Image #N]`, with no path. Lost uploads show up as `[N attachments did not arrive]`.
+- Fix / rule: detect media from those text markers and hash the files they name. For pasted images there's no file to hash, so the duplicate check is reported as pending, never as done. Ask developers to drag files in rather than paste them.
+- Evidence: input fields and markers read from the Claude Code 2.1.334 binary (`hook_event_name:"UserPromptSubmit",prompt:`, `[Image #${n}]`, the `@"…"` upload prefix and the attachment-failure regex). `test_media_learning.py` scenarios 1 and 8 pass. Not yet confirmed with a live Windows paste.
+- Label: Partially verified
+- Promoted to: not yet
diff --git a/research/Roblox Game Research/Roblox Game Research.md b/research/Roblox Game Research/Roblox Game Research.md
index fac1f81..3cc7ef0 100644
--- a/research/Roblox Game Research/Roblox Game Research.md	
+++ b/research/Roblox Game Research/Roblox Game Research.md	
@@ -21,6 +21,9 @@ First-hand research on successful Roblox games: your recordings, screenshots and
 
 ## Screenshots uploaded in a Claude chat (phone, no PC needed)
 
+Now automatic for screenshots **and videos** from both developers, with provenance, private staging and resume after interruptions: [MEDIA_LEARNING](../../studio/MEDIA_LEARNING.md). Commands: `upload_batch.py scan | frames | scaffold [--private] | incomplete | audit | recent | intel`.
+
+
 The quickest way to add research: attach screenshots to a Claude Code chat in the Claude app (a cloud session on this repo). Nothing else is needed: Claude treats attached Roblox images as research automatically (`CLAUDE.md`); `/research-screenshots` does the same by hand. Claude fingerprints them with `_tools/upload_batch.py`, skips anything already researched (exact SHA-256 or a near dHash match against every fingerprint cited in the notes), looks at the rest, writes the findings into the notes, and opens a PR. **The images are never committed**: the repo is public. Only fingerprints and findings go in. The originals stay in the chat or on the phone; the next local session saves them into the private local intake (`~/Roblox Media Intake/`) and runs `upload_batch.py pending` to see what is still missing. Rules: skill `game-research`, section D.
 
 Use the `_inbox/` below only for media that may be public (your own gameplay recordings). Third-party posts and anything personal go through the chat or the local intake.
diff --git a/research/Roblox Game Research/_templates/Screenshot Batch.md b/research/Roblox Game Research/_templates/Screenshot Batch.md
index 35794d5..1d7bb96 100644
--- a/research/Roblox Game Research/_templates/Screenshot Batch.md	
+++ b/research/Roblox Game Research/_templates/Screenshot Batch.md	
@@ -2,23 +2,27 @@
 title: "{{title}}"
 saved: {{date}}
 verified:
-tags: [tiktok, batch, screenshots]
+tags: [tiktok, batch, screenshots, media-research]
 ---
 
 # {{title}}
 
 Back to [[TikTok Notes]] · Workflow: [[Roblox Game Research]] (*Screenshots uploaded in a Claude chat*)
 
-Screenshots uploaded in a Claude chat on {{date}}. **The images are not in this repo** (it is public). They stay in the chat, on the phone, and in the local media intake once saved there (`upload_batch.py pending`). Only fingerprints and findings live here. Personal screenshots (own profile, messages, location, notifications) get no row.
+Screenshots or videos uploaded in a Claude chat on {{date}}. **The media are not in this repo** (it is public). They stay in the chat, on the phone, and in the local media intake once saved there (`upload_batch.py pending`). Only fingerprints and findings live here. Personal screenshots (own profile, messages, location, notifications) get no row.
 
 **Duplicate check** (`upload_batch.py scan`): exact = same SHA-256; similar = dHash ≤ 6 bits; same subject from another view is judged by looking, and recorded as `same-subject:<sha256 prefix>` in *Relation*.
 
+## Provenance
+| Date | Contributor | Source | Items | Class | Analysis |
+|---|---|---|---|---|---|
+
 ## Files
 | # | Creator | Subject | Fingerprint | Relation | Outcome |
 |---|---|---|---|---|---|
 
 ## Findings
-<!-- Per creator or post: what is on screen, what the vault already says (link it), what is new. -->
+<!-- Per creator, post or video moment (with timestamps): game, mechanic, UI, VFX, progression, economy, monetization, game feel; what the vault already says (link it), what is new. Label Observed / Inferred / Verified / Unverified. -->
 
 ## Actionable knowledge
 <!-- | Finding | Status (Verified / Partially verified / Unverified) | Where it went | Skill change? | -->
diff --git a/research/Roblox Game Research/_tools/media_intake.py b/research/Roblox Game Research/_tools/media_intake.py
index 70b4e65..d57e52c 100644
--- a/research/Roblox Game Research/_tools/media_intake.py	
+++ b/research/Roblox Game Research/_tools/media_intake.py	
@@ -285,6 +285,68 @@ def ffmpeg_ok():
     return ri.ffmpeg_ok()
 
 
+VIDEO_SAMPLES = 12  # frames per video fingerprint
+NEAR_VIDEO = 8  # median per-frame dHash bits (of 64) that counts as the same footage
+
+
+def video_fp(path, samples=VIDEO_SAMPLES):
+    """Perceptual video fingerprint: a 64-bit dHash of `samples` frames spread from 3% to 97% of the duration,
+    computed from ffmpeg's 9x8 grey output (no Pillow needed). Concatenated hex, 16 chars per frame, 'x' * 16 for a
+    frame ffmpeg could not decode. Survives re-encoding, resizing, bitrate and container changes. A trimmed or
+    re-cut clip shifts the sample positions: `video_overlap` catches some of those, not all. None without ffmpeg."""
+    if not ffmpeg_ok():
+        return None
+    dur = ri.video_duration(path)
+    if not dur:
+        return None
+    out = []
+    for i in range(samples):
+        t = dur * (0.03 + 0.94 * i / max(1, samples - 1))
+        try:
+            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-vf",
+                                "scale=9:8:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True, timeout=60)
+            px = r.stdout
+        except (OSError, subprocess.TimeoutExpired):
+            px = b""
+        if len(px) != 72:
+            out.append("x" * 16)
+            continue
+        bits = 0
+        for y in range(8):
+            for x in range(8):
+                bits = (bits << 1) | (px[y * 9 + x] > px[y * 9 + x + 1])
+        out.append(f"{bits:016x}")
+    return "".join(out)
+
+
+def _frames(vfp):
+    return [vfp[i:i + 16] for i in range(0, len(vfp or ""), 16)]
+
+
+def video_distance(a, b):
+    """Median per-frame Hamming distance of two aligned video fingerprints (re-encodes of the same footage score
+    low). None when they can't be compared."""
+    pairs = [(x, y) for x, y in zip(_frames(a), _frames(b)) if "x" not in x and "x" not in y]
+    if not pairs or len(_frames(a)) != len(_frames(b)):
+        return None
+    d = sorted(hamming(x, y) for x, y in pairs)
+    return d[len(d) // 2]
+
+
+def video_overlap(a, b, near=NEAR_VIDEO):
+    """Share of a's frames that have a near frame anywhere in b (trimmed clips, highlights cut from a longer
+    recording). Evidence only: static menus and loading screens match too, so look before calling it a duplicate."""
+    fa = [f for f in _frames(a) if "x" not in f]
+    fb = [f for f in _frames(b) if "x" not in f]
+    if not fa or not fb:
+        return 0.0
+    # near-uniform frames (black, loading screens) carry no information
+    fa = [f for f in fa if f not in ("0" * 16, "f" * 16)]
+    if not fa:
+        return 0.0
+    return sum(1 for x in fa if min(hamming(x, y) for y in fb) <= near) / len(fa)
+
+
 # --------------------------------------------------------------------------- relevance
 def game_names():
     try:
@@ -328,7 +390,11 @@ def scan(budget_s=300, max_files=None, sources=None, out=print):
                 continue
             c = cache.get(key)
             if c and c["size"] == st.st_size and c["mtime"] == int(st.st_mtime) and c["id"] in reg:
-                continue  # unchanged since the last run
+                e = reg[c["id"]]
+                never_tried = e.get("video_fp") in (None, "pending: ffmpeg not installed")  # absent: scanned before video_fp
+                if e.get("kind") == "video" and never_tried and ffmpeg_ok():  # ffmpeg arrived after the first scan
+                    e["video_fp"] = video_fp(p) or "pending: ffmpeg could not read it"  # tried once, not on every scan
+                continue  # otherwise unchanged since the last run
             if (time.time() - start > budget_s) or (max_files is not None and done >= max_files):
                 complete = False
                 break
@@ -396,7 +462,7 @@ def fingerprint(p, size, reg):
     elif k in ("doc", "code") and size <= 2_000_000 and ext != ".pdf":
         extra["text_norm"], extra["shingles"] = text_shingles(p)
     elif k == "video":
-        extra["video_fp"] = None if ffmpeg_ok() else "pending: ffmpeg not installed"
+        extra["video_fp"] = (video_fp(p) or "pending: ffmpeg could not read it") if ffmpeg_ok() else "pending: ffmpeg not installed"
     return fid, extra
 
 
@@ -461,6 +527,12 @@ def relations(reg):
             d = image_distance(imgs[i][1]["dhash"], imgs[j][1]["dhash"])
```
