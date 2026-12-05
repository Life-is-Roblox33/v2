# Arsenists: concept doc (DRAFT v0.1)

Status: **Future idea. Not being built yet.** Vault notes cited below are in `LihFolk Vault V2/`. Originally drafted by djacheta in `djacheta/LifeisRoblox`.
Labels: **Vault** = backed by a cited LihFolk note · **Unverified** = my assumption or an untested claim · **OPEN** = the team decides.

## 1. Pitch
Firefighters race to put out fires and rescue civilians while Arsenists (saboteurs) try to stop them. Round-based, competitive, 8–12 players, random map. Store description includes "Arsonists" for search.

## 2. Round loop (draft)
1. Lobby / intermission → map vote or random map (Vault: *Map Voting and Rotation for Round Games*).
2. Roles assigned on the server → short grace period, no sabotage in the first seconds (Vault: *Genre Playbook - Social Deduction and Murder Mystery*, "no grace period" mistake).
3. Fire starts. Civilians spawn panicking, hiding or trapped.
4. Round ends on a win condition or the timer (5–7 min, placeholder) → result screen with clip-worthy highlights → back to intermission.
5. The whole round lives in one folder that is destroyed at the end; memory must stay flat over 50 rounds (Vault: *Teardown - Natural Disaster Survival*).

**Win conditions (placeholders)**
- Firefighters: rescue X civilians **and** put out the main fire before time runs out.
- Arsenists: the building burns down **or** too many civilians are lost.
- Unverified: what happens if the timer ends with neither? Suggest the fire % at the end decides it, so there are no draws.

## 3. OPEN decision 1: hidden or open Arsenists?

| | Open teams (asymmetric PvP) | Hidden traitors (social deduction) |
|---|---|---|
| 10-second readability | ✅ Colours tell you who's who | ⚠️ Needs explaining |
| Works without chat | ✅ Pings are enough | ❌ Accusing and deducing depend on talking, and age-based chat hides messages between some players with no visible sign (Vault: *Age Checks and Safety Features*, §2) |
| Ranked / MMR | ✅ Fits | ⚠️ Hard to rate fairly |
| Clippable chaos | ✅ | ✅ (the reveal) |
| Security cost | Normal | High: roles must never replicate, and even tools, sounds and particles can leak them (Vault: social deduction playbook §3) |

**Recommendation: open teams for launch and ranked, and Traitor mode later as a casual playlist.** This matches your leaning, and the chat rules make it stronger: hidden roles lean on chat, and chat is no longer guaranteed between players.

