# Review: Grow a Monster v0.5 overhaul (Studio-verified)

**Verdict: READY FOR APPROVAL** · 2026-11-21 · base `main` · head `7cf8658` (+ uncommitted)

## Changed files
```
games/grow-a-monster/CHANGELOG.md                  |  46 ++
 games/grow-a-monster/README.md                     |  16 +-
 games/grow-a-monster/TESTING-v0.5.md               |  36 ++
 games/grow-a-monster/default.project.json          |   3 +
 games/grow-a-monster/rbxtest.json                  |  27 ++
 games/grow-a-monster/src/client/Client.client.luau |  54 ++-
 games/grow-a-monster/src/client/Feel.luau          |  34 +-
 games/grow-a-monster/src/client/FoodFlight.luau    |   4 +-
 games/grow-a-monster/src/client/Guide.luau         |  40 +-
 games/grow-a-monster/src/client/Hud.luau           |  83 +++-
 games/grow-a-monster/src/client/Plants.luau        | 185 ++++++++
 games/grow-a-monster/src/client/Stealth.luau       | 124 ++++++
 games/grow-a-monster/src/client/TestProbe.luau     |  65 +++
 games/grow-a-monster/src/server/Companion.luau     |   6 +-
 games/grow-a-monster/src/server/Data.luau          |  11 +
 games/grow-a-monster/src/server/Grove.luau         | 130 ++++--
 games/grow-a-monster/src/server/Main.server.luau   | 231 +++++++---
 games/grow-a-monster/src/server/Tests.luau         | 462 ++++++++++++++++++++
 games/grow-a-monster/src/server/World.luau         |   2 +-
 games/grow-a-monster/src/shared/Config.luau        |  60 ++-
 games/grow-a-monster/src/shared/Rules.luau         |  98 +++++
 games/grow-a-monster/tests/economy.luau            | 147 +++++++
 games/grow-a-monster/tests/run.luau                | 333 +++++++++++++++
 learning/Lessons Log.md                            |  29 ++
 reviews/2026-11-20-grow-a-monster-v0-5-overhaul.md | 475 +++++++++++++++++++++
 .../grow-a-monster/20261120-235837-smoke.json      |  89 ++++
 .../grow-a-monster/20261120-235949-loop.json       |  83 ++++
 .../grow-a-monster/20261121-000045-stealth.json    |  48 +++
 .../grow-a-monster/20261121-000333-multi.json      | 112 +++++
 .../grow-a-monster/20261121-000444-multi.json      | 112 +++++
 test-reports/grow-a-monster/latest-loop.json       |  83 ++++
 test-reports/grow-a-monster/latest-multi.json      | 112 +++++
 test-reports/grow-a-monster/latest-smoke.json      |  89 ++++
 test-reports/grow-a-monster/latest-stealth.json    |  48 +++
 34 files changed, 3327 insertions(+), 150 deletions(-)
```

**game code**
- `M` games/grow-a-monster/src/client/Client.client.luau
- `M` games/grow-a-monster/src/client/Feel.luau
- `M` games/grow-a-monster/src/client/FoodFlight.luau
- `M` games/grow-a-monster/src/client/Guide.luau
- `M` games/grow-a-monster/src/client/Hud.luau
- `A` games/grow-a-monster/src/client/Plants.luau
- `A` games/grow-a-monster/src/client/Stealth.luau
- `A` games/grow-a-monster/src/client/TestProbe.luau
- `M` games/grow-a-monster/src/server/Companion.luau
- `M` games/grow-a-monster/src/server/Data.luau
- `M` games/grow-a-monster/src/server/Grove.luau
- `M` games/grow-a-monster/src/server/Main.server.luau
- `A` games/grow-a-monster/src/server/Tests.luau
- `M` games/grow-a-monster/src/server/World.luau
- `M` games/grow-a-monster/src/shared/Config.luau
- `A` games/grow-a-monster/src/shared/Rules.luau
- `A` games/grow-a-monster/tests/economy.luau
- `A` games/grow-a-monster/tests/run.luau

