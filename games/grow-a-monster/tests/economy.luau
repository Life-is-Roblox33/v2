--!nocheck
-- Economy simulation for the v0.5 feed combo (offline, uses the real Config and Rules).
--   lune run games/grow-a-monster/tests/economy.luau
-- Models a player who does Grove runs: fill the backpack with a snack mix, feed one volley, repeat.
-- Assumptions are printed with the results; they are estimates, not playtest numbers.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local ROOT = "games/grow-a-monster/src/shared"
local cache = {}
local function load(name)
	if cache[name] then
		return cache[name]
	end
	local env = {
		Color3 = roblox.Color3,
		Vector3 = roblox.Vector3,
		CFrame = roblox.CFrame,
		script = { Parent = setmetatable({}, {
			__index = function(_, k)
				return k
			end,
		}) },
		require = function(k)
			return load(k)
		end,
	}
	cache[name] = luau.load(fs.readFile(`{ROOT}/{name}.luau`), { environment = env })()
	return cache[name]
end
local Config = load("Config")
local Rules = load("Rules")

-- 1. Value of one volley by stack size (Burgers, the middle snack), vs no combo.
print("Stack | volley growth (combo) | without combo | bonus")
for _, k in { 1, 3, 5, 8, 11, 12 } do
	local with = 0
	for n = 1, k do
		with += (Rules.feedReward("Burger", n))
	end
	local without = k * Config.Snacks.Burger.Growth
	print(string.format("%5d | %21d | %13d | +%d%%", k, with, without, math.floor((with / without - 1) * 100 + 0.5)))
end

-- 2. Hoarding: is a full stack worth the risk? Expected value of carrying k snacks when every extra
-- snack picked in the Grove adds a chance q of being caught (losing the whole stack).
print("\nCatch risk per extra snack q | best stack size (Burgers, combo on)")
for _, q in { 0.02, 0.05, 0.1, 0.2 } do
	local bestK, bestEV = 1, 0
	for k = 1, 12 do
		local value = 0
		for n = 1, k do
			value += (Rules.feedReward("Burger", n))
		end
		local ev = value * (1 - q) ^ (k - 1)
		if ev > bestEV then
			bestK, bestEV = k, ev
		end
	end
	print(string.format("%27.2f | %d", q, bestK))
end

-- 3. Pace: walk the objective list with a simple run model and report time per objective.
-- Run model: 25 s walk + 6 s per snack picked; snack mix by backpack tier; one Golden Melon every 90 s
-- when an objective asks for it; passive income every second.
local mixes = {
	{ "Apple", "Apple", "Burger" },
	{ "Apple", "Burger", "Burger", "Cake" },
	{ "Burger", "Burger", "Cake", "Cake" },
	{ "Burger", "Cake", "Cake", "Cake" },
}
local data = { Coins = 0, Size = 1, Backpack = 1, Shoes = 1, Objective = 1, ObjectiveProgress = 0, BestCombo = 0 }
local t = 0
local log = {}
local function tick(seconds)
	for _ = 1, seconds do
		data.Coins += Rules.incomePerSecond(data.Size)
	end
	t += seconds
end
local function feedVolley(stack)
	for n, id in stack do
		local g, c = Rules.feedReward(id, n)
		data.Size += g
		data.Coins += c
		Rules.countFed(data, id, n)
	end
end
local function complete()
	for _ = 1, 5 do
		local obj = Rules.objective(data.Objective)
		local p, goal = Rules.objectiveStatus(data)
		if p < goal then
			return
		end
		data.Coins += obj.Coins
		table.insert(
			log,
			string.format(
				"%2d %-42s done at %5.1f min, Size %6d, Coins %7d",
				data.Objective,
				obj.Text,
				t / 60,
				data.Size,
				data.Coins
			)
		)
		data.Objective += 1
		data.ObjectiveProgress = 0
	end
end
local guard = 0
while data.Objective <= #Config.Objectives and guard < 5000 do
	guard += 1
	local obj = Rules.objective(data.Objective)
	-- buy the next backpack as soon as it's affordable (the stand is on the way)
	local nextPack = Rules.nextBackpack(data.Backpack)
	if nextPack and data.Coins >= nextPack.Price then
		data.Coins -= nextPack.Price
		data.Backpack = nextPack.Level
	end
	local nextShoes = Rules.nextShoes(data.Shoes)
	if nextShoes and data.Coins >= nextShoes.Price then
		data.Coins -= nextShoes.Price
		data.Shoes = nextShoes.Level
		table.insert(log, string.format("   bought %-36s at %5.1f min", nextShoes.Name, t / 60))
	end
	local cap = Rules.capacity(data.Backpack)
	local mix = mixes[data.Backpack]
	local stack = {}
	for i = 1, cap do
		stack[i] = mix[(i - 1) % #mix + 1]
	end
	if obj.Type == "Golden" then
		stack[cap] = "GoldenMelon"
		tick(math.max(0, 90 - (25 + 6 * cap)))
	end
	tick(25 + 6 * cap)
	feedVolley(stack)
	complete()
end
print("\nPace with the run model (25 s walk + 6 s per snack, backpack bought when affordable):")
for _, line in log do
	print(line)
end
print(string.format("Coins left unspent at the end: %d", data.Coins))