Lessons for open teams (Vault: *Case Study - Forsaken*):
- Every Arsenist ability needs a Firefighter counter (e.g. cut hose → quick-patch; locked door → axe).
- Scale Arsenist power or objectives with how many Firefighters are left.
- Fair role rotation, since most players will want to be the Arsenist. If a chance of picking a role can be bought, it must be disclosed (and it's probably unfair: see §7).
- Players who are out need something to do (spectate, cheer emotes).

## 4. Roles and tools (all placeholders)
- **Firefighters:** hose, axe (breaks doors), ladder, carry civilian.
- **Arsenists:** relight room, cut hose, block exit, lock door, plus one big ability on a long cooldown (gas leak).
- Tone: slapstick and cartoon. Sabotage looks like pranks (soot faces, banana-peel hoses), never injury or realism.

## 5. Fire system (technical concept)
- Room-by-room grid: each room has a heat or fire level (0–3) and neighbouring rooms. A slow server tick spreads fire to neighbours; water lowers the level. Clients only show each room's level as VFX.
- Cheap by design: dozens of rooms with one number each is a tiny simulation. **Unverified:** Parallel Luau is likely not needed. The vault says to profile first, and parallel helps only for compute-heavy work, not instance writes (Vault: *Parallel Luau and Actors*). Revisit only if profiling shows a hot spot.
- Fire VFX per room, with lower detail on mobile (Vault: *Elemental VFX Kits - Fire, Ice, Earth, Water, Wind and Lightning*).
- **Gap:** the vault has no note on fire or hazard-spread simulation. Worth writing one when we prototype.

## 6. Matchmaking plan
**Phase 1 (launch):** one place, public servers, round system inside each server. No lobby place needed.

**Phase 2: lobby + match servers**
- ⚠️ **Correction to the brief:** don't use `TeleportService:ReserveServer`/`ReserveServerAsync`. Roblox docs (Oct 2026, as cited in the vault) mark `ReserveServerAsync` + `ReservedServerAccessCode` as deprecated. The current way: the server generates a GUID with `HttpService:GenerateGUID(false)`, sets `TeleportOptions.ReservedServerId`, and calls `TeleportAsync`, which creates the server on first use (Vault: *Reserved and Private Servers in Practice* §3).
- Reserved server IDs stay valid forever, so a late teleport can start an empty copy of a finished match. Keep a run record and send late arrivals back to the lobby (same note, Pattern A).
- A party is one ticket. Gather the party before teleporting (Vault: *Parties and Group Teleports*).
- Teleports don't work in Studio playtests, so testing needs a published test place (Vault: same §3).

**Phase 3: ranked across servers**
- MemoryStore queue with one leader per queue (lease election), party = one ticket (Vault: *Matchmaking Queues with MemoryStore*).
- Also consider Roblox **custom matchmaking** (Creator Dashboard) to send players to the right lobby by language, latency or rating, and let the lobby run the timed-match queue (same note, §1).

**Chat and age rules**
- Chat between age groups may be silently hidden, so gameplay must not depend on chat. Use pings, a quick-chat wheel with fixed phrases, and emotes (Vault: *Age Checks and Safety Features* §2).
- There's no API that returns a player's age group, so don't design anything that needs to know it (same note).
- The vault mentions `TextChatService:GetChatGroupsAsync` for building teams that can talk. **Unverified:** check the Roblox docs before relying on it.

## 7. OPEN decision 4: monetization
**Recommendation: cosmetics only** (helmets, hose and fire FX, emotes, rescue animations, win effects).
- *Teardown - Evade*: a cosmetic-only store is "clean and policy-safe".
- *Teardown - BedWars*: paid abilities in PvP need earn paths and free rotations, which is complicated and invites fairness complaints. Avoid for ranked.
- Any random crate needs numeric odds that add up to 100% before purchase (Vault: *Policy and Age Rules 2026*).
- Complete the maturity questionnaire before publishing (same note).

## 8. Maps (concept)
Apartment, school, mall, ship, forest cabin, skyscraper (elevators), sinking ship. Each map has one twist, two routes per objective, shortcuts the Arsenists can block, and chokepoints the Firefighters can clear. Launch with 2 or 3 maps.

## 9. Still OPEN (the team decides)
1. Hidden or open Arsenists (recommendation above).
2. Name spelling: Arsenists or Arsonists.
3. Team sizes and ratio, round length, civilians per map.
4. Monetization (recommendation above).
5. New: the result when time runs out with no winner.

## 10. Next steps (when the team agrees)
- Style spec from `games/_templates/STYLE-SPEC.md` (`game-style-spec` skill, which asks the owner questions).
- Log the decisions in `research/Roblox Game Research/Reference Log.md` and `studio/DECISIONS.md`.
- A GitHub issue per task, claimed by whoever does it.

## Vault notes used
Reserved and Private Servers in Practice · Matchmaking Queues with MemoryStore · Parties and Group Teleports · Age Checks and Safety Features · Policy and Age Rules 2026 · Genre Playbook - Social Deduction and Murder Mystery · Case Study - Forsaken · Teardown - Natural Disaster Survival · Teardown - BedWars · Teardown - Evade · Parallel Luau and Actors · Elemental VFX Kits (title only) · Map Voting and Rotation for Round Games (title only)
