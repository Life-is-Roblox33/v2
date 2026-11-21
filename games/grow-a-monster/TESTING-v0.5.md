---
title: Grow a Monster - v0.5 Test Log
date: 2026-11-21
tags: [testing, grow-a-monster]
---

# Grow a Monster — v0.5 Test Log (2026-11-20 / 21)

Changes: [[CHANGELOG]] · Previous: [[TESTING-v0.4]]

## Final results (commit 7cf8658, Studio on the owner's Windows laptop, Rojo sync 28/28)

| Check | How | Result |
|---|---|---|
| Lint gate (selene, luau-lsp types, StyLua) | `python dev/lint/lint.py` | **new 0**, 9 baseline findings fixed |
| Compile + config/rules/save-migration checks | `lune run games/grow-a-monster/tests/run.luau` | **263 passed, 0 failed** (26 files) |
| `smoke` (solo) | rbxtest, StudioTestService | **14 PASS / 0 FAIL** |
| `loop` (solo) | rbxtest | **10 PASS / 0 FAIL / 1 INFO** |
| `stealth` (solo) | rbxtest | **5 PASS / 0 FAIL** |
| `multi` (2 players) | rbxtest, `ExecuteMultiplayerTestAsync(2)` + client probe | **13 PASS / 0 FAIL** |
| Console during play | `get_console_output` | No new errors. Only the known ones: DataStore off in Studio, `rbxassetid://203785492` type mismatch (from the place file) |

Reports: `test-reports/grow-a-monster/` (`latest-*.json`). The first `multi` run (20261121-000333) failed one check, then passed after the fix below.

## Bugs found in Studio and fixed

| Bug | Evidence | Fix | Verified by |
|---|---|---|---|
| Other players' Snack Bush prompts stayed enabled on your client | `multi` run 1: player 2 saw `promptEnabled: true` on player 1's bush | `Plants.luau` re-applies state when a plant's children replicate after the model | `multi` run 2: `promptEnabled: false` |
| **Monster hopped ~10 studs again and again while you stood still** (v0.4 bug) | Server samples: bounding-box bottom 0.18 → 10.42 → 7.17 → 0.78, state Freefall/Jumping | `Companion.follow`: 3-stud arrival band, so stopping just outside the stand-off no longer trips the "stuck → jump" logic | New `smoke` check: 0 studs of vertical movement over 4 s |
| Snack Bush filled the bottom-right of the spawn camera | Screenshot at spawn | Moved to plot-local (-14, -4), mirroring the crate. Size-50 lanterns moved from (±16, -6) to (±20, 2) (one also overlapped the crate) | Screenshot: crate, monster, bush read left to right |
| Stealth edge glow began below the top bar with a hard line | Screenshot while seen | Edge strips moved to their own ScreenGui with no insets | Screenshot: soft glow from every edge |
| "Too far! Go home" showed while picking snacks in the Grove | Screenshot | Hidden while `InGrove` | `farLabelVisibleInGrove=false` |

## First 60 seconds (played through the real client by script, not by hand)

1. Spawn: objective card "Shake your snack bush, then feed your monster!", guide beam to the bush, monster centre-frame on the ground.
2. Walk to the bush (19 studs, about 1–2 s) → hold E 0.6 s → 3 apples stack on your head, "+3 Apples! Now feed your monster.", badge 3/3.
3. FEED → three apples arc into the mouth, the monster turns and catches, coins fly to the counter → Size 1 → 7, objective 1 done (+40), objective 2 "Steal 6 snacks from the Snack Grove!" with the beam to the gate.

**First reward ≈ 10 s after spawn** (v0.4: 30–50 s walk first). Judged against the repo's first-60 rubric: core verb within 10 s, no popups, feedback on every action, next goal on screen.

## Economy (model, not playtest): `lune run games/grow-a-monster/tests/economy.luau`

- Combo bonus on a volley: +11% (3 snacks), +20% (5), +35% (8), +54% (12). Only a very high catch risk (20% per extra snack) makes a smaller stack the better bet, so there is no runaway hoarding. Exploit surface: the volley only uses server-held snacks, and the server re-checks every snack. One soft edge: you can shake your plot bush mid-volley to add 3 apples (worth very little).
- **Coin sink:** before Sneaky Shoes, coins had no use after the Giant Lunchbox (~15 min). Shoes (4K / 30K / 200K) give them a use until ~26 min. After that, passive income (0.1 × Size per second) still piles up coins. A lasting fix needs a rebirth-style sink: an owner decision.

## Still not verified

- **A human playing with a keyboard or a phone.** All movement and inputs were scripted (`MoveTo`, `PivotTo`, `InputHoldBegin`, firing the Throw remote). How hard the Gardener feels, and how the 0.22 s volley feels, still need real hands.
- **Phone layout:** the Device emulator can't be driven through MCP. Not checked on a small screen: objective card (270 px) vs stats chips, the seen meter vs the toast, the combo label vs the "Too far" label.
- **Sneaky Shoes in play:** the stand's second prompt (R key, offset under the backpack prompt) and the longer board text were not looked at. The grace maths is unit-tested, and `stealth` ran with level-1 shoes.
- **Saving:** API access was off, so the new `BestCombo` and `Shoes` fields were not round-tripped through a DataStore (migration is unit-tested).
- **Combo popup** ("COMBO xN!") was not captured in a screenshot.
- `Config.Sounds.Spotted` is still empty (no verified sound id).
