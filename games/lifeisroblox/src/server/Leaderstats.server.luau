--!strict
-- Gives every player a "Coins" stat on the leaderboard
-- and rewards them with coins while they stay in the game.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local function onPlayerAdded(player: Player)
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"
	leaderstats.Parent = player

	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Value = Config.StartingCoins
	coins.Parent = leaderstats
end

Players.PlayerAdded:Connect(onPlayerAdded)
-- Catch players who joined before this script started (common in Studio playtests).
for _, player in Players:GetPlayers() do
	onPlayerAdded(player)
end

-- Reward loop: everyone in the game gets coins every interval.
while true do
	task.wait(Config.RewardIntervalSeconds)
	for _, player in Players:GetPlayers() do
		local leaderstats = player:FindFirstChild("leaderstats")
		local coins = leaderstats and leaderstats:FindFirstChild("Coins")
		if coins and coins:IsA("IntValue") then
			coins.Value += Config.CoinsPerReward
		end
	end
end
