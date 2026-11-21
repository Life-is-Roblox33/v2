-- Stealth feedback (v0.5). Before, the only warning was being caught. Now, from the server's
-- attributes on the local player:
--   Suspicion 0..1  the Gardener is looking at you while you carry snacks (1 = caught)
--   Hidden          you're in tall grass (he can't see you)
--   InGrove         you're inside the Snack Grove
-- shows a filling "!" meter under the objective, a coral glow on the screen edges and a HIDDEN chip.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local UI = require(script.Parent.UI)
local Sound = require(script.Parent.Sound)

local P = UI.P
local player = Players.LocalPlayer

local Stealth = {}

function Stealth.start()
	local gui = UI.screen("Stealth", 4)
	-- The edge glow gets its own gui with no insets, so it starts at the real screen edge (inside the
	-- safe area it began below the top bar with a hard line; seen in Studio 2026-11-21).
	local edgeGui = UI.screen("StealthEdges", 3, Enum.ScreenInsets.None)

	-- Edge glow: four gradient strips, invisible until he starts to see you.
	local edges = {}
	local function edge(anchor: Vector2, size: UDim2, rotation: number)
		local f = UI.new("Frame", {
			AnchorPoint = anchor,
			Position = UDim2.fromScale(anchor.X, anchor.Y),
			Size = size,
			BackgroundColor3 = P.Coral,
			BackgroundTransparency = 1,
			BorderSizePixel = 0,
			Active = false,
		}, edgeGui)
		UI.new("UIGradient", {
			Rotation = rotation,
			Transparency = NumberSequence.new(0, 1),
		}, f)
		table.insert(edges, f)
	end
	edge(Vector2.new(0, 0), UDim2.fromScale(1, 0.16), 90)
	edge(Vector2.new(0, 1), UDim2.fromScale(1, 0.16), -90)
	edge(Vector2.new(0, 0), UDim2.fromScale(0.1, 1), 0)
	edge(Vector2.new(1, 0), UDim2.fromScale(0.1, 1), 180)

	-- The "!" meter, under the objective card.
	local holder = UI.new("Frame", {
		Name = "SeenMeter",
		BackgroundTransparency = 1,
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 160),
		Size = UDim2.fromOffset(220, 44),
		Visible = false,
	}, gui)
	UI.responsive(holder)
	local card = UI.card({ Size = UDim2.fromScale(1, 1), Radius = UDim.new(0.5, 0) }, holder)
	local mark = UI.text({
		Position = UDim2.fromOffset(8, 4),
		Size = UDim2.fromOffset(36, 36),
		Text = "!",
		TextColor3 = P.Coral,
		StrokeThickness = 3,
	}, card)
	local track = UI.new("Frame", {
		Position = UDim2.fromOffset(48, 13),
		Size = UDim2.new(1, -62, 0, 18),
		BackgroundColor3 = P.UINavyLight,
	}, card)
	UI.corner(track, UDim.new(0.5, 0))
	local fill = UI.new("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = P.Coral }, track)
	UI.corner(fill, UDim.new(0.5, 0))
	UI.text({ Size = UDim2.fromScale(1, 1), Text = "HE SEES YOU!", ZIndex = 2 }, track)

	-- HIDDEN chip in the same spot (they never show together: hidden means he can't see you).
	local hiddenChip = UI.card({
		Name = "Hidden",
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 160),
		Size = UDim2.fromOffset(160, 40),
		BackgroundColor3 = P.GrassShade,
		Radius = UDim.new(0.5, 0),
		Visible = false,
	}, gui)
	UI.responsive(hiddenChip)
	UI.text(
		{ Position = UDim2.fromOffset(10, 5), Size = UDim2.new(1, -20, 1, -10), Text = "HIDDEN in the grass" },
		hiddenChip
	)

	local wasSeen = false
	local function update()
		local suspicion = tonumber(player:GetAttribute("Suspicion")) or 0
		local carrying = (player:GetAttribute("Carrying") or 0) > 0
		local inGrove = player:GetAttribute("InGrove") == true
		local hidden = player:GetAttribute("Hidden") == true and inGrove and carrying
		local seen = suspicion > 0
		holder.Visible = seen
		hiddenChip.Visible = hidden and not seen
		TweenService:Create(fill, TweenInfo.new(0.15), { Size = UDim2.fromScale(math.max(suspicion, 0.08), 1) }):Play()
		for _, f in edges do
			TweenService:Create(f, TweenInfo.new(0.15), { BackgroundTransparency = 1 - 0.55 * suspicion }):Play()
		end
		if seen and not wasSeen then
			Sound.play("Spotted")
			UI.pop(holder, 1.15)
		end
		if seen then
			UI.pop(mark, 1 + suspicion * 0.3)
		end
		wasSeen = seen
	end
	for _, name in { "Suspicion", "Hidden", "InGrove", "Carrying" } do
		player:GetAttributeChangedSignal(name):Connect(update)
	end
	update()
end

-- Config is required so a missing Sounds.Spotted slot is a clear error in Studio, not a silent nil.
assert(Config.Sounds.Spotted, "Config.Sounds.Spotted is missing")

return Stealth
