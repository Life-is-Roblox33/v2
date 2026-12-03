---
title: Lessons Log
tags: [learning, log]
---

# Lessons Log

Newest first. Format and rules: [[Learning Workflow]]. Recurring ones: [[Recurring Mistakes]].

Entry template:
```
### YYYY-MM-DD: short title
- Author: <github login> (+ Claude)
- Context: what I was doing
- What happened:
- Root cause:
- Fix / rule:
- Evidence: (command + result, test report, commit, doc link)
- Label: Verified | Partially Verified | Unverified
- Promoted to: (SYMPTOMS line, rule, lint, skill, or "not yet")
```

### 2026-12-01: GitHub's issue list lags behind writes
- Author: username34577 (+ Claude)
- Context: first real use of Issues: `studio.py drill setup`, run twice to prove it idempotent.
- What happened: the second run didn't see the four issues the first had just created and made duplicates (#10-13, closed); `tasks` also listed a just-closed issue as open.
- Root cause: list endpoints are eventually consistent; a GET by number is current.
- Fix / rule: never dedupe or lock on a freshly read list alone. `drill setup` also probes the next numbers by GET; `claim` re-checks the ticket order ~4 s after assigning and undoes itself if it lost.
- Evidence: issues #10-13 (closed as duplicates); `test_claim_race.py` stale-read case: 40/40 double holders without the second look, 40/40 single holder with it.
- Label: Verified
- Promoted to: test_claim_race.py (CI); WORKFLOW.md

### 2026-12-01: a rename hides the deleted path from `git diff --name-only`
- Author: username34577 (+ Claude)
- Context: adversarial test of the main-branch guard (notes-only commits).
- What happened: `git mv games/x/Main.luau learning/Main.md` on main was accepted as a notes-only commit, deleting game code.
- Root cause: rename detection reports only the new path.
- Fix / rule: path policies diff with `--no-renames`.
- Evidence: reproduced in a temp repo (commit exit 0); after the fix `test_studio.py` check "moving game code into a notes folder on main refused" passes (54/54).
- Label: Verified
- Promoted to: test_studio.py (CI)

### 2026-12-01: "check, then assign" task claims race
- Author: username34577 (+ Claude)
- Context: adversarial review of `studio.py claim` before merging the collaboration PR.
- What happened: with both claimants past their checks before either wrote, 40/40 runs ended with two assignees (GitHub allows several).
- Root cause: read-then-write with no ordering point.
- Fix / rule: claim by posting a marked comment and reading the comment stream back; the earliest live marker from a studio developer wins; the loser deletes its marker and stops.
- Evidence: `python dev/studio/test_claim_race.py` 8/8 (40/40 races, one holder); the old code against the same fake: 40/40 double holders.
- Label: Verified (fake GitHub; real GitHub untested because Issues are disabled)
- Promoted to: test in CI (studio-checks.yml)

### 2026-12-01: plugin skill changes don't reach the other developer without a version bump
- Author: username34577 (+ Claude)
- Context: checking that both developers load the same skills.
- What happened: after editing a skill in the marketplace folder, `claude plugin update lihfolk@lihfolk` said "already at the latest version (2.5.0)" and the cache kept the old file; after bumping to 2.5.1 the new file arrived.
- Root cause: Claude Code caches installed plugins per version.
- Fix / rule: any change under skills/, agents/, commands/, hooks/ bumps `.claude-plugin/plugin.json`; after pulling, run `claude plugin marketplace update lihfolk` + `claude plugin update lihfolk@lihfolk` and restart.
- Evidence: isolated CLAUDE_CONFIG_DIR test; cache folders 2.5.0 (old name) and 2.5.1 (probe name).
- Label: Verified
- Promoted to: `checks.py plugin-version` in CI on PRs; `studio.py start` warns when the installed version is behind

