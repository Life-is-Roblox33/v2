# 01 · Best GitHub Repositories

Researched 2026-12-04. **How each repo was checked:** found by GitHub search across 40+ topic queries. Then each repo was downloaded and measured: date of last commit, number of Luau files and lines, share of files using `--!strict`, number of test files, a docs folder or site, CI workflows, and the README was read. Stars were used only to find repos, **never to rank them**.

**What was not done:** a line-by-line code review. "Code quality" below is based on the measured signals and the README and docs, not a full audit.

**Excluded on purpose:**
- **Spam and SEO repos:** dozens of near-identical "… 2026" repos with about 68–80 stars, all created recently. Some were cheat or macro tools.
- **Exploit and script-hub UI libraries.**
- **Abandoned forks.**

**Score** = the average of six 1–10 ratings: educational value, practical usefulness, technical quality, depth, Roblox relevance, and transferable skills.

**Level:** B = beginner, I = intermediate, A = advanced. **Status:** "active" means a commit in the last 6 months.

---

## Top 10 and why they're there

1. **[Roblox/creator-docs](https://github.com/Roblox/creator-docs)** · 9.6 · B–A · active (2026-12-03)
   Roblox's own documentation, in markdown, with full history. Every API rule in this library should trace back to it. It's the first place to check because Roblox APIs change monthly, and blogs and videos fall behind.
2. **[rojo-rbx/rojo](https://github.com/rojo-rbx/rojo)** · 9.3 · B–I · active (2026-10-30)
   Syncs files into Studio. This is what makes Git, code review, linting, tests and AI-assisted coding possible for a Roblox game; everything else in this library assumes it.
3. **[MadStudioRoblox/ProfileStore](https://github.com/MadStudioRoblox/ProfileStore)** · 9.1 · I · last commit 2025-07-31 (stable)
   The community-standard way to save player data. It teaches **session locking**: only one server may hold a player's save at a time, which prevents duplicated items. It also teaches auto-save and how to release a save cleanly. The README is honest about its limits: it's not for leaderboards or global state.
4. **[dphfox/Fusion](https://github.com/dphfox/Fusion)** · 8.9 · I · last commit 2026-02-01
   Reactive UI: you declare "this label shows `coins`" and it updates itself. It has the best measured code signals of any UI library here (85% strict files, 49 test files, a docs site), and it teaches state-driven UI, which transfers to React and Solid.
5. **[Sleitnick/RbxUtil](https://github.com/Sleitnick/RbxUtil)** · 8.8 · B–I · active (2026-11-20)
   31 small, documented modules: `Trove` (cleanup), `Signal`, `Comm` and `TypedRemote` (networking), `Component` (tag-driven behaviour), `Shake`, `Spring`, `Timer`, `Silo` (state), `Input`. Each one is short enough to read in one sitting, which makes it the best first codebase to study.
6. **[Quenty/NevermoreEngine](https://github.com/Quenty/NevermoreEngine)** · 8.7 · A · active (2026-12-01)
   Hundreds of production modules: 1,815 Luau files, 76% strict, 680 test files. Inside are patterns you can't easily find elsewhere: `Maid`/`Brio` lifetimes, `Binder` (tags to classes), Rx observables, `elo`, `cooldown`, `datastore`, `octree`, `funnels`, `gameproductservice`. It's too big to adopt whole, so read individual packages. Advanced.
7. **[1Axen/blink](https://github.com/1Axen/blink)** · 8.4 · I–A · active (2026-11-19)
   An interface-definition language for networking: you describe your remotes in a schema, and it generates typed, buffer-packed, **validated** remote code. It teaches "schema first" networking: less bandwidth, and incoming client data checked before your game code sees it.
8. **[Ukendio/jecs](https://github.com/Ukendio/jecs)** · 8.3 · A · active (2026-12-03)
   A fast Entity Component System with entity relationships. Its `how_to/` folder explains the reasoning behind the design. The README claims 800,000 entities iterated at 60 FPS (their benchmark, not verified here). Study it for data-oriented design, which suits games with many similar objects (enemies, projectiles, crops).
9. **[luau-lang/luau](https://github.com/luau-lang/luau)** · 8.2 · A · active
   The language itself: the type system, performance notes and RFCs. Useful for understanding why some code is fast (native code generation, table shapes) and how strict types work.
10. **[paradoxum-games/lyra](https://github.com/paradoxum-games/lyra)** · 8.0 · I–A · last commit 2026-03-25
    Player data with **transactions** (atomic trades, so items can't be duplicated), schema validation, migrations and auto-sharding. It's the best repo for studying how to make trading safe. Its README warns it's early: "avoid in production where data loss would be catastrophic". Study the design; use ProfileStore in production.

---

## Full ranked list by category

### Tooling and workflow
| # | Repo | What it teaches | Level | Status | Score |
|---|---|---|---|---|---|
| 1 | [rojo-rbx/rojo](https://github.com/rojo-rbx/rojo) | Files ↔ Studio sync; project trees (`default.project.json`) | B | active | 9.3 |
| 2 | [JohnnyMorganz/luau-lsp](https://github.com/JohnnyMorganz/luau-lsp) | Type checking and autocomplete in VS Code; catches bugs before Play | I | active | 8.4 |
| 3 | [JohnnyMorganz/StyLua](https://github.com/JohnnyMorganz/StyLua) | One consistent code format (866 test files) | B | active | 7.9 |
| 4 | [Kampfkarren/selene](https://github.com/Kampfkarren/selene) | Linter: unused variables, shadowing, deprecated APIs | B | active | 7.9 |
| 5 | [UpliftGames/wally](https://github.com/UpliftGames/wally) | Package manager: pin library versions instead of copying files | I | active | 7.6 |
| 6 | [rojo-rbx/rokit](https://github.com/rojo-rbx/rokit) | Pinning tool versions per project (`rokit.toml`) | B | active | 7.3 |
| 7 | [lune-org/lune](https://github.com/lune-org/lune) | Running Luau outside Roblox: scripts, build steps, tests in CI | I | active | 7.6 |
| 8 | [luau-lang/lute](https://github.com/luau-lang/lute) | The official standalone Luau runtime (newer than Lune; 861 test files) | I | active | 7.0 |
| 9 | [Roblox/jest-roblox](https://github.com/Roblox/jest-roblox) | Unit tests in Luau, Jest style (the old TestEZ is archived) | I | active | 7.7 |
| 10 | [evaera/Cmdr](https://github.com/evaera/Cmdr) | A typed in-game admin and debug console: test features live without UI | I | active | 7.4 |

*Note:* the fork's own `dev/` tooling already wires up StyLua, selene and luau-lsp (`dev/lint/README.md`).

### Architecture and lifecycle
| # | Repo | What it teaches | Level | Status | Score |
|---|---|---|---|---|---|
| 1 | [Sleitnick/RbxUtil](https://github.com/Sleitnick/RbxUtil) | Small single-purpose modules; `Component` (CollectionService tags → behaviour), `Trove` | B–I | active | 8.8 |
| 2 | [Quenty/NevermoreEngine](https://github.com/Quenty/NevermoreEngine) | Maid/Brio lifetimes, Binders, Rx, service bag; huge tested library | A | active | 8.7 |
| 3 | [Sleitnick/Knit](https://github.com/Sleitnick/Knit) | **Archived.** Read [`ARCHIVAL.md`](https://github.com/Sleitnick/Knit/blob/main/ARCHIVAL.md): it explains why service frameworks fell out of favour (no types, no intellisense) and says plain ModuleScripts plus a thin, validated remote layer is enough | I | archived 2024 | 7.5 (as a lesson) |
| 4 | [howmanysmall/Janitor](https://github.com/howmanysmall/Janitor) | Cleanup objects: every connection and instance has an owner that destroys it (81% strict) | B–I | active | 7.6 |
| 5 | [Sleitnick/RbxObservers](https://github.com/Sleitnick/RbxObservers) | "Observe" helpers (players, characters, tags, attributes), each with automatic cleanup (100% strict) | I | active | 7.4 |
| 6 | [stravant/goodsignal](https://github.com/stravant/goodsignal) | A 192-line Signal that behaves exactly like Roblox events; a model of small, correct code | I | 2025 | 7.2 |
| 7 | [evaera/roblox-lua-promise](https://github.com/evaera/roblox-lua-promise) | Promises: cancellable async work, chaining, timeouts | I | stable (2023) | 7.3 |
| 8 | [prooheckcp/RobloxStateMachine](https://github.com/prooheckcp/RobloxStateMachine) | Explicit states and transitions (good for rounds, NPC AI, UI flows) | B–I | 2024 | 6.6 |

### Player data
| # | Repo | What it teaches | Level | Status | Score |
|---|---|---|---|---|---|
| 1 | [MadStudioRoblox/ProfileStore](https://github.com/MadStudioRoblox/ProfileStore) | Session locking, auto-save, release on leave; production standard | I | stable | 9.1 |
| 2 | [paradoxum-games/lyra](https://github.com/paradoxum-games/lyra) | Transactions for trades, schema validation, migrations, sharding | I–A | 2026 | 8.0 |
| 3 | [MadStudioRoblox/ReplicaService](https://github.com/MadStudioRoblox/ReplicaService) | Server-owned state that replicates to chosen clients (e.g. one player's inventory) | I | 2024 | 7.0 |
| 4 | [osyrisrblx/t](https://github.com/osyrisrblx/t) | Runtime type checks: validate data from remotes and from saves | B–I | 2025 | 7.5 |

### Networking
| # | Repo | What it teaches | Level | Status | Score |
|---|---|---|---|---|---|
| 1 | [1Axen/blink](https://github.com/1Axen/blink) | Schema-first, buffer-packed, validated remotes; benchmarks included | I–A | active | 8.4 |
| 2 | [red-blox/zap](https://github.com/red-blox/zap) | Same idea as Blink; the README says a rewrite is underway and 0.6.x is maintained | I–A | 2026 | 7.6 |
| 3 | [ffrostfall/ByteNet](https://github.com/ffrostfall/ByteNet) | Buffer serialisation with a tiny API (no codegen step) | I | 2025 | 7.0 |
| 4 | [easy-games/chickynoid](https://github.com/easy-games/chickynoid) | **Server-authoritative character movement** with client prediction and rollback, used in shipped games. The README warns it's "not drop-in" and needs serious engineering | A | 2024 | 7.8 |

### UI
| # | Repo | What it teaches | Level | Status | Score |
|---|---|---|---|---|---|
| 1 | [dphfox/Fusion](https://github.com/dphfox/Fusion) | Reactive state → UI; springs and tweens as state | I | 2026 | 8.9 |
| 2 | [centau/vide](https://github.com/centau/vide) | Solid-style reactive UI, fully typecheckable, concise | I | active | 8.0 |
| 3 | [jsdotlua/react-lua](https://github.com/jsdotlua/react-lua) | React 17 in Luau: components, hooks; Roblox's own app uses it (the [Roblox/react-luau](https://github.com/Roblox/react-luau) mirror is updated 2026) | I–A | mirror active | 7.9 |
| 4 | [SirMallard/Iris](https://github.com/SirMallard/Iris) | Immediate-mode debug UI (like Dear ImGui): build tuning panels and inspectors in minutes | B–I | active | 8.0 |
| 5 | [littensy/charm](https://github.com/littensy/charm) | Atomic, fine-grained reactive state shared by UI and game code (30 test files) | I | active | 7.6 |
| 6 | [1ForeverHD/TopbarPlus](https://github.com/1ForeverHD/TopbarPlus) | Topbar icons that match Roblox's own UI; dropdowns and menus | B | active | 7.4 |
| 7 | [Roblox/rodux](https://github.com/Roblox/rodux) | Redux-style single store; good for learning predictable state changes | I | active | 6.9 |

### Motion, feel and effects
| # | Repo | What it teaches | Level | Status | Score |
|---|---|---|---|---|---|
| 1 | [fraktality/spr](https://github.com/fraktality/spr) | Spring animation tuned by **damping and frequency**; animates colour in a perceptual colour space. One file, 100% strict | B–I | stable | 8.3 |
| 2 | Sleitnick/RbxUtil → `shake`, `spring` | Camera and UI shake with clean parameters | B | active | (in RbxUtil) |
| 3 | [boatbomber/WindShake](https://github.com/boatbomber/WindShake) | Cheap, mass foliage animation; a performance lesson in batching | I | 2025 | 7.0 |
| 4 | [chriscerie/roact-spring](https://github.com/chriscerie/roact-spring) | Spring animations for React-Lua UI | I | 2024 | 6.8 |

### Gameplay systems
| # | Repo | What it teaches | Level | Status | Score |
|---|---|---|---|---|---|
| 1 | [Ukendio/jecs](https://github.com/Ukendio/jecs) | ECS with relationships; data-oriented design | A | active | 8.3 |
| 2 | [LDGerrits/QuickZone](https://github.com/LDGerrits/QuickZone) | Zones (enter/leave areas) **without physics**: bounding-volume tree, frame-budgeted scheduler, 70% strict, tested. Newer and better engineered than ZonePlus | I | active | 7.8 |
| 3 | [1ForeverHD/ZonePlus](https://github.com/1ForeverHD/ZonePlus) | The classic zone library; easier to start with, but physics-bound and unmaintained since 2024 | B | 2024 | 6.5 |
| 4 | [TeamSwordphin/ShapecastHitbox](https://github.com/TeamSwordphin/ShapecastHitbox) | Melee hitboxes with shapecasts (successor to RaycastHitbox) | I | 2025 | 7.2 |
| 5 | [matter-ecs/matter](https://github.com/matter-ecs/matter) | ECS with a built-in debugger and hot reload; friendlier than jecs (community fork; evaera's original is archived) | I | 2024 | 7.0 |
| 6 | [centau/ecr](https://github.com/centau/ecr) | Sparse-set ECS; small, clear source to learn how ECS works internally | A | active | 6.8 |
| 7 | [Epix-Incorporated/Adonis](https://github.com/Epix-Incorporated/Adonis) | A large, real-world admin system: permissions, commands, anti-abuse; study how a big Roblox codebase is organised | I–A | active | 6.9 |

### Not recommended to adopt (but worth knowing)
- **Roact, TestEZ, Knit, evaera/matter:** archived. Learn their ideas; use the successors above.
- **Script hubs, exploit UI libraries, macros** (WindUI, NatroMacro, Hydroxide…): either for cheating or built for exploit executors. Skip them. Hydroxide is the one exception for defenders: it shows what an exploiter can see.

---

## Applying these to a game (rules of thumb)
- **Starting out:** Rojo + StyLua + selene + luau-lsp, ProfileStore, RbxUtil (`Trove`, `Signal`, `Component`), spr for motion. That's enough for most simulator and tycoon games.
- **Many entities** (crops, pets, enemies, projectiles): look at jecs or matter, and run server logic on data, not on Parts.
- **Competitive PvP:** Blink or Zap for validated remotes; read Chickynoid before trusting client movement.
- **Trading:** study Lyra's transactions, even if you keep ProfileStore.
- **UI-heavy games:** Fusion or Vide for menus; Iris for your own debug panels.
