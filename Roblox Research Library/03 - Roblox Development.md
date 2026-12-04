# 03 · Roblox Development (Luau, Architecture, Multiplayer, Performance)

This file covers knowledge sections **1 Roblox Development, 2 Luau Programming, 3 Game Architecture, 11 Multiplayer (technical side) and 12 Performance Optimization**.

Each technique gives the principle, how it works, when to use it, when not to, how to do it in Roblox, common mistakes, and its sources. The long-form notes with code are in the vault (`LihFolk Vault V2/`), referenced as *[[Note title]]*. Run `python "LihFolk Vault V2/_tools/vault.py" "<topic>"` to find more.

Labels: **Docs** = Roblox documentation (via the vault's citations) · **Vault** = a LihFolk note · **Repo** = a library's own README · **Opinion** = the reasoning behind a recommendation, not a measured fact.

---

## A. Architecture

### A1. The server decides, the client predicts
- **Principle:** anything that matters (currency, items, damage, wins, purchases) is decided on the server. The client only *asks*, and shows instant feedback while it waits.
- **How:** client input → a RemoteEvent with minimal data → the server validates it (type, range, rate, ownership, distance, cooldown) → the server changes state → the state replicates. The client plays its effect on the same frame as the input and corrects itself if the server disagrees.
- **When:** always, for state that matters. **When not:** pure cosmetics (camera bob, UI hover) don't need a round trip.
- **Mistakes:** granting in client callbacks; trusting a client-sent position or price; one remote with a `"cmd"` string that routes to everything.
- **Sources:** *[[Server Authority and Validation]]*, *[[How Exploits Work - The Client Boundary]]*, *[[What Craft Looks Like on Roblox - Lessons from Top Studios]]* ("predict on the client, decide on the server, always"). Videos: [Server Authority (Roblox Creators)](https://www.youtube.com/watch?v=hb14MxhZiOU), [GnomeCode security](https://www.youtube.com/watch?v=2jvahdJnQRI).

### A2. One entry script per side, plus modules
- **Principle:** one bootstrap Script (server) and one LocalScript (client) that `require` feature modules in a known order. No scattered scripts.
- **Why:** predictable load order, one place to see every system, easier testing. This is what Sleitnick's [Knit archival note](https://github.com/Sleitnick/Knit/blob/main/ARCHIVAL.md) recommends instead of a framework: plain ModuleScripts already work as services.
- **When not:** tiny prototypes. Self-contained tools may keep their own script.
- **Sources:** *[[Project Structure and Bootstrapping]]*; video [Single vs Multi script architecture](https://www.youtube.com/watch?v=Yxh8IsUIsZk).

### A3. Every connection and instance has an owner that cleans it up
- **How:** `Trove` (RbxUtil) or `Janitor`. When a round, character or UI panel ends, call `:Destroy()` on its owner, and everything it created goes too.
- **When:** rounds, per-character systems, UI that opens and closes, tag-driven components.
- **Mistakes:** connecting `Touched` or `Heartbeat` and never disconnecting; memory that grows a little every round. *Teardown - Natural Disaster Survival*: "destroy the round folder each time; memory must stay flat over 50 rounds."
- **Sources:** Repo: [Janitor](https://github.com/howmanysmall/Janitor), [RbxUtil/trove](https://github.com/Sleitnick/RbxUtil); *[[Memory Budgets and Leaks]]*.

### A4. Tags → behaviour (components)
- **How:** tag parts in Studio (CollectionService), and a `Component` class attaches behaviour whenever a tagged instance appears and cleans up when it's removed. Level designers place things; code just reacts.
- **When:** many copies of the same interactable (doors, coins, lava, can openers). **When not:** one-off unique systems.
- **Sources:** Repo: [RbxUtil/component](https://github.com/Sleitnick/RbxUtil), Nevermore `binder`; [RbxObservers](https://github.com/Sleitnick/RbxObservers).

### A5. Data-oriented design (ECS) when there are lots of entities
- **Principle:** store entity data in plain tables and run "systems" over it each frame, instead of one script per object.
- **When:** hundreds or thousands of similar things (crops, pets, enemies, bullets). **When not:** a small simulator. Plain modules are simpler, and ECS has a learning cost.
- **Sources:** *[[Entity Component Systems]]*; Repo: [jecs](https://github.com/Ukendio/jecs), [matter](https://github.com/matter-ecs/matter). *Teardown - Bee Swarm Simulator*: "server tracks outputs, clients animate bees."

---

## B. Luau
- **`--!strict` everywhere new.** Types catch bugs before you press Play. Use luau-lsp in VS Code. (Video: [Luau Type Checking, Suphi Kaner](https://www.youtube.com/watch?v=eRVDL7xlN8g).)
- **Types don't check network data.** Luau types only exist while editing, so remote arguments must be checked at runtime (`typeof`, ranges, `t` checks). The [Knit archival note](https://github.com/Sleitnick/Knit/blob/main/ARCHIVAL.md) makes this exact point.
- **Use `task.*` scheduling** (`task.spawn`, `task.delay`, `task.wait`), never the old `wait` and `spawn`.
- **Never yield inside critical sections:** no `wait` between "can afford" and "deduct", and no yields inside `UpdateAsync` transforms. *[[Rebirth and Prestige System End to End]]*: "No yield between affordability check and reset."
- **Keep formulas in one place:** shared modules hold the maths (prices, rebirth costs) so the UI and server can never disagree.
- **Parallel Luau** only after profiling shows heavy compute: no instance writes in parallel phases, and work is split across many Actors (*[[Parallel Luau and Actors]]*).

## C. Player data (high stakes: read the full vault notes before shipping)
- **Session locking:** only one server owns a player's save at a time. Use ProfileStore; don't write your own (*[[Session Locking and Profile Libraries]]*).
- **Autosave plus save on leave plus `BindToClose`.** Don't save on every click; that burns the DataStore budget (*[[Saving Correctly - Autosave and BindToClose]]*).
- **Schema versions and migrations** from day one (*[[Data Schema Design and Migrations]]*; *Teardown - Welcome to Bloxburg*: "version from day one").
- **Trades are atomic.** Both sides change in one transaction, or neither does (*[[Trading Systems Without Duplication]]*; Repo: Lyra transactions).
- **Purchases:** see `08 - Monetization.md`. There is exactly **one** `ProcessReceipt` owner; it grants and marks the receipt in the same save, **saves, then acknowledges** (*[[Developer Products and ProcessReceipt]]*).

## D. Networking and multiplayer (technical)
- **Small, specific remotes**, each validated and rate-limited (*[[Rate Limiting and Abuse Prevention]]*, *[[Remote Abuse Patterns and Rate Limiting in Practice]]*).
- **Batch high-frequency input.** *Teardown - Tap Simulator REBORN*: "batch taps every interval; cap taps per second on the server." Don't send one remote per click.
- **Unreliable remotes** for frequent updates where only the latest value matters (positions, aim).
- **Buffer-packed networking** (Blink, Zap, ByteNet) when bandwidth matters, e.g. many entities or a competitive game (*[[Network Bandwidth Budgets and Measuring Them]]*).
- **Rounds and lobbies:** a lobby place plus reserved match servers, teleporting groups together (*[[Teleporting and Multi-Place Games]]*, *[[Reserved and Private Servers in Practice]]*, *[[Matchmaking Queues with MemoryStore]]*). Newer API: `TeleportOptions.ReservedServerId` with a server-generated GUID. **Docs (as cited by the vault):** `ReserveServerAsync` is deprecated.
- **Competitive timing:** *Teardown - Blade Ball*: accept timestamped input within a capped rewind, plus a lockout after a miss. Don't use server-time-only checks.

## E. Performance
1. **Measure first:** use the MicroProfiler and Script Profiler on a real phone (*[[MicroProfiler Guide]]*; videos [MicroProfiler](https://www.youtube.com/watch?v=XLCZfGEm9tU), [on mobile](https://www.youtube.com/watch?v=eWf-6Sh-9Os)).
2. **One loop over a list, not one connection per object.** Gate every per-frame loop: skip hidden, off-screen or far-away things (*[[Script Performance]]*).
3. **Pool frequently spawned instances** (effects, projectiles). Creating and destroying them causes garbage-collection hitches (*[[Juice on a Budget - Mobile and Low-End]]*).
4. **StreamingEnabled** for big maps, and test stream-out to catch `nil` bugs (*[[Instance Streaming]]*).
5. **Visual-only things live on the client:** pets, bees and particles are animated by clients; the server tracks outcomes (*Teardown - Bee Swarm Simulator*).
6. **Quality tiers** with hysteresis (slow to raise quality, quick to lower it) for low-end phones (*[[Juice on a Budget - Mobile and Low-End]]*).

## F. Tooling (see `01 - Best GitHub Repositories.md`)
Rojo, StyLua, selene, luau-lsp, Wally, Rokit, Lune or Lute, and Jest (`jest-roblox`). This fork already runs StyLua, selene and luau-lsp through `python dev/lint/lint.py`.