### 2026-12-01: copying a third-party skill folder can drop its licence file
- Author: username34577 (+ Claude)
- Context: onboarding installs the external roblox-vfx skill.
- What happened: its LICENSE.txt is at the source repo root, outside `skills/roblox-vfx`, so copying the folder alone loses it; the licence requires keeping it with copies.
- Fix / rule: onboarding copies `license_files` from `studio/external-skills.json` and pins the source commit.
- Evidence: listing of github.com/1nird/roblox-vfx-v2 at b2a2a1d; CI job "Onboarding install (Windows)" checks LICENSE.txt is present.
- Label: Partially Verified (layout verified; the Windows install job result is recorded in the PR)
- Promoted to: onboarding-install.yml check

### 2026-12-01: generated files rewritten with only a new date (research hook, consistency report)
- Author: username34577 (+ Claude)
- Context: auditing hooks before adding a second developer.
- What happened: the SessionStart research hook rewrote 5 game notes and research-index.json on the first session of a new day with nothing new; `consistency.py --strict` rewrote its report with only the date.
- Root cause: generated text embeds today's date and is written whenever the text differs.
- Fix / rule: research_index.py now compares ignoring the date stamp (`same_ignoring_date`) and has `RESEARCH_HOOK=readonly|off`. consistency.py not changed yet: restore its report when only the date changed.
- Evidence: before: 6 files modified on a repo copy after `--hook session`; after: 0. `test_research_index.py` 38/38 (new checks "rerun on a later day leaves date-only output alone", "readonly session hook writes nothing").
- Label: Verified
- Promoted to: Recurring Mistakes row "Committing files a check rewrote" (count 3); enforced for the research hook by its self-test in CI (studio-checks.yml)

### 2026-12-01: `git status --porcelain` output must not be stripped
- Author: username34577 (+ Claude)
- Context: studio.py listing changed files.
- What happened: the first changed file came out as `claude/settings.json` instead of `.claude/settings.json`.
- Root cause: `.strip()` on the whole output removed the leading space of the first ` M path` line, so slicing `[3:]` cut the path.
- Fix / rule: never strip porcelain output; parse lines with `porcelain_path()`.
- Evidence: `python dev/studio/test_studio.py` check "porcelain path keeps its first letter".
- Label: Verified
- Promoted to: test_studio.py (enforced in CI)

### 2026-11-21: client state set on ChildAdded misses children that replicate later
- Context: Grow a Monster v0.5, per-player plant prompts (Plants.luau), 2-player rbxtest.
- What happened: player 2's client showed an enabled prompt on player 1's Snack Bush.
- Root cause: `track()` ran on the folder's ChildAdded; the prompt under the model hadn't replicated yet, so it kept its default `Enabled = true`.
- Fix / rule: re-apply client state on the model's `DescendantAdded` (deferred).
- Evidence: `test-reports/grow-a-monster/20261121-000333-multi.json` FAIL, then `20261121-000444-multi.json` PASS.
- Label: Verified
- Promoted to: SYMPTOMS.md (Remotes, networking and replication); multi suite check (enforced)

### 2026-11-21: follower NPC hop loop from a stuck check with no arrival band
- Context: first hands-off Play session of Grow a Monster v0.5 (the bug dates from v0.4).
- What happened: with the player standing still, the companion jumped about 10 studs every couple of seconds and was framed behind the objective card.
- Root cause: MoveTo stopped just outside `stand`, so the "moved < 0.4 studs → jump, then teleport" stuck logic fired forever.
- Fix / rule: arrival band (`dist <= stand + 3` counts as arrived, and resets the stuck timer).
- Evidence: server samples of bounding-box bottom 0.18 → 10.42 → 7.17; after the fix `smoke` reports 0 studs over 4 s.
- Label: Verified
- Promoted to: SYMPTOMS.md (Physics, movement); `smoke` check "stays on the ground while you stand still" (enforced)

