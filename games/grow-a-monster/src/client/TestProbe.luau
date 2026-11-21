-- Studio-only test probe: answers the server's multiplayer suite with what THIS client sees
-- (is a plant's fruit visible, is its prompt enabled). The channel exists only in rbxtest
-- sessions, so in normal play this waits 20 s, finds nothing and stops.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local TestProbe = {}

local function plantModel(id: string): Model?
	for _, folderName in { "SnackGrove", "PlotBushes" } do
		local folder = workspace:FindFirstChild(folderName)
		for _, m in (folder and folder:GetChildren() or {}) do
			if m:IsA("Model") and m:GetAttribute("PlantId") == id then
				return m
			end
		end
	end
	return nil
end

local function look(id: string)
	local m = plantModel(id)
	if not m then
		return { found = false }
	end
	local visible = false
	for _, fruit in m:GetChildren() do
		if fruit.Name == "Fruit" then
			for _, d in fruit:GetDescendants() do
				if d:IsA("BasePart") and d.Transparency < 1 then
					visible = true
				end
			end
		end
	end
	local anchor = m:FindFirstChild("PromptAnchor")
	local prompt = anchor and anchor:FindFirstChildOfClass("ProximityPrompt")
	return { found = true, fruitVisible = visible, promptEnabled = prompt ~= nil and prompt.Enabled }
end

function TestProbe.start()
	if not RunService:IsStudio() then
		return
	end
	task.spawn(function()
		local channel = ReplicatedStorage:WaitForChild("_GamTestProbe", 20)
		if not channel or not channel:IsA("RemoteEvent") then
			return
		end
		channel.OnClientEvent:Connect(function(token, plantIds)
			if type(plantIds) ~= "table" then
				return
			end
			local answer = {}
			for _, id in plantIds do
				if type(id) == "string" then
					answer[id] = look(id)
				end
			end
			channel:FireServer(token, answer)
		end)
	end)
end

return TestProbe
