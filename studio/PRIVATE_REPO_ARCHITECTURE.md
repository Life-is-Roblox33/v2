---
title: Private Repository Architecture (proposal)
tags: [studio, architecture, security, licensing, proposal]
---

# Private repository architecture for the commercial game (Proposed, owner decision D-005)

**Status: recommendation only. Nothing here has been created or changed.** Creating repositories, changing plans or visibility, and moving code all need the owner's approval.

## Why

`Life-is-Roblox33/v2` is **public** and a **fork** of `lihfolk-cy/v2-vault`. GitHub won't make a fork of a public repo private. Anything committed there is published: game code, designs, research on competitors, issues, handoffs and test reports. A commercial game needs its source, design and live-ops data private before real work starts.

## Recommended layout

| Repository | Visibility | Contents | Who |
|---|---|---|---|
| `Life-is-Roblox33/<game>` (new, **not** a fork) | **Private** | Rojo project and `src/`, Lune and rbxtest suites, test reports, `studio/` (state, decisions, handoffs, ownership for this game), game design docs, research notes about competitors, asset **manifests** (IDs, licences), CI | Both developers (Write); owner (Admin) |
| `Life-is-Roblox33/v2` (existing) | Public, or a private non-fork copy if the owner prefers | LihFolk vault, skills, agents, generic tooling (`dev/studio`, `dev/rbxtest`, `dev/lint`, `setup/`), generic learning | Both |
| Cloud storage folder per game (OneDrive/Google Drive, shared with both) | Private | Blender scenes, layered textures, raw audio, long reference videos | Both |
| Roblox Community (group) | - | Experiences (staging + production places), uploaded assets, group roles | Owner: Owner role; djacheta: Developer role (staging only) |

How the game repo gets the tooling: start it from this repo's tooling with `git subtree split` / a copy of `dev/`, `setup/`, `.claude/commands/`, `.github/`, `studio/` templates; keep shared tooling updates flowing by PR (copy a tagged version of `dev/studio` etc.). Skills keep loading from the LihFolk plugin installed from the v2 clone (`claude plugin marketplace add <v2 clone>`), so the game repo doesn't duplicate 80+ skills. When the game repo should carry tooling automatically, use a **git submodule pinned to a v2 tag** at `tools/v2` (read-only use; changes go to v2 by PR).

Moving the current games (`games/grow-a-monster`, `games/vfx-lab`) keeps their history: `git subtree split --prefix games/<game> -b export-<game>`, then push that branch into the new private repo. Removing them from the public repo afterwards doesn't unpublish history (it's already public); treat what's already pushed as public.

## GitHub plan and enforcement on private repos

| Need | GitHub Free (organization) | GitHub Team (paid per user) |
|---|---|---|
| Private repos, Issues, Actions (2,000 min/month on private) | Yes | Yes (3,000 min) |
| Branch protection / rulesets, required reviews, CODEOWNERS enforcement on **private** repos | **No** | Yes |
| Secret scanning push protection on private repos | Paid add-on | Paid add-on |

With Free, the private game repo keeps the local guard hooks (`dev/git-hooks`), CI checks and this workflow, but GitHub won't *enforce* reviews or block force pushes server-side (the "KNOWN GAP" in `dev/studio/test_collab.py`). Recommendation: **GitHub Team for the organization once the game is commercial** (two seats), then run `setup/github-protect-main.ps1 -Apply -TaskBranches` against the game repo. That's a paid service: owner decision.

## Secrets in the private repo

- Roblox Open Cloud API key (only if CI publishes to **staging**): GitHub Actions secret in the game repo, scoped to the staging experience, created by the owner. Production publishing stays manual, by the owner.
- Never in the repo, issues or handoffs: Roblox passwords/cookies, personal tokens. The secret scan runs in pre-commit, pre-push and CI.

## Licensing compliance checklist for the commercial game

| Source | Rule | What to do |
|---|---|---|
| LihFolk vault notes, plugin code, rig files | CC BY 4.0 | Credit "LihFolk Vault V2" with a licence link in the game repo's `THIRD_PARTY.md` (and an in-game credits line if you ship derived code or rigs). Code snippets inside notes need no credit |
| LihFolk Asset Pack | Use in games OK; no redistribution of the assets | Upload to Roblox as **private** assets; never commit the pack files to a repo that is or may become public |
| rxz `roblox-vfx` skill | Free for own projects incl. commercial; not for sale; keep licence with copies | Outputs (generated effects) are yours; keep `LICENSE-roblox-vfx.txt` next to any copied skill files |
| Roblox Creator Store assets, audio | Per-asset terms; audio has its own licensing | Record ID, creator, licence in the asset manifest before use |
| Tools (Rojo, Rokit, Lune: MPL-2.0; Luau: MIT; selene, StyLua, luau-lsp) | Used, not redistributed | No action unless their code is copied into the game |
| Your own game code | No licence = all rights reserved | Keep private; add a proprietary notice; no open-source licence unless the owner decides |

## Scaffold (ready, tested)

`python dev/studio/new_game_repo.py --game <game>` prints the plan; `--build --out <folder outside OneDrive>` makes the local private-repo scaffold (game history kept at the same paths, tooling, fresh state, ownership, labels, CODEOWNERS, `THIRD_PARTY.md`, CI) and runs its checks; `--publish` (owner, after approval) creates the **private, non-fork** repo and pushes. Tested by `dev/studio/test_new_game_repo.py` in CI. It reads this repo only.

## Migration steps (when approved)

1. Owner: create the private repo `Life-is-Roblox33/<game>` (not a fork); add djacheta with Write.
2. Export the game's history (`git subtree split`) and push it; copy the tooling and `studio/` templates; set up CI from `.github/workflows/`.
3. Enable Issues, create labels (`python dev/studio/studio.py labels` with `STUDIO_REPO=Life-is-Roblox33/<game>`), set `"repo"` in the game's `studio/ownership.json`.
4. Decide GitHub Team; if yes, apply branch protection + task-branch ruleset.
5. Both developers clone it, run `setup/onboard.ps1` there, post reports.
6. In the public repo, replace the game folder with a short pointer note (history stays public).
