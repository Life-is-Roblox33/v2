---
date: 2026-12-04
developer: djacheta
task: research library, can-game concept, fork setup
branch: claude/gracious-archimedes-l3247l
---

# Handoff 2026-12-04 · djacheta · research library and can-game concept

## Task
A cloud Claude Code session working in **djacheta's fork `djacheta/v22`** (forked from `Life-is-Roblox33/v2`). The owner, username34577, is out of town; djacheta is working solo in the fork. Goal: build a research library and plan the first game.

## Done (all merged into the fork's `main`)
- **PR #1:** `games/arsenists/CONCEPT.md` (future game; concept only) and `games/lifeisroblox/` (a small starter game: leaderboard coins).
- **PR #2:** `Roblox Research Library/` (00–13): ~45 checked GitHub repos, 54 confirmed YouTube videos, and the distilled principles (design, loops, retention, UI/UX, monetization, game feel), all pointing into the LihFolk vault. Ownership areas and labels for the new folders. One line in `CLAUDE.md` pointing at the library.
- **PR #3:** `games/can-game/CONCEPT.md` (the agreed plan) and `REFERENCE-NOTES.md` (Gemini's notes on minutes 0–60 of a Sardoinky gameplay video).
- **PR #4, #5:** `Roblox Research Library/14 - Watched Talk Notes.md`: Gemini notes from 9 talks (RDC retention panel, analytics and experimentation, power of social, monetization 2026, onboarding, UI/UX, Onett, GMTK).

## Decisions made with djacheta
- **First game to build: the can-opening clicker** (`games/can-game/`). The team wants *all* the features in its CONCEPT.md: 3D shared cannery, "Get Promoted" rebirths, fish followers, trading, events, an original boss character, a server boss can, Double or Nothing (in-game cash only), fish binder. Name, boss character and art style still open.
- **Arsenists** is for later.
- **Work solo in the fork for now.** Merge PRs inside `djacheta/v22`. When username34577 is back, open one PR from the fork to `Life-is-Roblox33/v2`: https://github.com/Life-is-Roblox33/v2/compare/main...djacheta:v22:main
- djacheta left the Life-is-Roblox33 GitHub organization on 2026-12-03 (on a mistaken suggestion from Claude). They need re-inviting by username34577 to push there directly.

## Verified
- `python dev/studio/checks.py all`: all ok on every PR.
- `dev/lint/lint.py`: not run (selene not installed in the cloud session). The only Luau added is the starter game in `games/lifeisroblox/`.

## Not done / next
- **Build version 1 of the can game:** a work station; buy, tap to open, fish pops out, sell. Polish the first tap. Build order is in `games/can-game/CONCEPT.md` §9.
- Set up a **local** Claude Code session on djacheta's PC with **Roblox Studio's built-in MCP** enabled, so Claude can playtest (cloud sessions can't reach Studio).
- Sardoinky video from minute 60 onward was never watched (Gemini overloaded); the user said to drop it.
- djacheta may send TikToks or videos to learn from. Links won't download in cloud sessions; file uploads or YouTube links work.

## Watch out
- **Infra files changed in the fork** that username34577 normally approves: `studio/ownership.json`, `.github/labels.json`, `CLAUDE.md`. Flag them in the PR to his repo.
- **Gemini key:** saved as a network secret on the cloud environment "v2" (header `x-goog-api-key`). The watch skill needs a placeholder `GEMINI_API_KEY` in `~/.config/watch/.env`. The default model is often overloaded (503); `gemini-3.8-flash` and `gemini-3.5-flash` worked sometimes.
- djacheta is learning: explain simply, and give Studio steps after each change.
