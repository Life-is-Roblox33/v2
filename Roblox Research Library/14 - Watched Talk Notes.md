# 14 · Watched Talk Notes [W]

Gemini (the video tool) watched these on 2026-12-04. **These are Gemini's notes on what was said and shown, not independently verified.** Figures are the speakers' own claims; Roblox's figures come from Roblox. The full notes on the monetization talk are in `08 - Monetization.md`.

---

## The Retention Playbook (RDC 2025): Onett / Bee Swarm Simulator answers
Fan cut showing only Onett's answers: [video](https://www.youtube.com/watch?v=23KtIxQ7YBU). The full panel is [here](https://www.youtube.com/watch?v=YgyfcMfxQcI) (not yet watched); it also includes Evade, Jailbreak and Gunfight Arena.
1. **Prove the core loop is fun before building big systems.** Bee Swarm launched simple and added leveling, gear and stats in the first weeks and months after launch (03:30).
2. **Updates slowed over time:** weekly → every two weeks → monthly → yearly. Big updates bring *new* mechanics that feel like they always belonged (04:30).
3. **Don't chase every community demand or trend** (e.g. "five new bees every week"). Games that do become top-heavy and hollow; restraint builds long-term trust (05:35).
4. **Keep the first-day experience simple and unchanged.** New players in 2025 get the same simple start as in 2018; deep systems sit behind quests, buildings and locked zones that take weeks or months to reach. Don't make the first 90% of the game irrelevant by rushing everyone to new content (11:20).
5. **Work with how players actually play.** Bee Swarm rebalanced around macro and spreadsheet culture instead of fighting it (08:08).
6. **The developer being present in the game** (spawning monsters, global messages, roleplaying at events) builds a strong bond with players (09:50).
*All opinion and experience; no data shown.*

