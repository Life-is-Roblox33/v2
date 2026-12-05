---
title: Studio Hub
tags: [studio, index, workflow]
---

# Studio hub (start here)

Two developers (`username34577` and `djacheta`, equal admins: DECISIONS D-007), each with their own Windows PC, GitHub account and Claude account, work on one repo: `Life-is-Roblox33/v2`. This folder is the shared, versioned memory both Claude sessions read at the start and update at the end. It links to the existing systems instead of copying them.

## Where shared knowledge lives

| Need | File | Rule |
|---|---|---|
| Current state of the studio and games | [PROJECT_STATE](PROJECT_STATE.md) | Short (max 150 lines). Update when a task changes what is true |
| Architecture and game design decisions | [DECISIONS](DECISIONS.md) | Append-only, one numbered entry per decision |
| Which references shaped which feature | `research/Roblox Game Research/Reference Log.md` | Existing rule (CLAUDE.md, game research) |
| Lessons, recurring mistakes | `learning/Lessons Log.md`, `learning/Recurring Mistakes.md` | Existing `session-learning` skill; Verified only gets promoted |
| Roblox symptom → cause → fix | `LihFolk Vault V2/SYMPTOMS.md` | Promoted verified lessons |
| Known bugs | GitHub Issues labelled `type:bug` | Not a file: issues are the live list |
| Tasks, who is doing what | GitHub Issues (`status:*`, `area:*`, assignee) | `python dev/studio/studio.py tasks` |
| Who owns which subsystem | [OWNERSHIP](OWNERSHIP.md), `studio/ownership.json` | Shared areas: tell the other developer first (heads-up, not approval) |
| Skills, commands, agents | [SKILLS](SKILLS.md) | Generated; CI checks it |
| Session handoffs | [handoffs/](handoffs/README.md) | One file per session, never edit someone else's |
| Review packets for major changes | `reviews/` | Existing `agent-work-review` skill |
| Game docs (design, testing, changelog) | `games/<game>/` | Per game |
| Character modeling standard (art direction, stages, approvals, QC; Grumpy Sardine benchmark) | [MODELING_GUIDELINES](MODELING_GUIDELINES.md) | Read before any character model (`CLAUDE.md`) |
| Roblox engineering knowledge | `LihFolk Vault V2/` via `AGENTS.md` search | Existing |
| Git and task workflow | [WORKFLOW](WORKFLOW.md) | |
| New developer setup | [ONBOARDING](ONBOARDING.md) | `setup/onboard.ps1` |
| Studio, Rojo, test places, Roblox permissions | [STUDIO_COLLAB](STUDIO_COLLAB.md) | |
| Files, assets, LFS, repo size | [ASSET_POLICY](ASSET_POLICY.md) | |
| Obsidian Git sync | [OBSIDIAN_SYNC](OBSIDIAN_SYNC.md) | |
| Accounts, secrets, licences | [SECURITY](SECURITY.md) | |
| Two-developer integration drill (milestone) | [INTEGRATION_TEST](INTEGRATION_TEST.md) | Run once both PCs are onboarded |
| Private repo for the commercial game (proposal) | [PRIVATE_REPO_ARCHITECTURE](PRIVATE_REPO_ARCHITECTURE.md) | Either admin decides |
| Screenshots, recordings, phone media (private intake outside git) | `research/Roblox Game Research/Roblox Game Research.md` → *Local media intake* | Everything starts private; only `promote` publishes one public-safe image |
| Attached screenshots and videos become shared research (environments, limits, setup) | [MEDIA_LEARNING](MEDIA_LEARNING.md) | Automatic; nothing private enters this repo |
| Ordinary claude.ai chats (no repo access): research card instructions | [claude-ai-project-instructions](claude-ai-project-instructions.md) | Nothing is saved from those chats |
| Knowledge layers and promotion (public → studio → game) | [PRIVATE_REPO_ARCHITECTURE](PRIVATE_REPO_ARCHITECTURE.md) → *Studio intelligence layers* | Reusable, validated, classified before it moves |

## Session lifecycle (every Claude session, both developers)

**START** (`/studio-start`, or `python dev/studio/studio.py start`)
1. Verify developer identity (`gh` login, git author) and that `origin` is `Life-is-Roblox33/v2`.
2. Check local changes (`git status`). Never discard or carry someone's uncommitted work.
3. Fetch remote updates (`git fetch origin --prune`).
4. Read `studio/PROJECT_STATE.md`, the newest handoffs, and the docs for the area you will touch.
5. Review task ownership (issues: assignees, `status:*`, `area:*`).
6. Identify conflicts and dependencies (`studio.py conflicts`, issue dependencies).
7. Claim or create a task and switch to its branch (`studio.py claim <n>` / `studio.py new ...`).

**DURING**
1. Follow the vault and research rules in `CLAUDE.md` and `AGENTS.md` (vault search first; `--consult` before design decisions).
2. Use the relevant skills ([SKILLS](SKILLS.md)).
3. Before changing a shared area (`shared: true` in `ownership.json`), comment on the task and on the other developer's active task (heads-up; no approval needed).
4. Test as you go (Lune offline tests, lint, `/rbx-test`).
5. Record decisions in [DECISIONS](DECISIONS.md) (and the research Reference Log for design choices).

**END** (`/studio-end`, or `python dev/studio/studio.py end`)
1. Run the validation that applies (studio checks, lint gate, Lune, Studio suites). Report only checks that actually ran.
2. Record verified lessons (`session-learning` skill).
3. Update the task status (`studio.py status <n> review|blocked|...`).
4. Write a short handoff (`studio.py handoff`).
5. Commit the validated changes on the task branch (`git add <paths>`; never `git add -A` blindly).
6. Push the task branch (routine; no approval needed once checks pass).
7. Open or update the pull request; label `high-impact` when the change is major. Merge it yourself once validation passes (`gh pr merge <n> --auto --merge`).

## Trust labels

Knowledge here follows the learning labels: **Verified** (command, test report, commit or official doc linked), **Partially Verified**, **Unverified**. Unverified AI output is never written as fact into PROJECT_STATE, DECISIONS, SYMPTOMS or CLAUDE.md.