### 2026-11-21: screenshots right after Play starts can be stale or pre-load
- Context: checking the spawn view with `screen_capture`.
- What happened: a capture "12 s" into play showed 1 coin and no monster; 20 s later the same view showed 33 coins and the monster.
- Root cause: the capture came from before meshes loaded (the HUD still showed the first second's numbers).
- Fix / rule: before trusting a screenshot, check a live number in it (coins, size) against elapsed time, and confirm with `execute_luau` positions.
- Evidence: captures first60_fix_t12 vs first60_fix_t30 in this session.
- Label: Partially Verified (cause inferred from the HUD numbers)
- Promoted to: not yet

### 2026-11-21: make_review needs the Rokit tools on PATH
- Context: building the review packet after `rokit install`.
- What happened: `make_review.py` reported "lint tools missing" although `lint.py` worked in the same shell session.
- Root cause: the shell that ran it did not have `~/.rokit/bin` on PATH (a fresh shell; Rokit's PATH change applies to new terminals).
- Fix / rule: open a new terminal after `rokit self-install`, or `export PATH="$HOME/.rokit/bin:$PATH"`.
- Evidence: same command gave NEEDS EVIDENCE without it and READY FOR APPROVAL with it.
- Label: Verified
- Promoted to: not yet

### 2026-11-20: Roblox game modules can be unit-tested offline with Lune
- Context: Grow a Monster v0.5 overhaul, no Studio open.
- What happened: Config, Rules and Data's save migration needed tests without Studio.
- Root cause: (technique) the modules use only Roblox datatypes plus `script.Parent`/`game:GetService` requires.
- Fix / rule: load each module with `luau.load(source, { environment = env })`. Give `env` the `@lune/roblox` datatypes, a `script.Parent` proxy that maps to file paths, a fake `game` whose services are stubs, and a no-op `task.spawn` so autosave loops never start. See `games/grow-a-monster/tests/run.luau`.
- Evidence: `lune run games/grow-a-monster/tests/run.luau` gives 229 passed, 0 failed. A planted syntax error and a bad config value gave 3 FAIL.
- Label: Verified
- Promoted to: not yet (candidate for `dev/` as a shared runner if a second game needs it)

### 2026-11-20: `rokit install` can't finish from an agent shell
- Context: installing the lint toolchain (`dev/lint/README.md`) on the laptop.
- What happened: `rokit install` stopped with "The following tool has not been marked as trusted: JohnnyMorganz/luau-lsp". The shell has no stdin, so the trust prompts can't be answered.
- Root cause: Rokit asks for a one-time interactive trust per tool, by design.
- Fix / rule: the owner runs `rokit install` once in a real terminal and answers the prompts. Agents must not skip the trust check.
- Evidence: Rokit 1.2.0 self-installed to `~/.rokit`; `rokit install < /dev/null` gave the error above.
- Label: Verified
- Promoted to: not yet (proposed one line for `dev/lint/README.md` setup)

### 2026-11-20: Python edits on Windows turn LF files into CRLF
- Context: patching Luau files with short Python scripts.
- What happened: `git add` warned "CRLF will be replaced by LF" for every patched file. The commit diff stayed small because `core.autocrlf=true` normalises it.
- Root cause: Python's text mode writes `
` as `
` on Windows.
- Fix / rule: open with `newline=""` and keep the file's own line ending.
- Evidence: commit 45c2b50 warnings; `git show --stat` showed only the real changes.
- Label: Verified
- Promoted to: not yet

### 2026-11-20: luau-lsp gives false "Unknown require" errors unless it runs from the project folder
- Context: first Roblox type check of VFX Lab with luau-lsp + a Rojo sourcemap.
- What happened: run from the repo root, every `require(ReplicatedStorage...)` came back as `Unknown require` (14 false errors).
- Root cause: sourcemap paths are relative to the Rojo project folder.
- Fix / rule: generate the sourcemap and run `luau-lsp analyze` with the project folder as the working directory. `dev/lint/lint.py` does this.
- Evidence: same files, repo root 14× "Unknown require" vs project folder 0.
- Label: Verified
- Promoted to: `dev/lint/lint.py` (enforced)

### 2026-11-20: rbxtest passed a run where a check silently disappeared
- Context: writing self-tests for `rbxtest.py save`.
- What happened: a check that was PASS in the previous run and missing from the new one gave exit 0; a completed run with zero results also gave exit 0.
- Root cause: `compare` reported MISSING checks but only PASS→FAIL counted as a regression.
- Fix / rule: a vanished PASS check and an empty completed run now exit 1.
- Evidence: `python dev/rbxtest/test_rbxtest.py`: 2 failures before the fix, 9/9 OK after.
- Label: Verified
- Promoted to: `dev/rbxtest/rbxtest.py` + CI self-test (enforced)

### 2026-11-20: platform numbers change; check the docs, not the vault, before quoting them
- Context: TikTok favorites review.
- What happened: the vault said the Kids and Select entry threshold was 250 highly engaged players; the docs page said 100.
- Root cause: the number was lowered after the note was written.
- Fix / rule: before quoting a policy number (fees, thresholds, rates), open the official page and record the date read.
- Evidence: create.roblox.com/docs/production/publishing/kids-and-select, read 2026-11-20; vault fixed in commit 8c03f6a.
- Label: Verified
- Promoted to: not yet (needs a second occurrence for [[Recurring Mistakes]])

### 2026-11-20: tools that run checks also rewrite tracked files
- Context: committing the TikTok research.
- What happened: running `consistency.py` rewrote `_tools/reports/consistency.md` (date only), which would have gone into an unrelated commit.
- Fix / rule: after running vault checks, `git status` and restore generated reports that only changed their date before committing.
- Evidence: commit 8c03f6a excludes it after a reset.
- Label: Verified
- Promoted to: [[Recurring Mistakes]] (the agent-work review checks it)

### 2026-11-20: TikTok starts answering 403 after ~150 fast page fetches
- Context: pulling transcripts for 3 creators in a row.
- What happened: after ~140 detail fetches in a few minutes, profile and video pages returned "Access Denied" for about 10–15 minutes.
- Fix / rule: fetch in batches of 3 with a pause, and do one creator per batch.
- Evidence: 403 on @palm_dev and @bbstudios4 pages right after the @momentumcash batch (2026-11-19); the 80-favorites batch at 3-per-0.7 s finished with no 403.
- Label: Partially Verified (the exact limit is unknown)
- Promoted to: not yet

### 2026-11-20: Obsidian wiki links can't point at folders
- Context: TikTok notes linking to vault sections.
- What happened: `21 LihFolk UI Design System` and `47 Game Feel and Juice` are folders, so the links were dead.
- Fix / rule: link a note inside the folder, or write the folder name in backticks.
- Evidence: link checker over `research/TikTok Notes` reported them; 0 dead links after the fix.
- Label: Verified
- Promoted to: not yet

### 2026-12-01: Python sorts Windows paths without case, so generated files churn
- Context: `research_index.py` ran as a SessionStart hook on Windows; CI generates the same files on Linux.
- What happened: `sorted(Path.glob(...))` compares `WindowsPath` without case, so "Steal An Egg" and "Steal a Brainrot" swapped places on every Windows session. `research-index.json` was dirty on `main` before any work started, and both developers would have had to resolve the same merge conflict again and again. `write_text` on Windows also wrote CRLF into `media-registry.json`.
- Fix / rule: sort paths with `key=lambda p: p.as_posix()` (case-sensitive, the same on every OS) and write generated files with `newline="\n"`.
- Evidence: after the fix, a Windows rebuild leaves `git status` clean; `test_research_index.py` 38/38 includes an order test and an LF test (2026-12-01, task #17).
- Label: Verified
- Promoted to: not yet

### 2026-12-02: Prompt hooks see attachment paths as text, never the image itself
- Context: making attached screenshots and videos trigger research automatically.
- What happened: Claude Code's `UserPromptSubmit` hook input has `prompt` (text), `session_id`, `cwd` and `transcript_path`, but no image data. Cloud and app sessions save each upload as a file and put `@"<path>"` before the prompt. The CLI shows a pasted image as `[Image #N]`, with no path. Lost uploads show up as `[N attachments did not arrive]`.
- Fix / rule: detect media from those text markers and hash the files they name. For pasted images there's no file to hash, so the duplicate check is reported as pending, never as done. Ask developers to drag files in rather than paste them.
- Evidence: input fields and markers read from the Claude Code 2.1.334 binary (`hook_event_name:"UserPromptSubmit",prompt:`, `[Image #${n}]`, the `@"…"` upload prefix and the attachment-failure regex). `test_media_learning.py` scenarios 1 and 8 pass. Not yet confirmed with a live Windows paste.
- Label: Partially verified
- Promoted to: not yet
