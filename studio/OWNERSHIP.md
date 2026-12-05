---
title: Ownership
tags: [studio, ownership]
---

# Ownership boundaries

Machine-readable map: `studio/ownership.json` (first matching area wins). Check a file: `python dev/studio/checks.py area <path>`.

"Lead" is who knows the area best, not a gatekeeper: `username34577` and `djacheta` are equal admins (DECISIONS D-007) and either may change any area. "Agree first" in this table means tell the other developer on their active task before changing a shared interface, so work doesn't collide; it is not an approval.

| Area | Paths (summary) | Lead | Shared | Rule |
|---|---|---|---|---|
| `game-grow-a-monster-shared` | `games/grow-a-monster/src/shared/` | username34577 | yes | Config/Rules used by server and client: agree first |
| `game-grow-a-monster` | rest of `games/grow-a-monster/`, its test reports | username34577 | no | Claim a task |
| `game-vfx-lab-shared` | `games/vfx-lab/src/shared/`, `library/` | username34577 | yes | Agree first |
| `game-vfx-lab` | rest of `games/vfx-lab/` | username34577 | no | Claim a task |
| `game-snatch-the-sun` | `games/snatch-the-sun/` | username34577 | no | Design only for now |
| `game-templates` | `games/_templates/` | username34577 | yes | |
| `test-harness` | `dev/rbxtest/`, `/rbx-test` command | username34577 | yes | Every game's Studio tests depend on it |
| `infra` | `.github/`, `dev/`, `setup/`, `.claude/`, `hooks/`, `CLAUDE.md`, `AGENTS.md`, toolchain configs, `ownership.json` | username34577 | yes | Either admin; CODEOWNERS requests the other for visibility |
| `studio-knowledge` | `studio/`, `learning/`, `reviews/` | - | yes | Append-only logs; own handoff files |
| `research` | `research/` | - | yes | Existing research rules |
| `vault` | `LihFolk Vault V2/` | username34577 | yes | Upstream content: small, labelled edits |
| `skills` | `skills/`, `agents/`, `commands/`, plugin manifest, `benchmark/`, `docs/`, `assets/` | username34577 | yes | Regenerate SKILLS.md |
| `repo-docs` | `README.md`, `CHANGELOG.md`, `LICENSE.md`, `REVIEWERS.md` | username34577 | yes | Either admin |

"Lead" decides when two changes in an area disagree; anyone can work in any area through a claimed task. When a game grows, split its area further (for example `game-x-server`, `game-x-client`, `game-x-ui`, `game-x-data`) so two developers can work in one game without colliding. Add the new `area:*` label to `.github/labels.json` (CI checks they match) and run `python dev/studio/studio.py labels`.

Cross-area changes: one task per area, linked as dependencies, or one task with every area labelled and a note on how the change is sequenced.
