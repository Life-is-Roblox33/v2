---
title: Asset and Repository Policy
tags: [studio, assets, git, lfs]
---

# Assets, binaries and repository size

## Audit (2026-12-01)

- Working tree 65 MB (vault 54 MB, benchmark 5.3 MB, skills 3.4 MB, games 1.3 MB); GitHub reports ~44 MB packed.
- 2,184 tracked files, 1,573 markdown. Binaries: 33 PNG (largest 2.4 MB, vault section 45 renders), 9 `.blend`, 9 `.fbx`, 9 `.glb` (vault rigs, ≤1 MB), 1 `.wav`. No place files, no videos, no duplicates worth acting on.
- History: 61 commits, largest blob 2.4 MB, ~103 MB of blobs in all versions. **No LFS needed and no history rewrite needed.**

## Policy by file type

| Type | In git? | Where else | Notes |
|---|---|---|---|
| Luau source (`.luau`) | Yes | - | Rojo-managed; new files formatted with StyLua; lint gate |
| Rojo/project config, test configs (`.json`, `.toml`) | Yes | - | |
| Place files (`.rbxl`, `.rbxlx`) | **No** (git-ignored, pre-commit refuses) | Roblox (version history), each developer's own test place | A place is a snapshot of everything; it can't be merged |
| Roblox models (`.rbxm`, `.rbxmx`) | Only small (<1 MB), Rojo-mapped pieces Studio can't build from code | Group-owned packages / Creator Store assets, referenced by ID in a manifest | Prefer `.rbxmx` (text, diffable) when it must be in git |
| Blender (`.blend`) | Only small reference rigs (as in vault section 18/45); never `.blend1` backups | Source scenes in shared cloud storage (OneDrive/Google Drive folder per game) | Export what the game uses to `.fbx`/`.glb` and upload to Roblox |
| Textures | Previews and UI sources under 2 MB | Final textures uploaded to Roblox (group); layered sources (PSD/Krita) in cloud storage | |
| Audio | **No** | Uploaded to Roblox; licence and source per sound in a manifest | Licences: see the `lihfolk-sfx` skill |
| Animations | Small `.rbxm` KeyframeSequences only if code needs them | Roblox animation assets (group); Blender sources in cloud storage | |
| VFX | Recipes, kits, manifests (text) | Generated textures regenerate locally (`games/vfx-lab/.gitignore` already excludes `library/derived/`, `upload/`) | |
| Reference videos and screenshots | Through `research/.../_inbox/` only | Files over 95 MB go to git-ignored `Media/_large/` automatically | Prefer under 20 MB; trim clips |
| Generated files and build artifacts | No | Rebuilt by tools (`sourcemap.json`, lint caches, rbxtest temp, `.lihfolk/`) | Already git-ignored |
| Test reports (`test-reports/`) | Yes (small JSON) | - | Run history; keep |
| Secrets, cookies, keys | **Never** | Windows Credential Manager (`gh`), environment variables, Roblox Creator Hub | Secret scan in pre-commit, pre-push and CI |

Hard limits enforced by `python dev/studio/checks.py large` (pre-commit and CI): no place files, `.blend1`, executables; no file over 20 MB (research media 95 MB).

## Git LFS

Not now. LFS would add bandwidth/storage quotas (paid beyond the free tier), Obsidian mobile Git can't fetch LFS files (phone access would break), and nothing in the repo needs it. Revisit (either admin; may cost money, so the human developer confirms) when the game needs **versioned** binaries in git that are individually over ~20 MB or together over ~300 MB.

## When to split repositories

| Trigger | Split |
|---|---|
| A game becomes commercial while this repo is public (see DECISIONS D-005) | Game source → new **private** repo `Life-is-Roblox33/<game>`; this repo keeps knowledge, skills, tooling |
| Vault/research makes clones or phone sync slow (over ~500 MB) | Knowledge → its own repo (or keep it and move games out) |
| Art sources need versioning (over ~1 GB) | Asset repo with LFS, or a shared drive with a manifest in the game repo |
| Several games with different collaborators | One repo per game; shared tooling as a template or submodule |

Splitting keeps history (`git subtree split`) and is decided by either admin. It isn't needed yet.
