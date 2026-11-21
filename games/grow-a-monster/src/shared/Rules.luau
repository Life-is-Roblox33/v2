-- Game rules as pure functions: one copy used by the server (which decides) and the client (which
-- only displays). No services, no instances, so the unit tests in tests/ run them outside Studio.
-- Vault: "Rebirth and Prestige System End to End" (one maths module for client and server).
local Config = require(script.Parent.Config)

local Rules = {}

function Rules.incomePerSecond(size: number): number
	return math.max(Config.MinIncome, math.floor(size * Config.IncomePerSize))
end

function Rules.capacity(backpackLevel: number): number
	local pack = Config.Backpacks[backpackLevel] or Config.Backpacks[1]
	return pack.Carry
end

function Rules.nextBackpack(backpackLevel: number)
	return Config.Backpacks[backpackLevel + 1]
end

function Rules.nextShoes(level: number)
	return Config.Shoes[level + 1]
end

-- Seconds the Gardener must see you before he catches you, with these shoes.
function Rules.caughtGrace(shoesLevel: number): number
	local shoes = Config.Shoes[shoesLevel] or Config.Shoes[1]
	return Config.Grove.CaughtGrace * shoes.Grace
end

-- The objective for a saved index. Past the list, the repeat objectives cycle.
function Rules.objective(index: number)
	local list = Config.Objectives
	if index >= 1 and index <= #list then
		return list[index]
	end
	local repeats = Config.RepeatObjectives
	local k = math.max(0, index - #list - 1)
	return repeats[(k % #repeats) + 1]
end

-- Progress and goal of the current objective, as shown on the HUD.
function Rules.objectiveStatus(data): (number, number)
	local obj = Rules.objective(data.Objective)
	if obj.Type == "Backpack" then
		return if data.Backpack >= obj.Goal then 1 else 0, 1
	elseif obj.Type == "Shoes" then
		return if (data.Shoes or 1) >= obj.Goal then 1 else 0, 1
	elseif obj.Type == "Size" then
		return math.min(math.floor(data.Size), obj.Goal), obj.Goal
	end
	return math.min(data.ObjectiveProgress, obj.Goal), obj.Goal
end

-- Growth/coin multiplier for the n-th snack (1-based) of one FEED volley.
function Rules.comboMultiplier(n: number): number
	local F = Config.Feed
	return 1 + math.min(F.ComboMax, math.max(0, n - 1) * F.ComboStep)
end

-- Size and coins one snack gives as the n-th of a volley. Always whole numbers, at least the base.
function Rules.feedReward(snackId: string, n: number): (number, number)
	local snack = Config.Snacks[snackId]
	if not snack then
		return 0, 0
	end
	local growth = math.max(snack.Growth, math.floor(snack.Growth * Rules.comboMultiplier(n) + 0.5))
	return growth, growth * Config.CoinsPerGrowth
end

-- Apply one fed snack to the objective progress (data is changed in place).
function Rules.countFed(data, snackId: string, n: number)
	local obj = Rules.objective(data.Objective)
	if obj.Type == "Deliver" or (obj.Type == "Golden" and snackId == "GoldenMelon") then
		data.ObjectiveProgress += 1
	elseif obj.Type == "Combo" then
		data.ObjectiveProgress = math.max(data.ObjectiveProgress, n)
	end
end

function Rules.offlineEarnings(size: number, awaySeconds: number): number
	local away = math.clamp(awaySeconds, 0, Config.OfflineMaxSeconds)
	return math.floor(Rules.incomePerSecond(size) * away * Config.OfflineShare)
end

-- The next look milestone above this size (nil when all are unlocked) and the size of the last one.
function Rules.nextLook(size: number)
	local prev = 0
	for _, m in Config.Monster.Milestones do
		if size < m.Size then
			return m, prev
		end
		prev = m.Size
	end
	return nil, prev
end

return Rules
