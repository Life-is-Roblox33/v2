# LifeisRoblox (starter)

djacheta's starter game, copied from `djacheta/LifeisRoblox`. Small on purpose: a starting point, not a finished game.

## What it does
- Every player gets a **Coins** stat on the leaderboard.
- Everyone in the server earns coins on a timer (numbers in `src/shared/Config.luau`).
- Each player's client prints a welcome message.

## Layout
| Folder | In Roblox | Runs on |
|---|---|---|
| `src/server` | `ServerScriptService.Server` | Server |
| `src/client` | `StarterPlayer.StarterPlayerScripts.Client` | Each player |
| `src/shared` | `ReplicatedStorage.Shared` | Both |

## Run it
From this folder: `rojo serve`, then connect with the Rojo plugin in Studio and press Play.