## How Top Studios Use Analytics and Experimentation (RDC 2025)
[Video](https://www.youtube.com/watch?v=j6OPA95-1O0)
1. **Feature flags:** wrap new features in remote switches so a broken feature can be turned off instantly without a new publish (02:00).
2. **A/B test instead of comparing before and after.** Weekends, holidays and streamers distort time comparisons (02:50).
3. **Run tests at least 14 days.** Per the talk, 14 days can detect a 1% D1 retention lift; short runs only catch big swings of 5% or more. Don't judge on day 1 (novelty effect) (08:11).
4. **Playtest publicly and tell the community before testing live.** Players get confused when their game differs from a friend's (Brookhaven) (11:51).
5. **Risky core features start small:** Brookhaven rolled its Avatar Editor change out to 10% for 1 week, then 50% for 2 weeks, then 100% (28 days in total). Result: **+14% new-player playtime, +8.5% D0–D7 retention**, and ARPDAU slightly down (accepted) (13:30).
6. **Segment surprising data.** In Adopt Me's anti-scam trading-delay test, scam bots stayed in the unrestricted group and skewed the results. Final result: **−5.5% scam reports, +1% playtime, about +2% revenue** (18:20).
7. **Reject a metric win if it hurts the experience.** Tower Defense Simulator's in-game difficulty vote gave +14% playtime and +4% D1, but **+40% match disconnects**, so they kept the old version (21:00).
8. **Test even "obvious" monetization.** Brookhaven's upsell pop-ups on locked items: **+10% ARPDAU, +18% payer conversion, no change in playtime or retention** (23:32).
9. **Starter-pack tests need 30+ days** (daily swings of +40% to −60% early on). Adopt Me's clearer "Royal Egg" starter item: **+6% new-user ARPU, +6% conversion, +2% D7** (26:20).
10. **Thumbnails should show the core fantasy, not the latest update.** TDS: hand-drawn beat 3D renders by **2×** play-through rate. Adopt Me: the normal dog-walking thumbnail beat a seasonal one by 5%, and they keep 3–5 thumbnails testing at a time (30:25).

## The Power of Social (RDC 2024)
[Video](https://www.youtube.com/watch?v=LMUQpm0HpEQ)
- **Playing with friends ≈ 2× longer sessions** than playing alone (06:40).
- **Days 1–7 are the key window** for making friends, which raises week 2–4 retention (03:18).
- **Party API** (announced in 2024): keeps party members in the same server, allows party-wide perks, and toggles party voice (07:10). *Check the current docs for its status.*
- About **70% of the top 100 games use voice chat** (10:06).
- **Captures:** 361M screenshots across 200,000+ experiences; a Video API with 30-second clips was announced (16:03).
- **Shareable tools help virality:** funny voice effects, a photo mode, a clean-UI mode for recording (23:40).

## Onboarding Essentials (Roblox Creators)
[Video](https://www.youtube.com/watch?v=XfxbdKtSbOI)
1. Onboarding drives **D1 retention** (players who come back the next day).
2. Keep it to **a few minutes**: movement plus the core loop; hold back complex systems.
3. **Fast early level-ups:** tune the XP curve so the first levels come quickly.
4. **Tease long-term systems early** (skill trees, season pass, locked areas) to set goals for the next sessions, days and months.
5. **End with a celebration and a clear next step**, not a sudden stop.
*No benchmark numbers given.*

## How to Keep Players Engaged (Without Being Evil) (Game Maker's Toolkit)
[Video](https://www.youtube.com/watch?v=hbzGO_Qonu0)
1. **Engage through intrinsic fun, mystery and challenge,** not Skinner boxes or punishments for missing days.
2. **Swap between pillars** (action, exploration, puzzles, story) and vary the intensity to avoid burnout and boredom.
3. **Tease content early:** locked paths and mysteries build anticipation.
4. **Compounding progression plus automation:** reinvest rewards for growth, and automate chores as players master them (directly relevant to the can-opening game).
5. **Flow:** difficulty scales with skill, with fast restarts after failure.
*Qualitative; no metrics.*

## The Retention Playbook (RDC 2025): full panel
[Video](https://www.youtube.com/watch?v=YgyfcMfxQcI). Panel: Evade, Jailbreak, Bee Swarm Simulator, Gunfight Arena.
1. **Fun before optimization:** retention work on a loop that isn't fun returns nothing (05:40).
2. **Pace content; don't dump it.** One or two guns a week over 10 weeks beats 10 guns in one week. Seasons and passes pace content (14:30).
3. **Keep the early game simple and stable;** tuck depth behind progression gates (31:40).
4. **Small core team, big community:** Jailbreak launched with 2 people (70,000 players at its day-1 peak) and was helped by hundreds of community members for bug reports, assets and tools (21:10).
5. **Watch behaviour, not only loud voices:** for every vocal player there are hundreds of silent ones. Use analytics, playthrough videos and tests with brand-new players (30:40, 35:45).
6. **Fairness in seasons:** Gunfight Arena's season 3 starter gun did exactly the same damage as the base one, so new seasons don't add power creep (32:05).
7. **Watch the first 48 hours after an update closely** (Evade, 20:35).

## UI/UX Essentials (Roblox Creators)
[Video](https://www.youtube.com/watch?v=lOOvOIJoMi4)
1. **UI shows information; UX is how players act on it.**
2. **Phone screens are small:** show the most-used, decision-critical things first; swap context buttons automatically.
3. **Visual hierarchy:** bright, high-contrast colours for key rewards, bigger buttons for primary actions, empty space around featured shop items.
4. **Use conventions:** E to interact, green to accept, red to cancel, familiar metaphors (cards for spells).
5. **Remove friction:** map flows as flowcharts, give multiple ways to do common actions, and make repeated actions faster (e.g. buying in bulk).
*Qualitative; no metrics.*

---

## What changes in the library because of these (summary)
- **Retention (`06`):** add "players with friends play about 2× longer" and "days 1–7 are the friend-making window" (RDC 2024); "keep day one simple, gate depth" (Onett).
- **Analytics (`06`):** A/B tests of 14+ days (30+ for monetization); feature flags; segment surprises; reject wins that hurt the experience.
- **Thumbnails (`06`):** show the core fantasy and A/B test 3–5 at a time.
- **Content pacing (`06`):** spread releases out; seasons with no power creep (Retention Playbook panel).
- **UI (`07`):** hierarchy, conventions, bulk actions (UI/UX Essentials).
- **Monetization (`08`):** contextual upsells on locked items worked for Brookhaven *when tested*; a clearer starter item worked for Adopt Me.
