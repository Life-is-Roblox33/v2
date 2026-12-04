# 04 · Game Design: the 20 most important principles

Each principle gives **why it works**, **how to apply it on Roblox**, **when not to**, and its sources. Vault notes are in `LihFolk Vault V2/`. Where a principle is my own synthesis rather than a cited fact, it's labelled *(reasoning)*.

1. **The verb comes first.** Prototype the core action (tap, swing, jump, open) until it feels good on its own, before building systems around it.
   *Why:* every minute of play repeats the verb thousands of times; systems can't rescue a dull verb. *When not:* social hangouts, where the "verb" is the people.
   Sources: *[[Core Loops and Session Design]]* ("Prototype the verb alone first"); *Juice it or lose it* [K].
2. **The loop fits in one sentence with real verbs.** For example: "Buy a can → open it → sell the fish → upgrade → buy a better can."
   If you can't say it, players can't learn it. *[[Core Loops and Session Design]]*.
3. **Understandable from a 15-second clip, and the twist is visible in the thumbnail.** On Roblox, the thumbnail and short clips decide whether anyone tries the game.
   *[[Viral Game Anatomy - Hooks, Loops and Timing]]*.
4. **Copy mechanisms, never surfaces.** Take *why* something works (a shared timer creates a crowd, a visible rare pull creates envy), not its theme, characters or names.
   *[[What Craft Looks Like on Roblox - Lessons from Top Studios]]*; this fork's CLAUDE.md ("take the principle, never the asset").
5. **A dependable base with randomness on top.** A guaranteed baseline reward plus a random bonus layer keeps play feeling fair *and* exciting.
   *Case Study - Grow a Garden* ("randomness layered on top of a dependable base loop"); *Case Study - Fisch* ("minigame adds skill to a luck-based reward").
6. **Every threat has one tell and one counter.** If players can't see it coming or can't respond, losing feels unfair and they quit.
   *Case Study - Doors*, *Case Study - Forsaken*, *[[What Craft Looks Like on Roblox…]]*.
7. **Difficulty belongs in optional layers.** A Roblox server mixes ages and skill levels. Keep the main path easy and put the challenge in optional secrets, rare collectibles and hard modes.
   Video: *Super Mario's Invisible Difficulty Settings* [K]; *Teardown - Tower of Hell* ("first section easy enough to clear on the first try").
8. **Intrinsic motivation over manipulation.** Mastery, curiosity, expression and friends keep players longer and more happily than fear of missing out does.
   Videos: *How to Keep Players Engaged (Without Being Evil)* [K]; *This Psychological Trick Makes Rewards Backfire* [K]; vault *[[Ethical Design and Player Trust]]* (the "parent test").
9. **Credit everyone who helped.** Share kills, payouts and podiums. "Last hit takes all" makes helpers feel cheated.
   *[[Social Design and Multiplayer Play]]*; *Case Study - Dress to Impress* ("every participant gets a payout").
10. **Rare moments are public.** Server-wide announcements and visible status items turn one player's luck into everyone's goal, and into clips.
    *[[Social Design and Multiplayer Play]]* ("rare moments visible to the whole server"); *Case Study - Grow a Garden*.
11. **Design for a nearly empty server first.** Features that need 10 players fail in a server of 3; scale up with events.
    *[[Social Design and Multiplayer Play]]*.
12. **Two sides, different verbs, one space.** Asymmetric roles (cops and robbers, killer and survivors) create stories naturally.
    *Case Study - Jailbreak*; *Case Study - Forsaken* (scale the stronger side's power to how many of the other side remain).
13. **Visible progress in the world.** A fire that grows, a base, a garden, a moving train: progress you can *see* beats a number.
    *Case Study - 99 Nights in the Forest*; *Case Study - Dead Rails*.
14. **Pressure needs a clock.** Stops, rounds and raids need visible timers, or there's no tension.
    *Case Study - Dead Rails*; *Case Study - Dress to Impress*.
15. **Sell scale, convenience and expression, never wins** (especially in PvP). Paid power is a design flaw, not only an ethics issue.
    *Case Study - Brookhaven RP*; *Case Study - Tower Defense Simulator* ("paid units are side-grades"); *Teardown - BedWars*.
16. **Protect new players from veterans.** Separate early areas, safe zones, spawn protection, trading unlocked only after a milestone.
    *Case Study - Steal a Brainrot*; *Case Study - Pet Simulator 99* ("trading opens only after a progress milestone"); *Teardown - Arsenal* (spawn protection).
17. **Balance with data and simulation, not gut feel.** Spreadsheets, simulated drop waits, telemetry after launch.
    *[[Balancing with Spreadsheets and Data]]*; *[[Simulating an Economy Before Launch]]*; video *How Games Get Balanced* [K].
18. **Choice in small doses.** Don't show every option up front; reveal systems as they become relevant.
    Video: *Choice Paralysis* [K]; *Teardown - Bee Swarm Simulator* ("staged unlocks, quest arrows").
19. **Ship small, then update on a rhythm.** A fixed weekly update slot and a rotating tag in the title teach players when to come back.
    *Case Study - Pet Simulator 99* ("release slot fixed and announced"); *[[Event Calendars and Content Planning]]*.
20. **Fairness has to be visible.** Show real odds, real timers and honest prices, worked out by the same code that applies them.
    *[[Ethical Design and Player Trust]]*; *[[Paid Random Items and Odds Disclosure in Practice]]*.

## How to use this list (reasoning)
When the team proposes a feature, check it against principles 1–3 (is the verb fun, is the loop clear, is it understandable in a short clip?). Then check 9–11 (does it work socially?) and 15 and 20 (is it fair?). A feature that fails one of those needs redesigning before anyone builds it.
