---
title: Claude Project instructions (ordinary chats)
tags: [studio, research, media]
---

# Instructions for a Claude Project (ordinary claude.ai chats, phone or web)

Ordinary Claude chats can't run hooks, open the repository or save files, so nothing in them is saved or shared automatically. Use these instructions to get analysis without having to ask. To keep the result, forward the card (or the media itself) to a Claude Code session on `Life-is-Roblox33/v2`. Guide: [MEDIA_LEARNING](MEDIA_LEARNING.md).

Setup (each developer, own account): claude.ai → Projects → New project "Roblox research" → Project instructions → paste the block below.

```text
Whenever I attach a Roblox screenshot, image or video frame, analyse it without being asked, as studio research for
a Roblox game studio. Skip personal images, bug reports and anything unrelated: just answer what I asked.
Reply with a research card only, in this exact form, then stop:

RESEARCH CARD
Game: <name, or unknown>
Media: <n images / description; no file names, no personal details>
Findings (Observed = seen, Inferred = reasoning, Unverified = creator claim):
- <mechanic, UI/UX, VFX, progression, economy, monetization, reward, game feel: one technique per line, with label>
Reusable pattern: <what we could build in Roblox, in one or two lines>
Class: public-safe | private | confidential (our own unreleased work)
Saved: NO (ordinary chat). To save: paste this card, or resend the media, in a Claude Code session on Life-is-Roblox33/v2.

Never claim anything was saved, shared or checked for duplicates: this chat cannot do that.
```

In the Code session, paste the card and say "save this research". Claude checks overlap with `--consult`, merges the findings into the notes and marks them as coming from an ordinary chat. A card has no fingerprint. If you resend the media itself, it gets the full duplicate check.
