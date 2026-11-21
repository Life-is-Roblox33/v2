--!nocheck
-- Offline checks for Grow a Monster (no Studio needed). Run from the repo root:
--   lune run games/grow-a-monster/tests/run.luau
-- 1. every .luau file under src/ compiles (Luau syntax)
-- 2. unit tests for Shared/Config, Shared/Rules and the save migration in Server/Data
-- Roblox datatypes (Color3, Vector3, CFrame...) come from Lune's roblox library; services are stubs.
-- Exit code 0 = all passed, 1 = something failed.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local ROOT = "games/grow-a-monster/src"
local passed, failed = 0, 0
local function check(name: string, ok: boolean, detail: string?)
	if ok then
		passed += 1
	else
		failed += 1
		print(`FAIL  {name}{if detail then "  (" .. detail .. ")" else ""}`)
	end
end

---------------------------------------------------------------------------
-- 1. Compile everything
---------------------------------------------------------------------------
local files = {}
local function walk(dir: string)
	for _, name in fs.readDir(dir) do
		local path = `{dir}/{name}`
		if fs.isDir(path) then
			walk(path)
		elseif string.match(name, "%.luau$") then
			table.insert(files, path)
		end
	end
end
walk(ROOT)
table.sort(files)
for _, path in files do
	local ok, err = pcall(luau.compile, fs.readFile(path))
	check(`compile {path}`, ok, if ok then nil else tostring(err))
end

---------------------------------------------------------------------------
-- Module loader: script.Parent.X / ReplicatedStorage.Shared.X -> files, with Roblox datatypes.
---------------------------------------------------------------------------
local cache = {}
local loadModule

local function folderProxy(dir: string)
	return setmetatable({}, {
		__index = function(_, key)
			if key == "Parent" then
				return folderProxy(string.match(dir, "^(.*)/[^/]+$"))
			end
			return { __path = `{dir}/{key}.luau` }
		end,
	})
end

local fakeTask = {
	spawn = function() end, -- background loops (autosave) must not run in tests
	defer = function() end,
	delay = function() end,
	wait = function()
		return 0
	end,
}

local function fakeService(name: string)
	local signal = { Connect = function() end }
	return setmetatable({ Name = name, PlayerRemoving = signal, PlayerAdded = signal }, {
		__index = function(_, method)
			return function(_self, ...)
				if method == "GetDataStore" then
					error("no DataStores offline")
				elseif method == "IsStudio" then
					return false
				elseif method == "GenerateGUID" then
					return "test-guid"
				end
				return nil
			end
		end,
	})
end

local fakeGame = {
	JobId = "offline",
	GetService = function(_, name)
		if name == "ReplicatedStorage" then
			return { Shared = folderProxy(`{ROOT}/shared`) }
		end
		return fakeService(name)
	end,
	BindToClose = function() end,
}

function loadModule(path: string)
	if cache[path] ~= nil then
		return cache[path]
	end
	local dir = string.match(path, "^(.*)/[^/]+$")
	local env = {
		Color3 = roblox.Color3,
		Vector3 = roblox.Vector3,
		Vector2 = roblox.Vector2,
		CFrame = roblox.CFrame,
		NumberRange = roblox.NumberRange,
		UDim2 = roblox.UDim2,
		UDim = roblox.UDim,
		Enum = roblox.Enum,
		game = fakeGame,
		task = fakeTask,
		warn = function() end,
		script = { Parent = folderProxy(dir) },
		require = function(target)
			assert(type(target) == "table" and target.__path, "tests can only require project modules")
			return loadModule(target.__path)
		end,
	}
	local chunk = luau.load(fs.readFile(path), { debugName = path, environment = env })
	local result = chunk()
	cache[path] = result
	return result
end

local Config = loadModule(`{ROOT}/shared/Config.luau`)
local Rules = loadModule(`{ROOT}/shared/Rules.luau`)
local Data = loadModule(`{ROOT}/server/Data.luau`)

---------------------------------------------------------------------------
-- 2a. Config is well-formed
---------------------------------------------------------------------------
local types = { Deliver = true, Golden = true, Backpack = true, Shoes = true, Size = true, Combo = true }
local function words(text: string): number
	local n = 0
	for _ in string.gmatch(text, "%S+") do
		n += 1
	end
	return n
