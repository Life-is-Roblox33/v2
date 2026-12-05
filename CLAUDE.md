# CLAUDE.md

Follow AGENTS.md for Roblox work in this repo.

## Studio: two developers, one repo (read first)

This repo is shared by `username34577` and `djacheta`, **equal studio administrators** (owner decision 2026-12-04, `studio/DECISIONS.md` D-007), each with their own PC, GitHub and Claude account. Neither developer, nor either Claude account, needs the other's approval for development or infrastructure changes. Hub: `studio/README.md`. Current state: `studio/PROJECT_STATE.md`.

- **START** every session with `/studio-start` (or `python dev/studio/studio.py start`): identity, local changes, fetch, state, tasks, conflicts, task branch. **END** with `/studio-end`: validate, lessons, task status, handoff, commit, push, PR.
- Tasks are GitHub Issues; the assignee + `status:*` label is the lock. Claim before working (`studio.py claim <n>`); never take a task assigned to someone else. Before changing an interface in a shared area (`studio/ownership.json`, `shared: true`), comment on the other developer's active task in that area so work doesn't collide (a heads-up, not an approval).
- Write only verified knowledge into shared memory (PROJECT_STATE, DECISIONS, SYMPTOMS, CLAUDE.md); label the rest Unverified.

## Git workflow (multi-developer; replaces the old "commit to main" rule)

- `main` is the stable integration branch. Never commit source to `main`; work on `task/<issue>-<slug>` branches (cloud sessions: their assigned `claude/*` branch) and merge through pull requests. Full rules: `studio/WORKFLOW.md`.
- `git fetch origin --prune` and `git status` before starting, switching or integrating. Never overwrite, stash, reset or clean someone else's uncommitted work.
- Keep the task branch current with `git merge origin/main`. Never force-push, never rewrite pushed history, never resolve an ambiguous conflict automatically: stop and ask.
- Commit with explicit paths and short messages saying what changed, under the developer's own git identity.
- After validation passes, commits, pushes and merging your own PR need no approval from the other developer, for any area (games, infra, CI, hooks, skills, knowledge). Opening the PR and merging it are part of `/studio-end`: merge with `gh pr merge <n> --auto --merge` once the validation in `studio/WORKFLOW.md` passes (auto-merge waits for required CI when it is configured).
- Label high-impact PRs `high-impact` (architecture, security controls, destructive, permission, paid-service or publishing changes) and attach a review packet; it is for visibility, not a gate. Paid services, Roblox production publishing and anything that deletes shared data still need a yes from the human developer running the session.
- Notes-only Obsidian Git commits may still go straight to `main` (the guard hooks in `dev/git-hooks/` allow notes paths only); see `studio/OBSIDIAN_SYNC.md`.
- Don't bypass protections (`--no-verify`, `STUDIO_GUARD=off`) without an explicit OK from the human developer running the session, and never to force-push, rewrite shared history, delete `main` or overwrite the other developer's branch.

## Automated Studio tests (rbxtest)

- Run a game's test suites in the open Studio with `/rbx-test <game folder>` (e.g. `/rbx-test vfx-lab`). It checks Rojo sync, runs each suite through StudioTestService (solo or multi-client, no clicking), and saves JSON reports to `test-reports/<game>/` with a comparison against the previous run.
- How it works, adding a project, troubleshooting: `dev/rbxtest/README.md`.
- Prefer the Studio MCP tools over screenshots and mouse automation. Never save/publish the place or edit Rojo-managed scripts through MCP.

## Quality gate and work habits

- Before any change goes to review: `python dev/studio/checks.py all` passes and `python dev/lint/lint.py` must show `new 0` (selene, luau-lsp, StyLua; setup in `dev/lint/README.md`), and major changes get a review packet: `python dev/review/make_review.py --title "..."` (skill `agent-work-review`).
- New Luau files are formatted with `stylua`. Don't reformat existing files unless the owner asks.
- End of a work session: log verified lessons with the `session-learning` skill (`learning/`) and write a handoff (`studio/handoffs/`).
- New game: style spec first (`game-style-spec`); before ads or launch: `first-60-seconds-review`.

## Character modeling (Grumpy Sardine benchmark)

- **Before creating, changing or reviewing any character model, read `studio/MODELING_GUIDELINES.md` in full and follow it.** The approved Grumpy Sardine (2026-12-04) is the permanent quality and art-style benchmark: match its craft, never copy its anatomy or proportions onto other characters; each model stays faithful to its own concept art.
- Work in stages (concept analysis, face, body, appendages, details, full review, rig prep) with djacheta's approval before each next stage. Back up every approved stage and never modify approved geometry without djacheta's permission.
- Every review round: change only what was asked, run the pipeline gate, render front, side, rear, top and 3/4 at 1600 px with the same renderer, compare against the sheet, and check the renders yourself before showing them.

## Game research (consult before major decisions)

- **Roblox Research Library** (`Roblox Research Library/00 - Master Index.md`): curated, verified GitHub repos and YouTube resources plus distilled principles (design, loops, retention, UI/UX, monetization, game feel) that point into the vault. Check it before design or build decisions and cite the sections used.

- Before a major game-development decision (a new feature or system, economy or monetization, UI redesign, onboarding or progression change), consult the references and say which ones you used: `python "research/Roblox Game Research/_tools/research_index.py" --consult "..."`, then follow the `game-research` skill. A UserPromptSubmit hook in `.claude/settings.json` adds the top matches to prompts that look like design decisions. For read-only audits or unrelated work, set `RESEARCH_HOOK=readonly` (report only) or `off` so the SessionStart hook writes nothing.
- Log each such decision as a row in `research/Roblox Game Research/Reference Log.md` (which references influenced which feature).
- New recordings and screenshots go in `research/Roblox Game Research/_inbox/`; the SessionStart hook files them and rebuilds the index. Hub: `research/Roblox Game Research/Roblox Game Research.md`.
- **Attached media are research, automatically** (owner's instruction, 2026-12-01; videos and both developers 2026-12-02). Whenever a developer attaches Roblox-related screenshots, gameplay videos or design references, with or without words, run skill `game-research` section D without being asked (the prompt hook flags attachments and pre-scans them): duplicate check first (`upload_batch.py scan`, `--consult`), study every image or video frame for what makes it work, merge only new knowledge into existing notes and `research/Visual Playbook.md` with provenance (contributor, date, class, completeness), label Observed, Inferred, Verified or Unverified, then commit, push and open or update a research PR (merging follows the normal approval rules). Competitive research is **private by default** (`scaffold` writes to studio-intel; `--public` only for a general public-safe technique, through a reviewed PR), then `upload_batch.py intel sync` (private repo `Life-is-Roblox33/studio-intel`; nothing private ever enters this repo). Reply in the 6-line format (Research processed / Game / New discoveries / Duplicates / Knowledge / Shared status) and claim only what succeeded. Skip personal images, bug reports and unrelated media. Media never enter this public repo. Guide and environment limits: `studio/MEDIA_LEARNING.md`; `/research-screenshots` runs it by hand.
- **Apply what we learned:** before a style spec, UI, item, VFX, asset or monetization pass, read `research/Visual Playbook.md` and the `--consult` hits, and say which techniques you applied. References are inspiration: take the principle, never the asset, logo, character or exact design.
