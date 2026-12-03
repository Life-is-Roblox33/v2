---
title: Roblox Game Research
tags: [game-research, hub]
---

# Roblox Game Research

First-hand research on successful Roblox games: your recordings, screenshots and reference images, what they show about mechanics, UI, progression and design, and which of our features they shaped. It sits on top of the knowledge already in the vault and links to it instead of repeating it.

**Start here:** [[Visual Playbook]] (what we've learned, as techniques) · [[Research Index]] (generated: every game, its status, media waiting for analysis, recent decisions) · [[Reference Log]] (which references influenced which feature)

## How it fits with the rest of the vault

| Layer | Where | What |
|---|---|---|
| **First-hand research** (this section) | `research/Roblox Game Research/Games/` | Your own captures and observations, one note per game |
| Background teardowns | LihFolk [[Top Games Case Studies Start Here]], [[Viral and Trend Teardowns Start Here]], [[High-Craft Teardowns Start Here]] | 48 written teardowns; each game note links its match automatically |
| Market snapshots | [[Top Roblox Games - Nov 2026]], [[New Roblox Hits - Design Lessons (Nov 2026)]], [[Game Ideas]] | Charts, trends, idea mixes |
| Creator and video research | [[TikTok Notes]], [[TikTok Research Index]] | Dev-advice videos |
| Our games | `games/` (e.g. [[games/snatch-the-sun/DESIGN\|Snatch the Sun]]) | Design docs; `[[Game]]` links in them count as influence |

## Screenshots uploaded in a Claude chat (phone, no PC needed)

Now automatic for screenshots **and videos** from both developers, with provenance, private staging and resume after interruptions: [MEDIA_LEARNING](../../studio/MEDIA_LEARNING.md). Commands: `upload_batch.py scan | frames | scaffold [--private] | incomplete | audit | recent | intel`.


The quickest way to add research: attach screenshots to a Claude Code chat in the Claude app (a cloud session on this repo). Nothing else is needed: Claude treats attached Roblox images as research automatically (`CLAUDE.md`); `/research-screenshots` does the same by hand. Claude fingerprints them with `_tools/upload_batch.py`, skips anything already researched (exact SHA-256 or a near dHash match against every fingerprint cited in the notes), looks at the rest, writes the findings into the notes, and opens a PR. **The images are never committed**: the repo is public. Only fingerprints and findings go in. The originals stay in the chat or on the phone; the next local session saves them into the private local intake (`~/Roblox Media Intake/`) and runs `upload_batch.py pending` to see what is still missing. Rules: skill `game-research`, section D.

Use the `_inbox/` below only for media that may be public (your own gameplay recordings). Third-party posts and anything personal go through the chat or the local intake.

## Add a reference (phone or PC)

1. Drop recordings, screenshots or reference images into `research/Roblox Game Research/_inbox/`. Tell it which game in one of three ways:
   - put the file in a subfolder named after the game: `_inbox/Grow a Garden/shop.png`
   - or name it `Game - what it shows`: `Grow a Garden - shop restock.mp4`
   - or just include the game's name or alias in the file name (`gag_mutation.png` → Grow a Garden).
2. That's it. At the start of every Claude Code session the processor files it into `Media/<Game>/` as `<date> <name>`, makes frame sheets from videos (so Claude can study them), creates a note for a new game, and updates the index. To run it yourself: `python "research/Roblox Game Research/_tools/research_index.py"`.
3. Ask Claude to analyze it ("analyze the new Grow a Garden references"). It follows the `game-research` skill: looks at the frames, writes observations into the game note's sections, cites the file names, and labels anything it didn't see itself as Verified, Partially verified or Unverified.

**Rules the processor keeps:**
- It never deletes or overwrites anything.
- Exact duplicates go to `_inbox/_duplicates/`.
- Files over 95 MB go to `Media/_large/`, which is kept out of git (GitHub refuses files over 100 MB).
- Files it can't place go to `Media/_Unsorted/`: move them into the right game folder in Obsidian and the next run follows.

## Local media intake (private, outside the repo)

**This repo is public.** Anything in `_inbox/` or `Media/` gets published when it's committed. Personal captures, phone media and anything unreviewed go through the local intake first. It lives outside git in `%USERPROFILE%\Roblox Media Intake` (or `ROBLOX_MEDIA_INTAKE`), and it's run by `_tools/media_intake.py`:

| Step | Command | What happens |
|---|---|---|
| Set up | `media_intake.py init` | Category folders (Android/PC screenshots and recordings, TikTok references, development resources, pending, processed, duplicate candidates, private) |
| Discover | `media_intake.py scan` | Hashes files in place in Game Bar captures, the Windows Screenshots folder and Roblox folders, plus Roblox-named files in Downloads and Desktop. Recordings are **referenced, not copied**. Incremental (unchanged files are never re-read), time-bounded and resumable |
| Phone | `media_intake.py phone` | Finds an Android phone in USB "File transfer" mode (no debugging or root) and lists its screenshot and screen-recording folders. `--import --since DATE` copies only those, never the camera. Without a phone it prints the manual steps |
| Review | `media_intake.py report` | Local dashboards in `_reports/`: items, exact and near duplicates, storage and a recovery proposal |
| Classify | `media_intake.py mark <id> --relevance roblox --class public-safe` | Everything starts **private** |
| Publish one image | `media_intake.py promote <id> --game "Grow a Garden"` | Copies one **public-safe** image into `_inbox/` and refuses anything else. Recordings never go to the repo; write what they show into the game note |

Duplicate detection uses SHA-256 (exact). Recordings over 64 MB get a quick fingerprint first (size plus three 4 MB samples), confirmed with a full hash only when two match. Screenshots get perceptual hashes (resized, recompressed and lightly cropped copies), and documents and code get text similarity. Similar files are reported, never deleted. Exact copies *inside* the intake folder move to `Duplicate Candidates/`; files elsewhere are never moved. Video frame fingerprints and analysis need ffmpeg (not installed by the tool).

Confidentiality classes: **public-safe** (may enter this repo after review) · **private** (studio intelligence, local or the future private repo) · **confidential** (one game's unreleased work: its private game repo only) · **sensitive** (personal or account data: never shared, never promoted).

## Consult before deciding

Before a major game-development decision (a new feature, system, economy or monetization change, UI redesign, or onboarding change), Claude must check the relevant references and log the decision. This is a rule in `CLAUDE.md`. A Claude Code hook adds the most relevant references to any prompt that looks like a design decision. Search yourself with:

```
python "research/Roblox Game Research/_tools/research_index.py" --consult "shop restock timer"
```

It searches these game notes, the market and TikTok notes, and the LihFolk teardown sections. Then add a row to the [[Reference Log]]: each row shows up on the referenced game's note under *Influenced*.

## Folders

| Path | What | Edit by hand? |
|---|---|---|
| `Games/` | One note per game (from `_templates/Game Research.md`) | Yes, above the generated block |
| `_inbox/` | Drop zone | Drop files only |
| `Media/<Game>/` | Filed recordings and screenshots; `_frames/` holds generated frame sheets | Move or rename freely |
| `Reference Log.md` | Decision → references table | Yes (add rows) |
| `Research Index.md`, `research-index.json` | Generated | No |
| `_tools/` | `research_index.py` (processor, search, hooks), `media_intake.py` (local private intake), their self-tests, `media-registry.json` (generated) | Code only |
