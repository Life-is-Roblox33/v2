# 05 · Gameplay Loops and Progression: the 20 most important techniques

Covers knowledge sections **5 Gameplay Loops** and **7 Progression and Rewards**. Numbers come from vault notes; open the note before tuning real values (per AGENTS.md, "never cite a number you only saw in a TL;DR").

## Loop structure
1. **Nested loops: seconds, minutes, sessions, weeks.** The verb (seconds) feeds an upgrade (minutes), which feeds a milestone like a rebirth or new area (sessions), which feeds seasons and events (weeks). Each layer should be visible from minute one.
   *[[Core Loops and Session Design]]* ("long loop visible in minute one"); video *Core Game Loops* (Timothy Cain).
2. **First reward within ~30 s of control; the loop completed 3+ times in 5 minutes.**
   *[[First-Time User Experience and Onboarding]]* (checklist: control within about 10 s, first verb by 30 s, first big reward by 40 s).
3. **Every output has a sink that changes the verb.** Coins should buy something that changes how you play (a faster opener, a new can), not just a bigger number.
   *[[Core Loops and Session Design]]*.
4. **One currency per loop layer, and each currency has one job.** One faucet and one sink each; merge currencies that do the same thing.
   *[[Currency Architecture - Soft Hard and Event Currencies]]*.
5. **A milestone every 5–10 minutes** in the short loop.
   *[[Core Loops and Session Design]]* (checklist).
6. **Every wall has a power number, a cheap retry and an alternative path.** Players stuck on one wall with nothing else to do will quit.
   *[[Core Loops and Session Design]]*.

## Progression curves
7. **Sawtooth time-to-next, not a smooth climb.** Time-to-next T(n) rises slowly, then drops at milestones (new area, rebirth) so effort feels rewarded. Don't match cost and reward multipliers exactly.
   *[[Progression and Pacing Design]]*.
8. **Tune the whole ladder, not the first 10 steps.** Pick a design target (e.g. "rebirth 5 after about 3 hours") and solve the curve for it.
   *[[Progression and Pacing Design]]*; *[[Pricing Curves and Upgrade Costs]]*.
9. **Rebirths: a geometric multiplier slightly below cost growth, plus a second layer planned from the start.** Without a second layer (prestige of prestige), the curve hits a wall.
   *[[Rebirth and Prestige System End to End]]*; *[[Progression and Pacing Design]]*.
10. **Rebirths should unlock features, not only reset numbers.**
    *Case Study - Pet Simulator 99*.
11. **Never reset what players paid Robux for.**
    *[[Rebirth and Prestige System End to End]]* (common mistakes).
12. **The incremental-game maths:** costs grow exponentially, production grows by multipliers, and prestige trades progress for a permanent bonus. That's the backbone of tycoon, simulator and clicker games.
    Video: *Idle Games: The Mechanics and Monetization of Self-Playing Games* (GDC) [K].

## Rewards and randomness
13. **Pace rare drops on the median and p90, not the average.** Work out the median, p90 and p99 waits per tier. The next unreached tier should take a median of 1–2 sessions.
    *[[Rarity Ladders and Drop Pacing Math]]*.
14. **Protect the unlucky tail:** pity counters, tokens or fragments guarantee eventual progress.
    *[[Rarity Ladders and Drop Pacing Math]]*; *[[Drop Tables Rarity and Pity Systems]]*.
15. **Drop tables are data, versioned, with the true odds worked out from them.** The odds shown and the odds rolled come from one table.
    *[[Drop Tables Rarity and Pity Systems]]*; *[[Genre Playbook - RNG and Collection Games]]*; *Teardown - Sol's RNG*.
16. **The first random roll has only good outcomes.**
    *Case Study - Adopt Me*.
17. **Duplicates feed something:** fusion, upgrades or a collection book, never wasted.
    *Case Study - Adopt Me*.
18. **Finite collection goals per zone** (an index or catalog) give a clear "done" for each area.
    *Case Study - Fisch*.
19. **Time, weather and season variants** make the same loop feel new and give players reasons to come back.
    *Case Study - Fisch*; *Case Study - Grow a Garden* (a shared visible timer).
20. **Idle progress, but less than active play.** Offline or AFK earnings bring players back ("what did I earn?"), but active play must clearly beat AFK.
    *Case Study - Grow a Garden* ("does leaving earn something they'll see on return?"); *[[Core Loops and Session Design]]* ("AFK yields clearly less than active play"); *[[AFK Detection Idle Kicks and AFK Reward Rules]]*.

## When NOT to use (reasoning)
- **Competitive PvP:** keep progression to cosmetics and side-grades (principle 15 in `04`). Power progression breaks matchmaking.
- **Story and horror games** (Doors-like): use anchors and variety, not exponential numbers.
- **Short party games:** progression is optional meta (levels and cosmetics), never required to compete.
