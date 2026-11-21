-- Studio-only test suites for rbxtest (/rbx-test grow-a-monster). Main requires this module only
-- when RunService:IsStudio(), and the harness only runs a suite when StudioTestService passes one.
-- Suites drive the real server code (shake, feed volley, the Gardener) with a scripted player.
-- They refuse to touch a save that really persists (Studio with API access): those checks report INFO.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Rules = require(ReplicatedStorage.Shared.Rules)

local Tests = {}

local function result(list, test, checkName, ok, detail)
	table.insert(list, { test = test, check = checkName, status = if ok then "PASS" else "FAIL", detail = detail })
end

local function info(list, test, checkName, detail)
	table.insert(list, { test = test, check = checkName, status = "INFO", detail = detail })
end

local function waitFor(fn, timeout)
	local t0 = os.clock()
	while os.clock() - t0 < timeout do
		local v = fn()
		if v then
			return v
		end
		task.wait(0.1)
	end
	return nil
end

local function firstPlayerState(ctx)
	local player = waitFor(function()
		return Players:GetPlayers()[1]
	end, 20)
	local s = player and waitFor(function()
		return ctx.state[player]
	end, 20)
	local root = player
		and waitFor(function()
			return player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		end, 20)
	return player, s, root
end

local function plantById(ctx, id)
	for _, plant in ctx.Grove.plants() do
		if plant.Id == id then
			return plant
		end
	end
	return nil
end

local function standAt(root, position: Vector3)
	root.AssemblyLinearVelocity = Vector3.zero
	root.Parent:PivotTo(CFrame.new(position + Vector3.new(0, 3, 0)))
end

