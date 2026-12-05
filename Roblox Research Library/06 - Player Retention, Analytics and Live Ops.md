# 06 · Player Retention, Analytics and Live Ops

Covers knowledge sections **6 Player Retention, 13 Analytics and Player Behavior, and 14 Game Launch and Live Operations**.

## The 20 most important retention techniques

### First session (most players who quit do so here)
1. **Control within about 10 s of joining, no unskippable cutscene.** *[[First-Time User Experience and Onboarding]]*; *[[Core Loops and Session Design]]* (the reference project cut its 27-second intro).
2. **Teach by doing: one line, one target, one pointer.** No walls of text. Teach the core loop first and everything else when it becomes relevant. *[[First-Time User Experience and Onboarding]]*; *[[Tutorial Step Design Patterns - Teach by Doing]]*; video *Can we Improve Tutorials…* [K].
3. **No pop-ups in the first minutes of a first session.** *[[Discovery and the Algorithm]]*.
4. **A moment of joy at the end of the tutorial, then a chain of next goals.** *[[First-Time User Experience and Onboarding]]*.
5. **The first memorable moment within 5 minutes** (a rare pull, a boss, a funny event). *Case Study - 99 Nights in the Forest*.
6. **Measure the first session as a funnel**, step by step, logged on the server and forward-only. A new funnel version whenever the steps change. *[[Measuring Onboarding - Funnels, Drop-off and A-B Tests]]*; video *Tracking funnel and economy events* (Roblox Creators).

### Coming back (day 2 to 7)
7. **Something is "ready" on every join** (a reward, a grown crop, a finished timer), but never more than one automatic pop-up at a time. *[[Retention and Return Hooks]]*.
8. **Daily rewards and streaks, timed by the server.** Use the server's `os.time()`, never the client's clock. Mark the claim and save it *before* paying out. Scale rewards to the player's progress. *[[Retention and Return Hooks]]*; *[[Daily Rewards System End to End]]*.
9. **Idle and offline progress shown on return.** *Case Study - Grow a Garden*.
10. **Shared, visible timers that bring the server together** (stock rotations, weather, boss spawns). *Case Study - Blox Fruits* ("one shared, timed stock rotation for all servers"); *Case Study - Grow a Garden*; *Case Study - Jailbreak*.
11. **Reasons to return on days 2–7 exist on purpose:** dailies, streaks, events. *[[Discovery and the Algorithm]]*.
12. **A session arc:** fast arrival, one card reminding returning players where they were, an early win, and a hook as they leave. *[[Core Loops and Session Design]]*.

### Friends (the strongest retention force: reasoning backed by the notes below)
13. **Co-play rewards:** bonuses for playing with friends and joining their server. *[[Discovery and the Algorithm]]* ("social co-play rewards"); *[[Joining Friends Parties and Private Servers]]*; RDC talk *The Power of Social* [U].
14. **A social ladder of at least three rungs:** seeing others → light interaction (emotes, gifts, trades) → shared goals (co-op, groups). *[[Social Design and Multiplayer Play]]*.
15. **Co-op roles give friends a reason to come together.** *Case Study - 99 Nights in the Forest*; GDC *Game Design Patterns for Building Friendships* [K].

### Long term
16. **Seasons and limited-time events on a calendar**, with real end dates and honest "returning" labels. *[[Event Calendars and Content Planning]]*; *[[Limited-Time Offers - Design and Ethics]]*; GDC *Designing Path of Exile to Be Played Forever* [K].
17. **A fixed, announced update slot** (e.g. every Saturday). *Case Study - Pet Simulator 99*.
18. **Collections and indexes with a clear "done"** for each area. *Case Study - Fisch*.
19. **Remove frustration before adding content:** quick respawn, undo, settings, autosave indicator, skippable tips. *[[Top 25 QoL Wins by Effort]]*; *[[QoL Audit Checklist]]*.
20. **Every death or loss shows a one-line cause and counter.** *Case Study - Doors*.

### Added from watched talks [W] (see `14`)
- **Friends ≈ 2× longer sessions; days 1–7 are the friend-making window** (RDC 2024 *Power of Social*, Roblox figures).
- **Keep day one simple forever; gate depth behind quests and areas** (Onett, Bee Swarm). Don't make early content irrelevant by rushing players to new updates.
- **Onboarding is a few minutes long, with quick early level-ups and a tease of long-term goals,** ending with a celebration and a clear next step (Roblox *Onboarding Essentials*).

## Analytics (how to know what's working)
- **A/B tests, not before-and-after comparisons.** Run them 14+ days (30+ for new-player monetization), start risky changes at about 10%, segment surprising results, and reject wins that hurt the experience (RDC 2025 *Analytics and Experimentation*, examples from Brookhaven, Adopt Me and TDS in `14`).
- **Feature flags** so a broken feature can be switched off instantly (same talk).
- **One server-only analytics module, with every call in `pcall`.** All currency changes go through one function that logs economy events. *[[Analytics and Funnels]]*.
- **Don't put user IDs, timestamps or free text in custom fields** (too many unique values break the reports). Use one event name with a field, not one event per item. *[[Analytics and Funnels]]*.
- **Analytics events come only from published servers;** nothing shows up from Studio tests. *[[Measuring Onboarding…]]*.
- **Business metrics:** ARPDAU, payer conversion, LTV, ad payback. Read the dashboard with the Roblox docs' definitions, and save each player's first-seen day and acquisition source. *[[Unit Economics - ARPDAU, Payer Conversion, LTV and Ad Payback]]*.
- **A/B tests and experiments:** RDC 2025 *How Top Studios Use Analytics and Experimentation to Grow* [U]. Version funnels whenever you change steps.
- **Crash and error telemetry**, plus an in-game bug report button: *[[Crash and Error Telemetry]]*, *[[In-Game Bug Report Button with Automatic Context]]*.

## Launch and live ops
- **Before launch:** complete the maturity questionnaire; the store page explains how to play; custom thumbnails and icons; a review of the first 60 seconds (`first-60-seconds-review` skill, `games/_templates/FIRST-60-REVIEW.md`). *[[Policy and Age Rules 2026]]*; *[[Thumbnails Icons and Store Page]]*; *Case Study - Fisch* ("how-to-play lines in the store description").
- **Thumbnails and titles:** *[[Cross-Game Patterns - Thumbnails Icons and Titles That Get Clicks]]* (in `32 Case Studies…`); *Case Study - Pet Simulator 99* (a fixed title skeleton with one bracketed tag that changes per update); *Case Study - Steal a Brainrot* ("title contains the core verb").
- **Events:** schedules worked out from UTC time in one shared module, and claims idempotent per event ID. *[[Live Ops Events and Updates]]*.
- **Safe rollouts:** feature flags, staged rollouts, soft shutdowns on updates. *[[Feature Flags and Staged Rollouts]]*; *[[Server Shutdowns Soft Updates and Migration]]*.
- **Talk to players:** patch notes in plain words. *[[Patch Notes and Player Communication]]*.

## When NOT to (reasoning)
- Don't stack daily login, streaks, an event, a battle pass and offers in a new game. Each one adds a pop-up and a reason to feel pressured. Start with one return hook (7 or 8) plus one social hook (13), measure, then add more.