end
local lastSize = 0
for i, obj in Config.Objectives do
	check(`objective {i} type`, types[obj.Type] == true, obj.Type)
	check(`objective {i} goal > 0`, obj.Goal > 0)
	check(`objective {i} pays coins`, obj.Coins > 0)
	check(`objective {i} text <= 8 words`, words(obj.Text) <= 8, obj.Text)
	if obj.Type == "Backpack" then
		check(`objective {i} backpack exists`, Config.Backpacks[obj.Goal] ~= nil)
	elseif obj.Type == "Shoes" then
		check(`objective {i} shoes exist`, Config.Shoes[obj.Goal] ~= nil)
	elseif obj.Type == "Size" then
		check(`objective {i} size goals increase`, obj.Goal > lastSize)
		lastSize = obj.Goal
	elseif obj.Type == "Combo" then
		check(`objective {i} combo reachable with some backpack`, obj.Goal <= Config.Backpacks[#Config.Backpacks].Carry)
	end
end
-- A combo objective must be reachable with the backpack the player must own by then.
do
	local owned = 1
	for i, obj in Config.Objectives do
		if obj.Type == "Backpack" then
			owned = math.max(owned, obj.Goal)
		elseif obj.Type == "Combo" then
			check(
				`objective {i} combo fits the backpack owned by then`,
				obj.Goal <= Rules.capacity(owned),
				`needs {obj.Goal}, carry {Rules.capacity(owned)}`
			)
		end
	end
end
for i, obj in Config.RepeatObjectives do
	check(
		`repeat {i} type`,
		types[obj.Type] == true and obj.Type ~= "Backpack" and obj.Type ~= "Shoes" and obj.Type ~= "Size"
	)
	check(`repeat {i} text <= 8 words`, words(obj.Text) <= 8, obj.Text)
	if obj.Type == "Combo" then
		check(`repeat {i} combo fits the biggest backpack`, obj.Goal <= Rules.capacity(#Config.Backpacks))
	end
end
-- v0.4 saves store an objective index: the first 5 must keep their type and goal.
local v04 = { { "Deliver", 3 }, { "Deliver", 6 }, { "Backpack", 2 }, { "Golden", 1 }, { "Size", 250 } }
for i, want in v04 do
	local obj = Config.Objectives[i]
	check(`objective {i} unchanged from v0.4`, obj.Type == want[1] and obj.Goal == want[2])
end
for i, pack in Config.Backpacks do
	check(`backpack {i} level matches index`, pack.Level == i)
	if i > 1 then
		check(
			`backpack {i} carries more and costs more`,
			pack.Carry > Config.Backpacks[i - 1].Carry and pack.Price > Config.Backpacks[i - 1].Price
		)
	end
end
for i, shoes in Config.Shoes do
	check(`shoes {i} level matches index`, shoes.Level == i)
	if i > 1 then
		check(
			`shoes {i} sneakier and pricier`,
			shoes.Grace > Config.Shoes[i - 1].Grace and shoes.Price > Config.Shoes[i - 1].Price
		)
	end
end
check("shoes level 1 is free and neutral", Config.Shoes[1].Price == 0 and Config.Shoes[1].Grace == 1)
for i, plant in Config.Grove.Plants do
	check(`grove plant {i} kind is a snack`, Config.Snacks[plant.Kind] ~= nil, plant.Kind)
	check(`grove plant {i} regrows`, plant.Regrow > 0)
end
check("plot bush kind is a snack", Config.Snacks[Config.PlotBush.Kind] ~= nil)
check("plot bush fills the starting pocket", Config.PlotBush.Yield >= Config.Objectives[1].Goal)
check("plot bush yield fits the pocket", Config.PlotBush.Yield <= Config.Backpacks[1].Carry)
check("caught grace is readable (>= 0.6 s)", Config.Grove.CaughtGrace >= 0.6)
check("caught grace > two sight checks", Config.Grove.CaughtGrace > Config.Grove.SightCheck * 2)
for name, slot in Config.Sounds do
	check(`sound {name} id is empty or digits`, slot.Id == "" or string.match(slot.Id, "^%d+$") ~= nil, slot.Id)
end
for i, m in Config.Monster.Milestones do
	if i > 1 then
		check(`look milestone {i} increases`, m.Size > Config.Monster.Milestones[i - 1].Size)
	end
end

---------------------------------------------------------------------------
-- 2b. Rules
---------------------------------------------------------------------------
check("income has a floor", Rules.incomePerSecond(1) == Config.MinIncome)
check("income grows with size", Rules.incomePerSecond(1000) == 100)
check("capacity level 1", Rules.capacity(1) == 3)
check("capacity bad level falls back", Rules.capacity(99) == 3)
check("next backpack after 1", Rules.nextBackpack(1).Level == 2)
check("no backpack after last", Rules.nextBackpack(#Config.Backpacks) == nil)

check("objective 1", Rules.objective(1) == Config.Objectives[1])
local n = #Config.Objectives
check("repeat cycles 1", Rules.objective(n + 1) == Config.RepeatObjectives[1])
check("repeat cycles 2", Rules.objective(n + 2) == Config.RepeatObjectives[2])
check("repeat wraps", Rules.objective(n + 1 + #Config.RepeatObjectives) == Config.RepeatObjectives[1])
check("objective 0 is safe", Rules.objective(0) ~= nil)

check("combo 1 = x1", Rules.comboMultiplier(1) == 1)
check("combo 2 = x1.1", math.abs(Rules.comboMultiplier(2) - 1.1) < 1e-9)
check("combo capped", Rules.comboMultiplier(1000) == 1 + Config.Feed.ComboMax)
check("combo 0 safe", Rules.comboMultiplier(0) == 1)
for id, snack in Config.Snacks do
	local g1, c1 = Rules.feedReward(id, 1)
	check(`{id} base reward`, g1 == snack.Growth and c1 == snack.Growth * Config.CoinsPerGrowth)
	local prev = g1
	for k = 2, 14 do
		local g = Rules.feedReward(id, k)
		check(`{id} reward never drops (combo {k})`, g >= prev and g == math.floor(g))
		prev = g
	end
end
check("unknown snack gives nothing", select(1, Rules.feedReward("Nope", 1)) == 0)

do
	local data = { Objective = 1, ObjectiveProgress = 0, Backpack = 1, Size = 1 }
	Rules.countFed(data, "Apple", 1)
	check("deliver counts", data.ObjectiveProgress == 1)
	data.Objective = 4
	data.ObjectiveProgress = 0
	Rules.countFed(data, "Apple", 1)
	check("golden ignores apples", data.ObjectiveProgress == 0)
	Rules.countFed(data, "GoldenMelon", 1)
	check("golden counts melons", data.ObjectiveProgress == 1)
	data.Objective = 6
	data.ObjectiveProgress = 0
	Rules.countFed(data, "Apple", 3)
	Rules.countFed(data, "Apple", 2)
	check("combo keeps the best", data.ObjectiveProgress == 3)
	local p, g = Rules.objectiveStatus({ Objective = 3, ObjectiveProgress = 0, Backpack = 2, Size = 1 })
	check("backpack status done", p == 1 and g == 1)
	p, g = Rules.objectiveStatus({ Objective = 5, ObjectiveProgress = 0, Backpack = 2, Size = 999 })
	check("size status capped", p == 250 and g == 250)
end

check("grace with no shoes", Rules.caughtGrace(1) == Config.Grove.CaughtGrace)
check("grace grows with shoes", Rules.caughtGrace(4) > Rules.caughtGrace(2))
check("grace bad level falls back", Rules.caughtGrace(0) == Config.Grove.CaughtGrace)
check(
	"shoes status",
	(Rules.objectiveStatus({ Objective = 1, ObjectiveProgress = 0, Backpack = 1, Size = 1, Shoes = 1 })) == 0
)
check(
	"offline capped",
	Rules.offlineEarnings(1000, 10 ^ 9) == math.floor(100 * Config.OfflineMaxSeconds * Config.OfflineShare)
)
check("offline negative time", Rules.offlineEarnings(1000, -50) == 0)
local look, prev = Rules.nextLook(1)
check("first look", look == Config.Monster.Milestones[1] and prev == 0)
look = Rules.nextLook(10 ^ 9)
check("all looks", look == nil)

---------------------------------------------------------------------------
-- 2c. Save data: new saves and migration of v0.4 saves
---------------------------------------------------------------------------
local fresh = Data._newData()
check("new save has BestCombo", fresh.BestCombo == 0)
check("new save version 1", fresh.Version == 1)
local old = {
	Version = 1,
	Coins = 120,
	Size = 31,
	Owned = { Apple = true },
	Equipped = "Apple",
	LastSeen = 5,
	Backpack = 2,
	Objective = 4,
	ObjectiveProgress = 0,
	SnacksFed = 9,
}
local migrated = Data._migrate(old)
check(
	"v0.4 save keeps coins/size/objective",
	migrated.Coins == 120 and migrated.Size == 31 and migrated.Objective == 4 and migrated.Backpack == 2
)
check("v0.4 save gains BestCombo = 0", migrated.BestCombo == 0)
check("v0.4 save gains Shoes = 1", migrated.Shoes == 1)
local bad = Data._migrate({ Version = 1, Coins = -5, Size = "x", Backpack = 99, BestCombo = -3, Objective = 0 })
check(
	"bad values cleaned",
	bad.Coins == 0 and bad.Size == 1 and bad.Backpack == #Config.Backpacks and bad.BestCombo == 0 and bad.Objective == 1
)
check("newer save refused", not pcall(Data._migrate, { Version = 99 }))

print(`\n{passed} passed, {failed} failed ({#files} files compiled)`)
process.exit(if failed == 0 then 0 else 1)
