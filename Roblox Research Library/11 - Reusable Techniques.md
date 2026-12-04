# 11 · Reusable Techniques (pattern cards)

Short cards to pull into any game. Each one gives the **problem → technique → when → when NOT → Roblox implementation → source**. Code lives in the vault notes and the worked builds (see `12 - Implementation Examples.md`).

---

### Card: Server-authoritative action
- **Problem:** players cheat by firing remotes with fake values.
- **Technique:** the client sends intent only ("open can #3"). The server checks ownership, distance, cooldown and rate, then computes the result.
- **When:** every action that affects currency, items or wins. **When not:** cosmetic-only effects.
- **Roblox:** a typed remote module (Blink or Zap, or a thin wrapper) with `t` runtime checks and a per-player rate limiter.
- **Source:** *[[Server Authority and Validation]]*, *[[Remote Abuse Patterns and Rate Limiting in Practice]]*.

### Card: Batched clicks
- **Problem:** clicker games send hundreds of remotes per second.
- **Technique:** count clicks on the client and send a batch every interval; the server caps clicks per second.
- **When:** any tap, click or collect spam verb. **When not:** precise single actions (a parry), which need timestamps instead.
- **Source:** *Teardown - Tap Simulator REBORN*.

### Card: Honest reveal
- **Problem:** spin or open animations feel rigged.
- **Technique:** the server rolls first; the client animates toward the known result, using only items that could actually drop, with "tells" based on the real result. Bigger rarity means more effect layers.
- **When:** cases, eggs, rolls, crates. **When not:** never fake a near-miss to tempt players.
- **Source:** *[[Reward Moments and Celebrations]]*; *Teardown - Sol's RNG*.

### Card: Drop table as data, with odds worked out from it
- **Technique:** one versioned table per source; the displayed odds come from that same table and update live for luck boosts.
- **Source:** *[[Drop Tables Rarity and Pity Systems]]*, *[[Genre Playbook - RNG and Collection Games]]*, *[[Paid Random Items and Odds Disclosure in Practice]]*.

### Card: Pity counter
- **Problem:** unlucky players never get the rare thing.
- **Technique:** a counter per player and tier guarantees the drop after N misses, or grants fragments toward it.
- **When:** long chases. **When not:** cheap common loops, where pity just adds clutter.
- **Source:** *[[Rarity Ladders and Drop Pacing Math]]*.

### Card: Rebirth (prestige)
- **Technique:** reset soft progress for a permanent multiplier or points. The multiplier grows geometrically, slightly below cost growth, and a second layer is planned. Keep everything paid for with Robux. One shared maths module for the UI and the server.
- **Source:** *[[Rebirth and Prestige System End to End]]* (full code); *[[Progression and Pacing Design]]*.

### Card: Server-timed daily reward
- **Technique:** use the server's `os.time()`; on a claim, **mark it, save, then pay**; scale rewards to the player's stage; allow a grace window for streaks.
- **Source:** *[[Daily Rewards System End to End]]*, *[[Retention and Return Hooks]]*.

### Card: Shared world timer
- **Technique:** an event or stock rotation calculated from UTC time in a shared module, so every server agrees, with a visible countdown.
- **When:** to gather players at moments and give them reasons to return. **When not:** a tiny game with 1–2 servers might feel empty at event time; check how many players are on.
- **Source:** *[[Live Ops Events and Updates]]*; *Case Study - Blox Fruits*; *Case Study - Grow a Garden*.

### Card: Public rare moment
- **Technique:** the server announces rare results to everyone (chat message, banner, a world beam over the player), throttled so it doesn't spam.
- **Source:** *[[Social Design and Multiplayer Play]]*; *[[Notification and Toast Systems]]*.

### Card: Pop-up gate
- **Technique:** every automatic pop-up asks one gate: not in the first minutes of a first session, at most one per join, never on top of a death screen or tutorial.
- **Source:** *[[Notification Queues and Limits]]*, *[[HUD Design]]*, *[[Discovery and the Algorithm]]*.

### Card: Onboarding funnel
- **Technique:** log each step on the server, forward-only, under a versioned funnel name; check the drop-offs weekly.
- **Source:** *[[Measuring Onboarding - Funnels, Drop-off and A-B Tests]]*.

### Card: Lobby and matches
- **Technique:** a lobby place, a queue, a reserved server for each match (`TeleportOptions.ReservedServerId`), teleporting groups, a run record so late teleports go back to the lobby.
- **Source:** *[[Reserved and Private Servers in Practice]]*, *[[Matchmaking Queues with MemoryStore]]*, *[[Parties and Group Teleports]]*.

### Card: Round cleanup
- **Technique:** everything a round creates goes into one folder or Trove, which is destroyed at round end; check memory stays flat across 50 rounds.
- **Source:** *Teardown - Natural Disaster Survival*; *[[Round-Based Minigame Loop End to End]]*; Repo: Trove or Janitor.

### Card: Odds and purchase compliance check
- **Technique:** before publishing, check every random system for money paths (direct, indirect, boosts); show odds; honour the policy flags on the server; one `ProcessReceipt` owner.
- **Source:** *[[Paid Random Items and Odds Disclosure in Practice]]*, *[[Developer Products and ProcessReceipt]]*, skill `roblox-monetization-compliance`.
