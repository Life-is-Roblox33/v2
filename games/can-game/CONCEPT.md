# Can-opening game: concept (DRAFT, not being built yet)

Working folder name: `can-game`. **The real name, characters and art are still to be decided by the team.** Inspired by the *genre and mechanics* of the Steam game Sardoinky (see `REFERENCE-NOTES.md`), but an original game: no names, characters, art or jokes copied.

Status: idea agreed in chat on 2026-12-04; the team wants all the features below. Build order is in section 9.

## 1. Pitch
A multiplayer clicker on Roblox: buy cans, crack them open, flip out silly fish, sell them, upgrade, and get promoted, all in a shared 3D cannery where everyone sees your big pulls.

## 2. Core loop
1. **Buy a can** (each can type has its own fish and odds).
2. **Open it** in three hands-on steps: crack the seal, peel the lid, see the fish (details in 2a). **The first tap has to feel amazing.** *(Teardown - Tap Simulator REBORN; library `09`)*
3. **The fish is revealed** and flops in the tin.
4. **Sell it** by tossing it into the sell bin (or keep it for the binder).
5. **Upgrade** (tap power, luck, auto-openers), then **buy better cans**.

### 2a. The opening: a small scene, not a click (agreed 2026-12-04)
The goal, in djacheta's words: **it must not feel like an average tycoon/simulator.** Opening a can is a short scene that the player drives with their own hands, never a progress bar. It comes from our private research on a 2D can-opening game (studio-intel, `Games/Fish Can`), rebuilt for 3D and mobile. We take the principle, not the art, names or layout.

1. **Focus.** When you open a can, the camera moves in to your desk and the can fills the screen. Side panels hide, but other players stay visible in the background.
2. **Crack the seal (tap).** The can has **seal HP** (cheap cans about 6, better cans more). Every tap hits the pull-tab: a "-1" pops up, the can does a quick squash, there's a tick sound, and the seal bar drains with a delayed "ghost" bar. Tap damage is an upgrade. *(What Craft Looks Like on Roblox §1: every input gets an answer, layered and scaled with weight)*
3. **"Seal cracked!"** The tab turns gold and the prompt changes colour: the player knows the next step is different.
4. **Peel the lid (drag or swipe).** The lid rolls back under your finger in 3D. Underneath, the fish is a **dark silhouette**: you see its shape before you know what it is. This is the anticipation beat, like a scratch card.
5. **Reveal.** The fish lights up with sparkles and a sound that gets bigger with rarity. Its name, a **rarity** chip, a random **weight** (with **"New weight PB!"** for a personal best) and one joke line appear. Rare and better: bigger effects, a camera punch, the **server-wide announcement** and the light beam over your station (§3).
6. **Toss it (drag and release).** Grab the fish and fling it into the sell bin: "+8¢" pops up. Or tap **Keep** to put it in the binder or as a follower.
7. **About 6 s from first tap to coins** for a starter can. No waiting on timers.

Supporting rules:
- **Odds on every can,** with `???` for fish you haven't found yet (honest and curious at once; matches §6).
- **Can mastery:** each can type levels up the more you open it (small value bonus).
- **The server decides everything** (§7): the roll happens when the seal breaks; the peel and the toss are only the show.
- **Speed-ups come later and stay optional:** auto-openers and multi-open (§2 step 5, §9 step 3) skip steps for cheap cans. Rare cans always get the full scene.
- **Mobile first:** tap, drag and fling are touch gestures. PC gets mouse plus a keyboard shortcut for Open.

## 3. The world: a 3D shared cannery
- Every player gets their **own work station** (desk, conveyor, opener) in one shared factory, like a tycoon plot. It grows as you upgrade: bigger belts, more machines, helper workers. *(Tycoon Plots and Droppers End to End)*
- **Rare pulls are announced to the whole server** (message plus a beam of light over the player's station). *(Social Design and Multiplayer Play)*
- **A fish index and collection** that other players can look at.

## 4. Rebirths: "Get Promoted"
- **What resets:** cash, unlocked cans, can levels, normal upgrades.
- **What you keep:** the fish index, badges, and **anything bought with Robux (never reset)**.
- **What you gain:** a job title shown over your head (Intern → Can Inspector → Manager → CEO → Fish God), a permanent cash multiplier, and **Promotion Points** for a permanent upgrade tree.
- **A second layer is planned from the start:** "Start Your Own Company" resets promotions for a much bigger bonus.
- **One shared maths module** for the UI and the server. *(Rebirth and Prestige System End to End)*

## 5. Roblox-feel features
- **Fish followers (pets):** equip your best fish; they flop after you and give bonuses. *(Pet Hatching and Following End to End)*
- **Trading** fish, added later and done safely (no duplication). *(Trading Systems Without Duplication)*
- **Server events every 10–15 min:** Golden Tide (double luck), Barnacle Storm, "The Boss Is Watching" minigame.
- **An original boss character** who walks the factory, reacts to big pulls, and gets angry if poked.
- **Daily rewards, a free can every few hours, a bonus for joining the group.** *(Daily Rewards System End to End)*
- **Leaderboards:** cash, rarest fish, highest promotion.
- **Social hazards:** a barnacle can a friend helps scrape; a pickle that gives luck to nearby players.

### Added after watching minutes 40–60 of the reference video
- **A "boss can"** that needs thousands of clicks, opened by the whole server together.
- **Double or Nothing:** flip a fish to double its value or lose it. **In-game cash only, never Robux** (stays clear of gambling and paid-random rules).
- **A fish binder** with silhouettes of fish you haven't found yet.
- **Recurring talking-fish jokes**, with the boss interrupting.
- **Themed can lines** (art cans, prehistoric, glow, skeleton, jumbo): each one is a mini-collection.

## 6. Monetization (fair and within the rules)
- **Game passes:** 2x cash, auto-open, an extra follower slot, VIP station skins.
- **Cosmetics:** opener skins, lid-pop effects, desk themes.
- **Rewarded video ads,** e.g. "watch to get a free golden can" (RDC 2026: reaches mostly non-payers). **Turn on the shopping bag icon** and **game pass free trials** (RDC 2026 figures, Roblox's own claims).
- **Cans sold for Robux need exact odds shown first,** worked out from the same code that rolls. **Simplest choice: cans only for in-game cash.** *(Paid Random Items and Odds Disclosure in Practice)*

## 7. Technical notes
- The server decides every open, roll and sale; the client only shows the animation. Clicks are **batched and capped** on the server. *(library `11`: Batched clicks, Honest reveal)*
- Odds come from one versioned drop table shown in game; pity counters for rare tiers. *(Drop Tables Rarity and Pity Systems)*
- ProfileStore for saves; one `ProcessReceipt` owner. *(library `03`, `08`)*

## 8. Open decisions
1. Game name, boss character and art style (style spec: `games/_templates/STYLE-SPEC.md`).
2. Whether cans can ever be bought with Robux (recommendation: no).
3. How many can types and fish at launch.

## 9. Build order
1. A work station: buy, then the full opening scene from §2a (crack, peel, reveal, toss to sell). Polish the first tap.
2. 3–4 can types with different fish and odds, plus the index.
3. Upgrades and one automation machine.
4. Promotions (rebirths).
5. Server announcements for rare pulls; fish followers.
6. Events, the boss character, Double or Nothing, the boss can, trading.