**game files**
- `M` games/grow-a-monster/CHANGELOG.md
- `M` games/grow-a-monster/README.md
- `M` games/grow-a-monster/TESTING-v0.5.md
- `M` games/grow-a-monster/default.project.json
- `A` games/grow-a-monster/rbxtest.json

**notes**
- `M` learning/Lessons Log.md
- `M` reviews/2026-11-20-grow-a-monster-v0-5-overhaul.md

**test reports**
- `A` test-reports/grow-a-monster/20261120-235837-smoke.json
- `A` test-reports/grow-a-monster/20261120-235949-loop.json
- `A` test-reports/grow-a-monster/20261121-000045-stealth.json
- `A` test-reports/grow-a-monster/20261121-000333-multi.json
- `A` test-reports/grow-a-monster/20261121-000444-multi.json
- `??` test-reports/grow-a-monster/20261121-001102-smoke.json
- `??` test-reports/grow-a-monster/20261121-001154-loop.json
- `??` test-reports/grow-a-monster/20261121-001314-stealth.json
- `??` test-reports/grow-a-monster/20261121-001424-multi.json
- `M` test-reports/grow-a-monster/latest-loop.json
- `M` test-reports/grow-a-monster/latest-multi.json
- `M` test-reports/grow-a-monster/latest-smoke.json
- `M` test-reports/grow-a-monster/latest-stealth.json

## Evidence
- Compile: luau-compile not installed here (CI compiles every push)
- Lint/type/format (`dev/lint/lint.py`, exit 0):
```
[lint] 2 projects � findings: luau-lsp 23, selene 10, stylua 26 � baseline 68 � new 0 � fixed 9
```
- Studio tests `grow-a-monster`: `smoke`: completed, 0 FAIL, saved 2026-11-21T00:11:02-08:00; `loop`: completed, 0 FAIL, saved 2026-11-21T00:11:54-08:00; `stealth`: completed, 0 FAIL, saved 2026-11-21T00:13:14-08:00; `multi`: completed, 0 FAIL, saved 2026-11-21T00:14:24-08:00

## Screenshots
- C:\Users\jm403\.claude\projects\C--Users-jm403-OneDrive-Documents-GitHub-v2-vault\6db29584-d9a4-4fa2-9f22-d202182d423e\tool-results\mcp-Roblox_Studio-blob-1795248428197-xpi0px.jpg
- C:\Users\jm403\.claude\projects\C--Users-jm403-OneDrive-Documents-GitHub-v2-vault\6db29584-d9a4-4fa2-9f22-d202182d423e\tool-results\mcp-Roblox_Studio-blob-1795248443064-funv1e.jpg
- C:\Users\jm403\.claude\projects\C--Users-jm403-OneDrive-Documents-GitHub-v2-vault\6db29584-d9a4-4fa2-9f22-d202182d423e\tool-results\mcp-Roblox_Studio-blob-1795248451597-xhtj9z.jpg
- C:\Users\jm403\.claude\projects\C--Users-jm403-OneDrive-Documents-GitHub-v2-vault\6db29584-d9a4-4fa2-9f22-d202182d423e\tool-results\mcp-Roblox_Studio-blob-1795248547508-e729zy.jpg

## High-stakes areas touched (read the vault notes' Common mistakes + Checklist)
- player data / DataStore
- remotes / security

## Owner decision
- [ ] Approve  - [ ] Ask for changes  - [ ] Reject
- Notes:

