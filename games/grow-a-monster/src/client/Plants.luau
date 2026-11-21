-- Snack plants as THIS player sees them (v0.5). Cooldowns are per player on the server, so each
-- client hides the fruit it has picked until the server's "ripe again" time, and only shows the
-- prompt on its own plot bush. Also the shake feedback: a wiggle and a burst of leaves.
-- Visual only: the server re-checks every shake.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)

local P = Config.Palette
local player = Players.LocalPlayer

local Plants = {}

local ripeAt = {} -- [plantId] = server time when ripe again
local models = {} -- [plantId] = Model
local baseT = {} -- [BasePart] = original transparency

local function setFruitVisible(model: Model, visible: boolean)
	for _, fruit in model:GetChildren() do
		if fruit.Name == "Fruit" then
			for _, d in fruit:GetDescendants() do
				if d:IsA("BasePart") then
					if baseT[d] == nil then
						baseT[d] = d.Transparency
					end
					d.Transparency = if visible then baseT[d] else 1
				elseif d:IsA("ParticleEmitter") or d:IsA("PointLight") then
					d.Enabled = visible
				end
			end
		end
	end
end

local function promptOf(model: Model): ProximityPrompt?
	local anchor = model:FindFirstChild("PromptAnchor")
	return anchor and anchor:FindFirstChildOfClass("ProximityPrompt")
end

local function refresh(id: string)
	local model = models[id]
	if not model or not model.Parent then
		return
	end
	local ripe = workspace:GetServerTimeNow() >= (ripeAt[id] or 0)
	local plot = model:GetAttribute("PlotIndex")
	local mine = plot == nil or plot == player:GetAttribute("Plot")
	setFruitVisible(model, ripe)
	local prompt = promptOf(model)
	if prompt then
		prompt.Enabled = ripe and mine
	end
end

local function track(model: Instance)
	local id = model:IsA("Model") and model:GetAttribute("PlantId")
	if type(id) ~= "string" then
		return
	end
	models[id] = model
	refresh(id)
	-- A model's children (prompt, fruit) can replicate or stream in AFTER the model itself, so re-apply
	-- the state when they arrive (found by the 2-player rbxtest: other players' bush prompts stayed on).
	local queued = false
	model.DescendantAdded:Connect(function()
		if not queued then
			queued = true
			task.defer(function()
				queued = false
				refresh(id)
			end)
		end
	end)
end

-- The leaf burst: one emitter, moved to the plant that was shaken.
local leafAnchor = Instance.new("Part")
leafAnchor.Name = "LeafBurst"
leafAnchor.Anchored = true
leafAnchor.CanCollide = false
leafAnchor.CanQuery = false
leafAnchor.CanTouch = false
leafAnchor.Transparency = 1
leafAnchor.Size = Vector3.one * 0.2
local leaves = Instance.new("ParticleEmitter")
leaves.Rate = 0
leaves.Color = ColorSequence.new(P.Grass, P.GrassShade)
leaves.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 0.2) })
leaves.Lifetime = NumberRange.new(0.6, 1)
leaves.Speed = NumberRange.new(8, 14)
leaves.SpreadAngle = Vector2.new(70, 70)
leaves.EmissionDirection = Enum.NormalId.Top
leaves.Acceleration = Vector3.new(0, -22, 0)
leaves.Drag = 2
leaves.Rotation = NumberRange.new(0, 360)
leaves.RotSpeed = NumberRange.new(-180, 180)
leaves.Parent = leafAnchor

-- A quick side-to-side wiggle of the plant (client-only; the server's copy never moves).
local wiggling = {}
local function wiggle(model: Model)
	if wiggling[model] then
		return
	end
	wiggling[model] = true
	local base = model:GetPivot()
	local value = Instance.new("NumberValue")
	value.Changed:Connect(function(t)
		model:PivotTo(base * CFrame.Angles(0, 0, math.sin(t * math.pi * 6) * 0.09 * (1 - t)))
	end)
	local tween = TweenService:Create(value, TweenInfo.new(0.45, Enum.EasingStyle.Linear), { Value = 1 })
	tween.Completed:Once(function()
		model:PivotTo(base)
		value:Destroy()
		wiggling[model] = nil
	end)
	tween:Play()
end

-- Server cue "Plant": this plant is picked (for me) until serverTime.
function Plants.picked(id: string, serverTime: number)
	ripeAt[id] = serverTime
	refresh(id)
	task.delay(math.max(0, serverTime - workspace:GetServerTimeNow()) + 0.05, refresh, id)
end

-- Server cue "Picked": feedback at the plant.
function Plants.shaken(id: string?, position: Vector3?)
	local model = id and models[id]
	if model then
		wiggle(model)
	end
	if typeof(position) == "Vector3" then
		leafAnchor.CFrame = CFrame.new(position)
		leaves:Emit(14)
	end
end

-- Where my own plot bush is (for the guide line), or nil.
function Plants.myBushPosition(): Vector3?
	local plot = player:GetAttribute("Plot")
	for _, model in models do
		if model.Parent and plot ~= nil and model:GetAttribute("PlotIndex") == plot then
			local anchor = model:FindFirstChild("PromptAnchor")
			return anchor and anchor.Position
		end
	end
	return nil
end

function Plants.isMyBushRipe(): boolean
	local plot = player:GetAttribute("Plot")
	for id, model in models do
		if model:GetAttribute("PlotIndex") == plot then
			return workspace:GetServerTimeNow() >= (ripeAt[id] or 0)
		end
	end
	return false
end

function Plants.start()
	leafAnchor.Parent = workspace
	for _, folderName in { "SnackGrove", "PlotBushes" } do
		task.spawn(function()
			local folder = workspace:WaitForChild(folderName, 30)
			if not folder then
				return
			end
			folder.ChildAdded:Connect(track)
			for _, child in folder:GetChildren() do
				track(child)
			end
		end)
	end
	-- My plot number arrives after the plants: re-check which bush prompt is mine.
	player:GetAttributeChangedSignal("Plot"):Connect(function()
		for id in models do
			refresh(id)
		end
	end)
end

return Plants
