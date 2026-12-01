---
title: Security and Permissions
tags: [studio, security]
---

# Security, accounts and licences

## Accounts stay separate

- Each developer uses **their own** GitHub account (`gh auth login` on their PC), **their own** Claude account, and **their own** Roblox account. Never share passwords, tokens, API keys, cookies or recovery codes, not even temporarily, not in chat, issues, handoffs or commits.
- Access is granted by the owner through GitHub (organization/repo roles) and Roblox (group roles), never by sharing a login.
- Claude sessions act with the signed-in developer's own credentials. A session never asks for, prints or stores another person's credentials.

## Secrets never enter git or shared memory

| Secret | Where it lives |
|---|---|
| GitHub auth | `gh` (Windows Credential Manager) per developer |
| Claude auth | Claude Code's own login per developer |
| Roblox Open Cloud keys (if ever used) | Developer's environment variables / password manager; scoped to one experience |
| `.ROBLOSECURITY` cookie | Nowhere. Never copied, never used by scripts |
| Machine-specific settings | `.claude/settings.local.json`, `.studio-local/` (both git-ignored) |

Checks: `pre-commit` and `pre-push` scan for tokens, keys, private keys, Roblox cookies, credential files; CI scans every push and PR (`python dev/studio/checks.py secrets`). If a real secret was pushed: revoke/rotate it first (it is public the moment it's pushed), then remove it; rewriting history needs the owner's approval.

## Public repository implications (owner decision, DECISIONS D-005)

The repo is **public** and a **fork** of `lihfolk-cy/v2-vault`:
- Anyone can read and copy the game source, designs, research notes, issues, handoffs and test reports. Unreleased game ideas are visible to competitors.
- GitHub won't make a fork of a public repo private. Options: a new private repo for commercial game code (recommended), or a private non-fork copy of the whole repo.
- Free private repos keep Issues, branch protection on private repos needs a paid plan (GitHub Team) for organizations. Public repos get branch protection and secret scanning for free.
- Old commits keep two personal Windows paths (`reviews/2026-11-21-...studio-verified.md`) and author emails; they're already public.

## Licences and attribution

- LihFolk vault notes, plugin code and rig files: CC BY 4.0, credit "LihFolk Vault V2" (`LICENSE.md`). Keep `LICENSE.md` and the credit when copying or splitting repos.
- LihFolk Asset Pack: use in games is fine; no redistribution of the assets themselves.
- External skill `roblox-vfx` (rxz): not for sale; keep its licence file with copies (`studio/external-skills.json`).
- Game code written here: no licence file yet. Public but **not** open source: all rights reserved by default. Add a licence only by owner decision.
- Third-party assets, sounds, fonts: record source and licence in the game's asset manifest before use.

## Changes that always need the owner's explicit approval

Destructive operations (deleting branches/files others use, history rewrites), permission and role changes (GitHub, Roblox), paid services (LFS, Actions minutes beyond free, plans), production publishing, repository visibility, and changes to security controls (hooks, CI security checks, branch protection, CODEOWNERS).

## Recommended (owner approval)

- Enable GitHub **secret scanning and push protection** (free on public repos): Settings → Code security.
- Enable **Dependabot alerts** for the Actions workflows.
- Both developers: 2FA on GitHub and Roblox.