## Diff (first 400 lines)
```diff
diff --git a/games/grow-a-monster/CHANGELOG.md b/games/grow-a-monster/CHANGELOG.md
new file mode 100644
index 0000000..bc098b3
--- /dev/null
+++ b/games/grow-a-monster/CHANGELOG.md
@@ -0,0 +1,46 @@
+---
+title: Grow a Monster - Changelog
+tags: [grow-a-monster, changelog]
+---
+
+# Grow a Monster — Changelog
+
+Back to [[README]] · Test log: [[TESTING-v0.5]]
+
+## v0.5 (2026-11-20, branch `grow-a-monster-overhaul`, not in Studio yet)
+
+Everything below passed the offline checks (`lune run games/grow-a-monster/tests/run.luau`: 229 checks, all 25 scripts compile; `rojo build` OK). **None of it has run in Studio yet**: see [[TESTING-v0.5]].
+
+### Core loop
+- **FEED throws your whole stack** as one quick volley (0.22 s apart) instead of one press per snack. Each snack after the first in a volley is worth +10% (up to +100%), so carrying more past the Gardener pays. "COMBO xN!" pops over the FEED button, and the gulp pitch rises along the combo. Your best combo is saved (`BestCombo`).
+- **Plant cooldowns are per player.** Before, one player shaking a plant emptied it for the whole server, so 8 players shared one Golden Melon every 150 s. Now each player has their own regrow timer, and each client hides only the fruit that player picked. Golden Melon regrow went from 150 s to 90 s (per player).
+- **Stealth you can read.** A "HE SEES YOU!" meter fills while the Gardener watches you carry snacks, the screen edges glow coral, and a "HIDDEN in the grass" chip shows in tall grass. Catch time went from 0.35 s to 0.8 s, because 0.35 s was shorter than a reaction.
+
+### First 60 seconds
+- **Your own Snack Bush on your plot** (safe, owner-only, 3 apples per shake, 30 s regrow). Objective 1 now reads "Shake your snack bush, then feed your monster!", and the guide line points at the bush. Before, the first feed needed a walk to the Grove (30–50 s on far plots).
+- Shake feedback: the plant wiggles and drops leaves, and you get a toast like "+3 Apples! Now feed your monster."
+- Getting caught now shows your snacks bursting off you and jolts the camera, with a shorter message.
+
+### Progression
+- **12 objectives** (was 5): combos, the Snack Sack and the Giant Lunchbox (previously nothing pointed at them), 3 Golden Melons, and Size 1K and 10K for Wings and the Crown. After those, 3 repeat objectives take turns (was one "feed 10" forever). Objectives 1–5 keep their type and goal, so v0.4 saves land on the same step.
+- **Next look on the HUD:** the Size card shows "Next: Bow at 100" with a progress bar.
+- An objective completed: sparkles on your monster as well as confetti.
+
+### UI and mobile
+- Objective card 300 → 270 px wide, so it clears the stats chips on small landscape phones. Objective texts are 8 words or fewer (this is a test check).
+- FEED button colour: the "too far" check ran every 0.25 s and erased the empty-hands dimming. One function now decides the colour.
+- Input: F and R2 always try to feed (you get a hint when your hands are empty); a mouse click only feeds when you carry something. This also removes the deprecated `Enum.KeyCode.Unknown` comparison.
+
+### Fixes and performance
+- Golden Melon crumbs are gold (they were red Apple crumbs).
+- Thrown food scales with the companion's scale range (it used the old v0.2 blob's, so it barely grew).
+- Guide line: the Backpack Stand position is found once (it scanned every part in the Grove every frame during objective 3), and the nearest plant is picked 5×/s instead of every frame.
+- A feed volley can never leave a player stuck: it runs in a `pcall`, and the busy flag is always cleared.
+
+### Code and tests
+- `Shared/Rules.luau`: income, capacity, objectives, combo, rewards, offline earnings and next look as pure functions, used by the server and the HUD.
+- `tests/run.luau` (Lune, offline): compiles every script; checks config (objective chain, combo goals vs backpack owned by then, v0.4 index stability, 8-word texts, sound ids, plants, plot bush); checks Rules maths; checks save migration (v0.4 save keeps everything and gains `BestCombo`, bad values cleaned, newer versions refused).
+- `server/Tests.luau` + `rbxtest.json`: Studio suites `smoke`, `loop` (bush → volley → growth/combo/objective/cooldown, owner-only bush) and `stealth` (meter rises, catch after the grace time, empty hands ignored, grass sets Hidden). They only run under rbxtest in Studio, and `loop` refuses to touch a real DataStore save.
+
+### Save data
+- One additive field, `BestCombo` (default 0, filled by `migrate`). Schema version is still 1. Rollback-safe: v0.4 servers keep unknown keys untouched.
diff --git a/games/grow-a-monster/README.md b/games/grow-a-monster/README.md
index f3a182d..61c366c 100644
--- a/games/grow-a-monster/README.md
+++ b/games/grow-a-monster/README.md
@@ -1,12 +1,21 @@
 # Grow a Monster
 
-> **Status (2026-11-19): archived.** Paused in favor of [[games/snatch-the-sun/DESIGN|Snatch the Sun]]. Kept for a possible return; nothing deleted.
+> **Status (2026-11-20): back in development.** The v0.5 overhaul is on branch `grow-a-monster-overhaul` (not merged, not yet run in Studio). What changed: [[CHANGELOG]] · what still needs Studio: [[TESTING-v0.5]].
 
 
 > Sneak snacks out of the Grumpy Gardener's grove and feed your monster until it's huge.
 
 Idea source: [[Game Ideas]] (#2). Why it changed in v0.4: [[AUDIT-2026-11-19]] · [[New Roblox Hits - Design Lessons (Nov 2026)]] · [[DESIGN-v0.4-overhaul]] · Test log: [[TESTING-v0.4]]
 
+## v0.5: overhaul (2026-11-20)
+
+- **Your own Snack Bush** on your plot: the first feed happens about 10 s after spawn, no trip needed.
+- **FEED throws the whole stack** as a combo volley (+10% per snack, up to +100%): carrying more is worth the risk.
+- **Per-player plant cooldowns**: nobody can empty the Grove or take the Golden Melon away from everyone else.
+- **Readable stealth**: "HE SEES YOU!" meter, edge glow, HIDDEN chip; catch time 0.35 s → 0.8 s.
+- **12 objectives + 3 rotating repeats**, and a "Next look" bar on the HUD.
+- **Tests**: `lune run games/grow-a-monster/tests/run.luau` (offline) and `/rbx-test grow-a-monster` (Studio suites smoke, loop, stealth).
+
 ## v0.4: Snack Grove (2026-11-19)
 
 The old loop was "press THROW forever". Now food has to be **won**:
@@ -57,6 +66,11 @@ Look: bright, cute-cartoony, cozy (Grow a Garden with a goofy edge). One palette
 | `src/shared/Props.luau` | ReplicatedStorage.Shared | Flowers, trees, bushes, rocks, crown |
 | `src/shared/FoodModels.luau` | ReplicatedStorage.Shared | The 6 food shapes |
 | `src/shared/Format.luau` | ReplicatedStorage.Shared | 1.2K / 3.4M number format |
+| `src/shared/Rules.luau` | ReplicatedStorage.Shared | v0.5: game maths (income, capacity, objectives, combo, rewards, offline, next look), shared by server and HUD |
+| `src/server/Tests.luau` | ServerScriptService | v0.5: Studio-only rbxtest suites (smoke, loop, stealth) |
+| `src/client/Plants.luau` | StarterPlayerScripts | v0.5: per-player plant fruit/prompt state, shake wiggle + leaves |
+| `src/client/Stealth.luau` | StarterPlayerScripts | v0.5: seen meter, edge glow, HIDDEN chip |
+| `tests/run.luau` | (offline, Lune) | v0.5: compile + config/rules/save-migration checks |
 | `src/server/Main.server.luau` | ServerScriptService | Plots, feeding, objectives, backpacks, companions following, income, leaderboard, fall safety |
 | `src/server/Grove.luau` | ServerScriptService | Snack Grove island, bridge, plants, tall grass, Grumpy Gardener (patrol + sight), carrying, backpack stand |
 | `src/server/Companion.luau` | ServerScriptService | Rigged monster companion: follow/wait, R15 animations, scaling, milestone looks, name tag |
diff --git a/games/grow-a-monster/TESTING-v0.5.md b/games/grow-a-monster/TESTING-v0.5.md
new file mode 100644
index 0000000..10f4ef5
--- /dev/null
+++ b/games/grow-a-monster/TESTING-v0.5.md
@@ -0,0 +1,36 @@
+---
+title: Grow a Monster - v0.5 Test Log
+date: 2026-11-20
+tags: [testing, grow-a-monster]
+---
+
+# Grow a Monster — v0.5 Test Log (2026-11-20)
+
+Changes: [[CHANGELOG]] · Previous: [[TESTING-v0.4]]
+
+**Studio was not open during this session** (`list_roblox_studios` returned no instances), so everything here is offline validation. Nothing in v0.5 has been seen running yet.
+
+## Verified offline
+
+| Check | Command | Result |
+|---|---|---|
+| All 25 scripts compile (Luau syntax) | `lune run games/grow-a-monster/tests/run.luau` | PASS |
+| Config, Rules maths, save migration (229 checks) | same | 229 passed, 0 failed |
+| The runner catches failures | planted a syntax error and `CaughtGrace = 0.3` | 3 FAIL reported, then removed |
+| Rojo project builds (incl. TestHarness mapping) | `tools\rojo.exe build games/grow-a-monster/default.project.json -o <tmp>.rbxl` | PASS |
+
+## Not run: needs the repo's lint toolchain
+
+`python dev/lint/lint.py` (selene, luau-lsp type checks, StyLua) could not run: Rokit is installed in `~/.rokit`, but the four tools need a one-time interactive trust. Run `rokit install` in the repo folder and answer yes for each tool. Until then, **type errors that Luau's compiler doesn't catch** (wrong field names, nil misuse) are unchecked.
+
+## Needs Studio (in order)
+
+1. `/rbx-test grow-a-monster` runs `smoke`, `loop` and `stealth` (written, never run). Run with "Enable Studio Access to API Services" **off** so `loop` runs on a temporary profile.
+2. Hands-on, first 60 s: spawn → bush prompt visible beside you → shake → "+3 Apples" toast → FEED → volley, combo pops, objective 1 done in about 10 s.
+3. Plot bush placement: plot-local (-12, -16), turned 35°. Check that it doesn't clip the stepping stones, the lanterns (Size 50 decor) or the camera at spawn, on several plots.
+4. Stealth feel: meter, edge glow, HIDDEN chip readable; 0.8 s grace not too easy. Tune `Config.Grove.CaughtGrace`.
+5. Volley feel: 0.22 s interval with hops every other snack; the monster facing; FoodFlight at max scale.
+6. Two players: both shake the same Golden Melon (each gets one; the fruit stays visible for the other); someone else's bush refuses with a toast; plot reuse after a player leaves gives the new owner a ripe bush.
+7. Phone emulator: objective card (270 px) vs stats chips; combo label vs the "Too far" label; seen meter vs toast (y 160 vs 96–154).
+8. StreamingEnabled: if the place streams, check that fruit hidden before a plant streamed in still hides (Plants.luau applies state when a plant model arrives, not when its parts stream in later).
+9. Sound: `Config.Sounds.Spotted` is empty on purpose (no id was verified). Pick a Creator Store id in Studio.
diff --git a/games/grow-a-monster/default.project.json b/games/grow-a-monster/default.project.json
index 2989397..9247a82 100644
--- a/games/grow-a-monster/default.project.json
+++ b/games/grow-a-monster/default.project.json
@@ -5,6 +5,9 @@
     "ReplicatedStorage": {
       "Shared": {
         "$path": "src/shared"
+      },
+      "TestHarness": {
+        "$path": "../../dev/rbxtest/luau"
       }
     },
     "ServerScriptService": {
diff --git a/games/grow-a-monster/rbxtest.json b/games/grow-a-monster/rbxtest.json
new file mode 100644
index 0000000..f2926df
--- /dev/null
+++ b/games/grow-a-monster/rbxtest.json
@@ -0,0 +1,27 @@
+{
+  "name": "grow-a-monster",
+  "rojoProject": "default.project.json",
+  "suites": [
+    {
+      "name": "smoke",
+      "mode": "solo",
+      "timeoutS": 120
+    },
+    {
+      "name": "loop",
+      "mode": "solo",
+      "timeoutS": 150
+    },
+    {
+      "name": "stealth",
+      "mode": "solo",
+      "timeoutS": 150
+    },
+    {
+      "name": "multi",
+      "mode": "multi",
+      "players": 2,
+      "timeoutS": 240
+    }
+  ]
+}
diff --git a/games/grow-a-monster/src/client/Client.client.luau b/games/grow-a-monster/src/client/Client.client.luau
index f362143..55a5602 100644
--- a/games/grow-a-monster/src/client/Client.client.luau
+++ b/games/grow-a-monster/src/client/Client.client.luau
@@ -1,4 +1,4 @@
--- Grow a Monster: client entry (v0.4 Snack Grove). Wires input, server attributes and remotes to the
+-- Grow a Monster: client entry (v0.5). Wires input, server attributes and remotes to the
 -- HUD, guide line and effects. The client only ASKS the server to "throw" (feed the top carried snack);
 -- it never decides snacks, coins, size or objectives.
 local Players = game:GetService("Players")
@@ -20,6 +20,9 @@ local UI = require(script.Parent.UI)
 local Hud = require(script.Parent.Hud)
 local Feel = require(script.Parent.Feel)
 local Guide = require(script.Parent.Guide)
+local Plants = require(script.Parent.Plants)
+local Stealth = require(script.Parent.Stealth)
+require(script.Parent.TestProbe).start() -- Studio rbxtest sessions only
 
 local player = Players.LocalPlayer
 
@@ -27,6 +30,7 @@ Sound.preload()
 Decor.start()
 MonsterView.start()
 FoodFlight.start()
+Plants.start()
 
 ---------------------------------------------------------------------------
 -- My monster
@@ -93,7 +97,8 @@ Hud.build({
 })
 Hud.setShopVisible(false) -- v0.4: upgrades are sold at the Backpack Stand in the world
 Feel.start(Hud)
-Guide.start(myMonster)
+Guide.start(myMonster, Plants)
+Stealth.start()
 
 local function refreshAll()
 	local coins = player:GetAttribute("Coins") or 0
@@ -133,7 +138,9 @@ end)
 task.spawn(function()
 	while true do
 		task.wait(0.25)
-		Hud.setFar((player:GetAttribute("Carrying") or 0) > 0 and isTooFar(myMonster()))
+		-- not inside the Grove: there "too far, go home" is wrong advice while you're still picking
+		local inGrove = player:GetAttribute("InGrove") == true
+		Hud.setFar(not inGrove and (player:GetAttribute("Carrying") or 0) > 0 and isTooFar(myMonster()))
 	end
 end)
 
@@ -186,13 +193,11 @@ UserInputService.InputBegan:Connect(function(input, gameProcessed)
 	if gameProcessed then
 		return -- clicked a button or typing in chat
 	end
-	if input.KeyCode == Enum.KeyCode.F
-		or input.UserInputType == Enum.UserInputType.MouseButton1
-		or input.KeyCode == Enum.KeyCode.ButtonR2
-	then
-		if (player:GetAttribute("Carrying") or 0) > 0 or input.KeyCode ~= Enum.KeyCode.Unknown then
-			throw()
-		end
+	-- F and R2 always try (throw() explains empty hands); a world click only feeds when you carry something.
+	local key = input.KeyCode == Enum.KeyCode.F or input.KeyCode == Enum.KeyCode.ButtonR2
+	local click = input.UserInputType == Enum.UserInputType.MouseButton1 and (player:GetAttribute("Carrying") or 0) > 0
+	if key or click then
+		throw()
 	end
 end)
 
@@ -229,23 +234,44 @@ MonsterView.onMilestone = function(model, milestone, isMine)
 	end
 end
 
-FxRemote.OnClientEvent:Connect(function(kind, a, b, c)
+FxRemote.OnClientEvent:Connect(function(kind, a, b, c, d, e)
 	if kind == "Throw" and typeof(a) == "Instance" then
 		FoodFlight.launch(a, b, c)
 	elseif kind == "Eat" and typeof(a) == "Instance" then
 		local growth = tonumber(c) or 1
-		Feel.ate(a, b, growth, a:GetAttribute("OwnerUserId") == player.UserId)
+		local combo = tonumber(d) or 1
+		local mine = a:GetAttribute("OwnerUserId") == player.UserId
+		Feel.ate(a, b, growth, mine, combo)
+		if mine then
+			Hud.combo(combo)
+			if e == true then
+				Hud.toast(`New best combo: x{combo}!`, "good")
+			end
+		end
 	elseif kind == "Picked" then
 		Sound.play("Shake")
 		UI.pop(Hud.throwButton(), 1.15)
+		Plants.shaken(if type(c) == "string" then c else nil, b)
+		local snack = Config.Snacks[a]
+		local count = tonumber(d) or 1
+		if snack and count > 1 then
+			Hud.toast(`+{count} {snack.Name}s! Now feed your monster.`, "good")
+		end
+	elseif kind == "Plant" and type(a) == "string" and type(b) == "number" then
+		Plants.picked(a, b)
 	elseif kind == "Caught" then
 		Sound.play("Caught")
 		flash(Config.Palette.Coral, 0.35)
-		Hud.toast("BONK! The Gardener caught you and took your snacks. Hide in the tall grass!", "warn")
+		Feel.caught()
+		Hud.toast("BONK! Caught! Hide in tall grass next time.", "warn")
 	elseif kind == "Objective" then
 		Sound.play("Milestone")
 		Feel.purchased()
-		Hud.toast(`Done! +{tonumber(b) or 0} coins`, "good")
+		local monster = myMonster()
+		if monster then
+			Feel.milestone(monster) -- sparkles on your monster too: it's the one being fed
+		end
+		Hud.toast(`Goal done! +{tonumber(b) or 0} coins`, "good")
 	elseif kind == "Bought" then
 		Sound.play("Purchase")
 		Feel.purchased()
diff --git a/games/grow-a-monster/src/client/Feel.luau b/games/grow-a-monster/src/client/Feel.luau
index 6850ab6..4fb52c1 100644
--- a/games/grow-a-monster/src/client/Feel.luau
+++ b/games/grow-a-monster/src/client/Feel.luau
@@ -57,6 +57,15 @@ for _, food in Config.Foods do
 		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.6, 0.1), NumberSequenceKeypoint.new(1, 1) }),
 	})
 end
+-- v0.5: snacks that aren't shop foods get their own crumb colour (was: red Apple crumbs for everything)
+crumbs.GoldenMelon = emitter({
+	Color = ColorSequence.new(Config.FoodColors.Gold, P.Cream),
+	LightEmission = 0.6,
+	Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 0) }),
+	Lifetime = NumberRange.new(0.4, 0.8),
+	Speed = NumberRange.new(12, 22),
+	Drag = 3,
+})
 -- one big soft flash at the mouth: the "payoff" frame of the bite
 local flash = emitter({
 	Color = ColorSequence.new(P.Cream),
@@ -224,7 +233,8 @@ function Feel.start(hudModule)
 end
 
 -- A monster ate. mine = it's the local player's monster.
-function Feel.ate(serverModel, foodId: string, growth: number, mine: boolean)
+-- combo: position of this snack in its FEED volley (1 = first). Higher combos sound higher.
+function Feel.ate(serverModel, foodId: string, growth: number, mine: boolean, combo: number?)
 	local mouth = MonsterView.mouthPosition(serverModel)
 	if not mouth then
 		return
@@ -239,7 +249,8 @@ function Feel.ate(serverModel, foodId: string, growth: number, mine: boolean)
 	end
 	local big = math.clamp(0.8 + math.log10(math.max(growth, 1)) * 0.35, 0.8, 1.8)
 	floatNumber(mouth + Vector3.new(0, 1.5 * scale, 0), `+{Format.short(growth)}`, if growth >= F.BumpMinGrowth then P.Bubblegum else P.Sunny, big)
-	Sound.play("Gulp", math.clamp(1.12 - math.log10(math.max(growth, 1)) * 0.08, 0.8, 1.15))
+	local n = math.clamp(combo or 1, 1, 12)
+	Sound.play("Gulp", math.clamp(1.12 - math.log10(math.max(growth, 1)) * 0.08, 0.8, 1.15) * (1 + (n - 1) * 0.04))
 	flyCoins(mouth, math.clamp(1 + math.floor(math.log10(math.max(growth, 1)) * 2), 1, F.CoinFlyMax))
 	bump(growth)
 end
@@ -253,6 +264,25 @@ function Feel.purchased()
 	end
 end
 
+-- Caught by the Gardener: your snacks burst off your head, and the camera jolts.
+function Feel.caught()
+	local character = game:GetService("Players").LocalPlayer.Character
+	local root = character and character:FindFirstChild("HumanoidRootPart")
+	if not root then
+		return
+	end
+	local top = root.Position + Vector3.new(0, 4, 0)
+	burst(crumbs.Burger or crumbs[Config.StartingFood], top, 18)
+	burst(crumbs[Config.StartingFood], top, 12)
+	burst(flash, top, 1)
+	local camera = workspace.CurrentCamera
+	if camera and F.ScreenBump then
+		baseFov = baseFov or camera.FieldOfView
+		camera.FieldOfView = baseFov + 6
+		TweenService:Create(camera, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { FieldOfView = baseFov }):Play()
+	end
+end
+
 -- New look unlocked: sparkles round the monster.
 function Feel.milestone(serverModel)
 	local mouth = MonsterView.mouthPosition(serverModel)
diff --git a/games/grow-a-monster/src/client/FoodFlight.luau b/games/grow-a-monster/src/client/FoodFlight.luau
index deaad7a..e7df8b9 100644
--- a/games/grow-a-monster/src/client/FoodFlight.luau
+++ b/games/grow-a-monster/src/client/FoodFlight.luau
@@ -25,7 +25,9 @@ function FoodFlight.launch(serverModel, foodId: string, from: Vector3)
 	end
 	local model = FoodFlight.makeFood(foodId)
 	-- bigger food for bigger monsters so it still reads (up to 2.5x at max size)
-	local frac = (MonsterView.scaleOf(serverModel) - Config.MinScale) / math.max(Config.MaxScale - Config.MinScale, 1)
+	-- v0.5: uses the companion's scale range (it was still using the old v0.2 blob's, so food barely grew)
+	local C = Config.Companion
+	local frac = (MonsterView.scaleOf(serverModel) - C.MinScale) / math.max(C.MaxScale - C.MinScale, 1)
 	Build.scaleModel(model, 1 + 1.5 * math.clamp(frac, 0, 1))
 	model:PivotTo(CFrame.new(from))
 	model.Parent = folder
diff --git a/games/grow-a-monster/src/client/Guide.luau b/games/grow-a-monster/src/client/Guide.luau
index 7fba0f4..d575c23 100644
--- a/games/grow-a-monster/src/client/Guide.luau
+++ b/games/grow-a-monster/src/client/Guide.luau
@@ -51,7 +51,23 @@ local function nearestRipePlant(from: Vector3, wantKind: string?)
 	return best
 end
 
-function Guide.start(myMonster)
+-- The Backpack Stand never moves: find it once (v0.4 scanned the whole Grove every frame).
+local standPos
+local function backpackStand(): Vector3?
+	if standPos then
+		return standPos
+	end
+	local grove = workspace:FindFirstChild("SnackGrove")
+	for _, d in (grove and grove:GetDescendants() or {}) do
+		if d:IsA("ProximityPrompt") and d.ObjectText == "Backpack Stand" then
+			standPos = d.Parent.Position
+			break
+		end
+	end
```
