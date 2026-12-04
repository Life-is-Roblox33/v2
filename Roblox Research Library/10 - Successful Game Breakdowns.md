# 10 · Successful Game Breakdowns

The fork's vault already holds about 50 detailed teardowns. This page pulls out **the design decision that matters most** in each, and which of your future games it helps. Full notes:
- `LihFolk Vault V2/32 Case Studies of Top Roblox Games/`
- `59 Viral and Trend Game Teardowns/`
- `60 High-Craft Game Teardowns/`

Facts about each game come from those notes; **each note labels its own claims as Observed, Measured or Unverified.**

## Roblox games

| Game | Every few seconds | Why players continue (the mechanism) | Steal this (the principle) | Note |
|---|---|---|---|---|
| Grow a Garden | plant, collect, sell | Offline growth to see on return; shared stock timer; status items others can see | A dependable base loop with randomness layered on top; progress while away | Case Study - Grow a Garden |
| Pet Simulator 99 | tap and collect, hatch | Rebirths that unlock features; trading after a milestone; a fixed update slot | Rebirth = unlock, not only reset; protect new players' economy | Case Study - Pet Simulator 99 |
| Adopt Me | care for pets, trade | Duplicates fuse into better pets; progress visible on the pet itself | The first roll is always good; event-only currencies | Case Study - Adopt Me |
| Blox Fruits | quest, level, fight | Island level bands, a rare fruit chase, a shared timed stock | Identity choice in the first 10 s; first level-up within 2 min | Case Study - Blox Fruits |
| Doors | explore, react, survive | Fixed anchors plus random rooms; every threat has a tell and a counter | One line of "how you died" and the counter; a tiny store tied to moments | Case Study - Doors |
| Dress to Impress | style, vote | Themed rounds with a timer; everyone gets paid, a top-3 podium | Rewards for taking part; validated votes | Case Study - Dress to Impress |
| Fisch | cast, minigame, catch | Skill minigame on a luck roll; finite collections per zone; weather and time variants | Skill on top of luck; convenience passes | Case Study - Fisch |
| Steal a Brainrot | buy, defend, steal | A public shop that causes races; income shown as a rate; risk with a timer | The core verb is in the title; protect new players | Case Study - Steal a Brainrot |
| Jailbreak | rob, chase, escape | Two sides with different verbs; timed server-wide objectives | Asymmetry creates stories; sell flavour, not wins | Case Study - Jailbreak |
| Murder Mystery 2 | hide, deduce, act | Short rounds, private roles, a reveal at the end | Information control is the core system | Case Study - Murder Mystery 2 |
| 99 Nights in the Forest | gather, defend fire | A visible growing fire; co-op roles; a memorable moment within 5 min | Progress you can see in the world; a reason for friends to play together | Case Study - 99 Nights in the Forest |
| Brookhaven RP | own, roleplay | Own a house or car within 30 s; buildings that suggest roles | No tutorial gate; sell expression | Case Study - Brookhaven RP |
| Tower Defense Simulator | place, upgrade, survive waves | Lobby + match servers; free towers can clear standard content | Paid units are side-grades | Case Study - Tower Defense Simulator |
| Bee Swarm Simulator | gather, convert, spend | Staged unlocks with quest arrows; bees animated on clients | Server owns outputs, clients own visuals; odds shown in game | Teardown - Bee Swarm Simulator |
| Sol's RNG | roll | First roll within 5 s; odds shown live with modifiers | One odds table for both display and rolling | Teardown - Sol's RNG |
| Tower of Hell | climb | Modular sections; first section easy | Server-checked finishes | Teardown - Tower of Hell |
| Blade Ball | parry | Lag-fair timing (timestamps, capped rewind) and a lockout after a miss | Fair skill checks despite ping | Teardown - Blade Ball |
| Arsenal | shoot, progress through a weapon ladder | Weapon rotation as data; fixed hitboxes; spawn protection | Fair hitboxes regardless of avatar | Teardown - Arsenal |
| Welcome to Bloxburg | build, decorate | Snapping, previews, undo; versioned house saves | Building tools need undo; version saves | Teardown - Welcome to Bloxburg |
| Natural Disaster Survival | survive random disasters | One round teaches the whole game; random disasters | Clean up every round; the server decides who survived | Teardown - Natural Disaster Survival |

## Patterns across many games (reasoning, drawn from the table)
1. **Within 30 seconds**, players do the core verb and get rewarded (Brookhaven, Blox Fruits, Sol's RNG, Fisch, PS99).
2. **Shared timers and public moments** create crowds and clips (Grow a Garden, Blox Fruits, Jailbreak, Steal a Brainrot).
3. **Randomness sits on top of something dependable or skill-based** (Grow a Garden, Fisch).
4. **Paid content is fair:** flavour, convenience, side-grades (Brookhaven, TDS, Fisch, Jailbreak).
5. **The server owns the outcome; clients own the visuals** (Bee Swarm, Blade Ball, Tower of Hell).

## Non-Roblox references
- **Vlambeer games:** *The art of screenshake* [K] for feel.
- **Path of Exile:** GDC *Designing Path of Exile to Be Played Forever* [K] for seasons/leagues and long-term replay.
- **Idle and incremental games:** GDC *Idle Games* [K] for exponential maths and prestige.
- **Celeste:** GMTK [K] for forgiveness mechanics.
- **Sardoinky (Steam):** analysed in this session from a YouTube video (minutes 0–40, watched by Gemini). It's a buy → open → flick → sell clicker; its personality comes from a boss character, talking fish, hazards (barnacles, pickles) and absurd rare pulls. Planned Roblox adaptation: a 3D shared cannery, "Promotions" as rebirths, fish followers, server announcements. See the chat log, or `13 - Research Backlog.md` for the rest of the video still to watch.

## Gaps
Things this library doesn't cover yet (details in `13 - Research Backlog.md`):
- **Measured data on these games:** retention, session length, monetization split. The notes describe how the games are designed, not their numbers.
- **Case-opening and clicker games specifically** (the genre of the planned can-opening game): there's no dedicated teardown yet, only *Tap Simulator REBORN* and *Sol's RNG*, which are close.
