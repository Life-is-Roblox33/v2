---
title: Roblox Studio Collaboration
tags: [studio, roblox-studio, rojo, mcp, testing, permissions]
---

# Roblox Studio collaboration

## Architecture

```
GitHub (Life-is-Roblox33/v2) ──── shared source of truth for scripts, configs, docs, tests
   │ task branches + PRs
   ├─ username34577's PC: own clone → rojo serve → own Studio → own test place
   └─ djacheta's PC:      own clone → rojo serve → own Studio → own test place
                                                     │
Roblox Community (group) "production" experience ◄── owner publishes manually, after merge, never by an agent
```

- **Separate Studio sessions.** Each developer runs their own Studio and Rojo on their own PC. Rojo serves `localhost` only, so the two PCs never clash.
- **Rojo ports.** Default 34872. A port only needs changing when one PC serves two games at once: `setup\start-rojo.ps1 -Game vfx-lab -Port 34873` (then set the same port in Studio's Rojo plugin). Don't add `servePort` to the shared `default.project.json` files; that changes everyone's setup.
- **Independent test places.** Each developer tests in their own place: a local unpublished place, or a private test place they own. Not the production place, and not a shared Team Create place for scripted work: Rojo-managed scripts and Team Create edits fight each other.
- **Shared source.** Everything Rojo syncs (`games/<game>/src`, the test harness) comes from git. Studio-built content (maps, models) goes through the asset policy ([ASSET_POLICY](ASSET_POLICY.md)).
- **Consistent configuration.** Gameplay constants live in each game's `src/shared/Config.luau` (shared area: agree before changing). Put place and universe IDs in `games/<game>/places.json` when a game gets real places, e.g. `{"production": {"universeId": 0, "placeId": 0}, "test": {...}}`. IDs are not secrets, but publishing to them is owner-only.

## Studio MCP

Per machine, per developer (never shared): Studio → Assistant → ⋯ → Manage MCP Servers → *Enable Studio as MCP server*, then

```powershell
claude mcp add --scope user Roblox_Studio -- cmd.exe /c "%LOCALAPPDATA%\Roblox\mcp.bat"
```

`setup/onboard.ps1` checks the launcher and the registration and prints this command if it's missing. Rules that stay in force (CLAUDE.md): prefer MCP tools over screenshots and mouse automation; **never save or publish the place, and never edit Rojo-managed scripts through MCP** (edit the files; Rojo syncs them).

## Automated gameplay and replication tests

`/rbx-test <game>` runs the game's suites in the developer's own open Studio (solo and multi-client through StudioTestService), checks Rojo sync first, and saves JSON reports to `test-reports/<game>/` with a comparison. See `dev/rbxtest/README.md`.

Two developers: timestamped reports never collide. `latest-<suite>.json` can conflict when both ran the same suite; keep the newer run (compare `meta.savedAt`) or rerun the suite after merging. A PR that changes gameplay lists the suites it ran and the report paths. Offline Lune tests (`lune run games/<game>/tests/run.luau`) run in CI on every PR.

## Never (agents and scripts)

- Publish a game, overwrite a production place, or change a place's settings.
- Change Roblox account, group or experience permissions, roles or collaborators.
- Upload assets under someone else's account.

These are done by hand by a developer (either admin), never by an agent.

## Roblox Community ownership and permissions (recommendation, either admin decides)

1. Own commercial experiences in a **Roblox Community (group)**, not a personal account, so revenue, assets and permissions aren't tied to one person. The owner stays group Owner.
2. Roles: `Owner` (username34577) holds the group; both developers are equal studio admins (D-007), so both should get production edit and publish rights (Studio: Game Settings → Permissions; Creator Hub → Collaborators). This is a Roblox setting: change it by hand; the repo can't.
3. Keep one **production** place and one **staging** place per experience; publish to staging first, test there, then a developer publishes to production by hand.
4. Upload shared assets (meshes, images, audio, animations) to the **group** so both developers' places can use them and IDs stay valid if someone leaves.
5. 2-step verification on both Roblox accounts. Never share Roblox passwords or `.ROBLOSECURITY` cookies; Open Cloud API keys, if ever used, are per developer, scoped to one experience, and stored outside the repo ([SECURITY](SECURITY.md)).