function Tests.start(ctx)
	local harnessFolder = ReplicatedStorage:FindFirstChild("TestHarness")
	if not harnessFolder then
		return -- harness not mapped in this build
	end
	local TH = require(harnessFolder.TestHarness)

	-- World, prompts and the player's published state.
	TH.register("smoke", {
		side = "server",
		timeout = 60,
		run = function()
			local r = {}
			result(r, "world", "Map built", workspace:FindFirstChild("Map") ~= nil)
			result(r, "world", "Snack Grove built", workspace:FindFirstChild("SnackGrove") ~= nil)
			local bushes = workspace:FindFirstChild("PlotBushes")
			result(
				r,
				"world",
				"one plot bush per plot",
				bushes ~= nil and #bushes:GetChildren() == Config.PlotCount,
				bushes and #bushes:GetChildren()
			)
			local groveCount = #ctx.Grove.plants() - Config.PlotCount
			result(r, "world", "grove plants match Config", groveCount == #Config.Grove.Plants, groveCount)
			result(r, "world", "Gardener exists", ctx.Grove.gardenerModel() ~= nil)
			local remotes = ReplicatedStorage:FindFirstChild("Remotes")
			for _, name in { "Throw", "Notify", "Fx" } do
				result(r, "world", `remote {name}`, remotes ~= nil and remotes:FindFirstChild(name) ~= nil)
			end
			local player, s = firstPlayerState(ctx)
			result(r, "player", "state loaded", s ~= nil)
			if player and s then
				result(
					r,
					"player",
					"Plot attribute",
					player:GetAttribute("Plot") == s.Plot,
					player:GetAttribute("Plot")
				)
				result(
					r,
					"player",
					"CarryCap published",
					player:GetAttribute("CarryCap") == Rules.capacity(s.Profile.Data.Backpack)
				)
				result(r, "player", "objective text published", type(player:GetAttribute("ObjText")) == "string")
				result(r, "player", "monster spawned", s.Monster ~= nil and s.Monster.Parent ~= nil)
			end
			return r
		end,
	})

	-- The core loop: plot bush -> 3 snacks -> one FEED volley -> growth, combo, objective, cooldown.
	TH.register("loop", {
		side = "server",
		timeout = 90,
		run = function()
			local r = {}
			local player, s, root = firstPlayerState(ctx)
			if not (player and s and root) then
				result(r, "setup", "player ready", false)
				return r
			end
			if s.Profile.State ~= "temporary" then
				info(
					r,
					"setup",
					"skipped: this Studio session saves to DataStores; run with API access off",
					s.Profile.State
				)
				return r
			end
			local data = s.Profile.Data
			data.Objective, data.ObjectiveProgress, data.Size, data.Coins, data.Backpack = 1, 0, 1, 0, 1
			ctx.Grove.dropAll(player)
			local bush = plantById(ctx, `P{s.Plot}`)
			result(r, "bush", "my plot bush exists", bush ~= nil)
			if not bush then
				return r
			end
			standAt(root, bush.Ground.Position + bush.Ground.LookVector * -4)
			task.wait(0.3)
			ctx.Grove.shake(player, bush)
			result(
				r,
				"bush",
				"one shake fills the pocket",
				player:GetAttribute("Carrying") == Config.PlotBush.Yield,
				player:GetAttribute("Carrying")
			)
			ctx.Grove.dropAll(player)
			ctx.Grove.shake(player, bush)
			result(
				r,
				"bush",
				"regrowing bush gives nothing",
				player:GetAttribute("Carrying") == 0,
				player:GetAttribute("Carrying")
			)

			-- someone else's bush is refused
			local other = plantById(ctx, `P{(s.Plot % Config.PlotCount) + 1}`)
			if other then
				standAt(root, other.Ground.Position + other.Ground.LookVector * -4)
				task.wait(0.3)
				ctx.Grove.shake(player, other)
				result(r, "bush", "other players' bushes refused", (player:GetAttribute("Carrying") or 0) == 0)
			end

			-- feed a full pocket of apples as one volley (fill directly: the bush is regrowing now)
			local grove = plantById(ctx, "G1")
			standAt(root, s.Monster.PrimaryPart.Position + Vector3.new(6, 0, 6))
			task.wait(0.5)
			local sizeBefore, coinsBefore = data.Size, data.Coins
			for _ = 1, 3 do
				table.insert(ctx.Grove.carried(player), "Apple")
			end
			local expected = 0
			for n = 1, 3 do
				expected += (Rules.feedReward("Apple", n))
			end
			ctx.startFeeding(player)
			local done = waitFor(function()
				return data.SnacksFed > 0 and #ctx.Grove.carried(player) == 0 and not s.Volley
			end, 6)
			task.wait(Config.FlightTime + 0.3)
			result(r, "feed", "volley emptied the stack", done ~= nil and #ctx.Grove.carried(player) == 0)
			result(
				r,
				"feed",
				"size grew by the combo rewards",
				data.Size - sizeBefore == expected,
				`{data.Size - sizeBefore} vs {expected}`
			)
			result(r, "feed", "best combo recorded", data.BestCombo >= 3, data.BestCombo)
			result(r, "feed", "objective 1 completed", data.Objective == 2, data.Objective)
			result(
				r,
				"feed",
				"coins = feed + objective reward",
				data.Coins - coinsBefore >= expected * Config.CoinsPerGrowth + Config.Objectives[1].Coins,
				data.Coins - coinsBefore
			)
			result(r, "feed", "volley flag cleared", s.Volley == false)
			info(r, "feed", "grove plant G1 present", grove ~= nil)
			return r
		end,
	})

	-- The Gardener: carrying in his sight fills the meter and catches you; tall grass hides you.
	TH.register("stealth", {
		side = "server",
		timeout = 90,
		run = function()
			local r = {}
			local player, s, root = firstPlayerState(ctx)
			local gardener = ctx.Grove.gardenerModel()
			if not (player and s and root and gardener) then
				result(r, "setup", "player and Gardener ready", false)
				return r
			end
			ctx.Grove.dropAll(player)
			table.insert(ctx.Grove.carried(player), "Apple")
			local maxSeen, caught = 0, false
			local t0 = os.clock()
			while os.clock() - t0 < 4 do
				local g = gardener.PrimaryPart or gardener:FindFirstChild("HumanoidRootPart")
				local spot = (g.CFrame * CFrame.new(0, 0, -10)).Position
				standAt(root, Vector3.new(spot.X, g.Position.Y, spot.Z))
				maxSeen = math.max(maxSeen, tonumber(player:GetAttribute("Suspicion")) or 0)
				if #ctx.Grove.carried(player) == 0 then
					caught = true
					break
				end
				task.wait(0.05)
			end
			local took = os.clock() - t0
			result(r, "gardener", "meter rose before the catch", maxSeen > 0, maxSeen)
			result(r, "gardener", "caught while carrying in sight", caught)
			result(
				r,
				"gardener",
				"catch waits for the grace time",
				took >= Config.Grove.CaughtGrace - 0.1,
				math.floor(took * 100) / 100
			)

			-- empty hands: never caught, meter stays 0
			task.wait(2)
			local stayed0 = true
			for _ = 1, 15 do
				local g = gardener:FindFirstChild("HumanoidRootPart")
				local spot = (g.CFrame * CFrame.new(0, 0, -10)).Position
				standAt(root, Vector3.new(spot.X, g.Position.Y, spot.Z))
				if (tonumber(player:GetAttribute("Suspicion")) or 0) > 0 then
					stayed0 = false
				end
				task.wait(0.1)
			end
			result(r, "gardener", "empty hands are ignored", stayed0)

			-- tall grass sets Hidden
			local patch = Config.Grove.Grass[1]
			local grove = workspace:FindFirstChild("SnackGrove")
			if grove then
				local dir = Vector3.new(math.cos(Config.Grove.Angle), 0, math.sin(Config.Grove.Angle))
				local center = dir * Config.Grove.Distance
				local groveCF = CFrame.lookAt(center, center - dir)
				standAt(root, groveCF:PointToWorldSpace(Vector3.new(patch[1], 0, patch[2])))
				local hidden = waitFor(function()
					return player:GetAttribute("Hidden") == true
				end, 2)
				result(r, "grass", "standing in tall grass sets Hidden", hidden == true)
			end
			ctx.Grove.dropAll(player)
			standAt(root, ctx.plotGround[s.Plot].Position + Vector3.new(0, 2, 0))
			return r
		end,
	})

	TH.start()
end

return Tests
