# 12 · Implementation Examples (where the working code is)

This page doesn't duplicate code. It points to **complete, reviewed implementations already in this fork**, so there's one place to maintain each.

## Worked builds (full systems, `LihFolk Vault V2/24 Worked Builds/`)
| System | Note | Use for |
|---|---|---|
| Rebirths and prestige | Rebirth and Prestige System End to End | Promotions in the can-opening game |
| Pet hatching and followers | Pet Hatching and Following End to End | Fish followers, eggs, cases |
| Daily rewards | Daily Rewards System End to End | Return hooks |
| Shop with passes and products | Shop with Game Passes and Developer Products End to End | Store |
| Saved inventory | Saved Inventory End to End | Collections and indexes |
| Global leaderboards | Global Leaderboards End to End | Richest, rarest, highest promotion |
| Codes | Codes Redemption System End to End | Social media and update codes |
| Quests | Quest Chain System End to End | Onboarding chains, next goals |
| Rounds | Round-Based Minigame Loop End to End | Arsenists, party modes |
| Melee combat | Melee Combat System End to End | Combat games |
| Data and purchase guarantees | LihFolk Systems - Data and Purchase Guarantees | Must-read before shipping data or purchases |
| Weekend builds | Arena Shooter · Roleplay Town · Survival Gather/Craft/Place | Whole-game references |

## Genre systems (`43 Genre Systems End to End/`)
Arena rounds with teams and spectating · Horror monster chase AI · Obby checkpoints · Racing laps · Tower defense waves and placement · **Tycoon plots and droppers** (useful for per-player work stations).

## Purchases
*[[Developer Products and ProcessReceipt]]*, section 3: a correct `ProcessReceipt` (one owner, grant and mark in the same save, save then acknowledge, a purchase log, receipt trimming).

## Tests and QA
*[[Automated Testing with TestEZ and Jest-Lua]]* · *[[Dupe Hunting Test Script - Trades, Gifts, Drops and Rejoins]]* · *[[Testing Time-Based Features with a Controllable Clock]]* · *[[QA Checklists Before Release]]* · this fork's `/rbx-test <game>` command (`dev/rbxtest/README.md`).

## Library repos to read alongside (see `01`)
- **ProfileStore** (data) · **RbxUtil** (Trove, Signal, Component) · **spr** (motion) · **Blink** (remotes)
- **jecs** or **matter** (many entities) · **Fusion** or **Vide** (UI)

## Code standards (from the fork's CLAUDE.md and AGENTS.md)
- `--!strict`, StyLua formatting, `python dev/lint/lint.py` must show `new 0`.
- Score generated systems with the `quality-score` skill (8.5/10 minimum) and get an independent review before approval.
