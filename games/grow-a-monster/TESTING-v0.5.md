---
title: Grow a Monster - v0.5 Test Log
date: 2026-11-20
tags: [testing, grow-a-monster]
---

# Grow a Monster — v0.5 Test Log (2026-11-20)

Changes: [[CHANGELOG]] · Previous: [[TESTING-v0.4]]

**Studio was not open during this session** (`list_roblox_studios` returned no instances), so everything here is offline validation. Nothing in v0.5 has been seen running yet.

## Verified offline

| Check | Command | Result |
|---|---|---|
| All 25 scripts compile (Luau syntax) | `lune run games/grow-a-monster/tests/run.luau` | PASS |
| Config, Rules maths, save migration (229 checks) | same | 229 passed, 0 failed |
| The runner catches failures | planted a syntax error and `CaughtGrace = 0.3` | 3 FAIL reported, then removed |
| Rojo project builds (incl. TestHarness mapping) | `tools\rojo.exe build games/grow-a-monster/default.project.json -o <tmp>.rbxl` | PASS |

## Not run: needs the repo's lint toolchain

`python dev/lint/lint.py` (selene, luau-lsp type checks, StyLua) could not run: Rokit is installed in `~/.rokit`, but the four tools need a one-time interactive trust. Run `rokit install` in the repo folder and answer yes for each tool. Until then, **type errors that Luau's compiler doesn't catch** (wrong field names, nil misuse) are unchecked.

## Needs Studio (in order)

1. `/rbx-test grow-a-monster` runs `smoke`, `loop` and `stealth` (written, never run). Run with "Enable Studio Access to API Services" **off** so `loop` runs on a temporary profile.
2. Hands-on, first 60 s: spawn → bush prompt visible beside you → shake → "+3 Apples" toast → FEED → volley, combo pops, objective 1 done in about 10 s.
3. Plot bush placement: plot-local (-12, -16), turned 35°. Check that it doesn't clip the stepping stones, the lanterns (Size 50 decor) or the camera at spawn, on several plots.
4. Stealth feel: meter, edge glow, HIDDEN chip readable; 0.8 s grace not too easy. Tune `Config.Grove.CaughtGrace`.
5. Volley feel: 0.22 s interval with hops every other snack; the monster facing; FoodFlight at max scale.
6. Two players: both shake the same Golden Melon (each gets one; the fruit stays visible for the other); someone else's bush refuses with a toast; plot reuse after a player leaves gives the new owner a ripe bush.
7. Phone emulator: objective card (270 px) vs stats chips; combo label vs the "Too far" label; seen meter vs toast (y 160 vs 96–154).
8. StreamingEnabled: if the place streams, check that fruit hidden before a plant streamed in still hides (Plants.luau applies state when a plant model arrives, not when its parts stream in later).
9. Sound: `Config.Sounds.Spotted` is empty on purpose (no id was verified). Pick a Creator Store id in Studio.
