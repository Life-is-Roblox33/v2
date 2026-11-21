---
title: Grow a Monster - Changelog
tags: [grow-a-monster, changelog]
---

# Grow a Monster — Changelog

Back to [[README]] · Test log: [[TESTING-v0.5]]

## v0.5 (2026-11-20/21, branch `grow-a-monster-overhaul`)

**Verified in Studio on 2026-11-21:** smoke 14/14, loop 10/10, stealth 5/5, 2-player multi 13/13, lint new 0, 263 offline checks. What still needs a human or a phone: [[TESTING-v0.5]].

### Added after the first Studio run (2026-11-21)
- **Sneaky Shoes** at the Backpack Stand (R key): Soft Slippers / Ninja Socks / Cloud Boots (4K / 30K / 200K) make the Gardener take ×1.25 / ×1.5 / ×1.8 longer to catch you. A coin sink for the stealth loop (coins had no use after the Giant Lunchbox). Saved as `Shoes` (additive, default 1).
- Objectives: 3 Shoes steps and a Size 5K step (16 total). Objectives 1–5 are unchanged.
- **Fixed (v0.4 bug):** the monster hopped ~10 studs over and over while you stood still.
- **Fixed:** other players' Snack Bush prompts stayed enabled on your screen (found by the 2-player test).
- Snack Bush moved out of the spawn camera (mirrors the crate); lanterns moved off the crate and bush.
- Stealth edge glow starts at the real screen edge; no "Too far! Go home" inside the Grove.
- Tests: `multi` 2-player suite with a Studio-only client probe, a smoke check for the hop bug, and `tests/economy.luau` (economy model).

### Core loop
- **FEED throws your whole stack** as one quick volley (0.22 s apart) instead of one press per snack. Each snack after the first in a volley is worth +10% (up to +100%), so carrying more past the Gardener pays. "COMBO xN!" pops over the FEED button, and the gulp pitch rises along the combo. Your best combo is saved (`BestCombo`).
- **Plant cooldowns are per player.** Before, one player shaking a plant emptied it for the whole server, so 8 players shared one Golden Melon every 150 s. Now each player has their own regrow timer, and each client hides only the fruit that player picked. Golden Melon regrow went from 150 s to 90 s (per player).
- **Stealth you can read.** A "HE SEES YOU!" meter fills while the Gardener watches you carry snacks, the screen edges glow coral, and a "HIDDEN in the grass" chip shows in tall grass. Catch time went from 0.35 s to 0.8 s, because 0.35 s was shorter than a reaction.

### First 60 seconds
- **Your own Snack Bush on your plot** (safe, owner-only, 3 apples per shake, 30 s regrow). Objective 1 now reads "Shake your snack bush, then feed your monster!", and the guide line points at the bush. Before, the first feed needed a walk to the Grove (30–50 s on far plots).
- Shake feedback: the plant wiggles and drops leaves, and you get a toast like "+3 Apples! Now feed your monster."
- Getting caught now shows your snacks bursting off you and jolts the camera, with a shorter message.

### Progression
- **12 objectives** (was 5): combos, the Snack Sack and the Giant Lunchbox (previously nothing pointed at them), 3 Golden Melons, and Size 1K and 10K for Wings and the Crown. After those, 3 repeat objectives take turns (was one "feed 10" forever). Objectives 1–5 keep their type and goal, so v0.4 saves land on the same step.
- **Next look on the HUD:** the Size card shows "Next: Bow at 100" with a progress bar.
- An objective completed: sparkles on your monster as well as confetti.

### UI and mobile
- Objective card 300 → 270 px wide, so it clears the stats chips on small landscape phones. Objective texts are 8 words or fewer (this is a test check).
- FEED button colour: the "too far" check ran every 0.25 s and erased the empty-hands dimming. One function now decides the colour.
- Input: F and R2 always try to feed (you get a hint when your hands are empty); a mouse click only feeds when you carry something. This also removes the deprecated `Enum.KeyCode.Unknown` comparison.

### Fixes and performance
- Golden Melon crumbs are gold (they were red Apple crumbs).
- Thrown food scales with the companion's scale range (it used the old v0.2 blob's, so it barely grew).
- Guide line: the Backpack Stand position is found once (it scanned every part in the Grove every frame during objective 3), and the nearest plant is picked 5×/s instead of every frame.
- A feed volley can never leave a player stuck: it runs in a `pcall`, and the busy flag is always cleared.

### Code and tests
- `Shared/Rules.luau`: income, capacity, objectives, combo, rewards, offline earnings and next look as pure functions, used by the server and the HUD.
- `tests/run.luau` (Lune, offline): compiles every script; checks config (objective chain, combo goals vs backpack owned by then, v0.4 index stability, 8-word texts, sound ids, plants, plot bush); checks Rules maths; checks save migration (v0.4 save keeps everything and gains `BestCombo`, bad values cleaned, newer versions refused).
- `server/Tests.luau` + `rbxtest.json`: Studio suites `smoke`, `loop` (bush → volley → growth/combo/objective/cooldown, owner-only bush) and `stealth` (meter rises, catch after the grace time, empty hands ignored, grass sets Hidden). They only run under rbxtest in Studio, and `loop` refuses to touch a real DataStore save.

### Save data
- One additive field, `BestCombo` (default 0, filled by `migrate`). Schema version is still 1. Rollback-safe: v0.4 servers keep unknown keys untouched.
