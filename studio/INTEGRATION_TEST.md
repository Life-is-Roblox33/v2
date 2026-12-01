---
title: Two-Developer Integration Test
tags: [studio, testing, onboarding]
---

# Two-developer integration test (the milestone drill)

Proves that two Claude accounts on two Windows PCs work as one studio, using **harmless files only** (`studio/drill/`, removed at the end). No game code. About 45 minutes with both developers online.

**Before:** PR 3 merged, Issues enabled, djacheta has Write access and has posted a clean onboarding report. Both clones on `main`, up to date (`git pull`). Both Claude Code sessions opened in the repo folder.

| Step | Who | Do | Pass when |
|---|---|---|---|
| 0 | owner | `python dev/studio/studio.py drill setup` | Issues D1-D4 exist, `status:ready` |
| 1 | both | In Claude Code: `/studio-start` | Each sees its own login, the 4 drill tasks, no conflicts; plugin reported current |
| 2 | owner / djacheta | `/studio-start <D1>` / `/studio-start <D2>` | Each is assigned their task, on `task/<n>-...`; the other sees it in `studio.py tasks` |
| 3 | both, **same moment** (count down on a call) | `python dev/studio/studio.py claim <D3>` | Exactly one succeeds; the other is refused "claimed ... a moment before you"; the issue has one assignee. Winner then: `studio.py release <D3>` |
| 4 | each | Create `studio/drill/<your-login>.md` with one line; commit; push the task branch | `git push` works; `studio.py conflicts` on the other PC lists the pushed branch only if areas overlap (both in `studio-knowledge`: expect a notice) |
| 5 | each | Try the guard: `git switch main`, edit any `games/**` file, `git commit -am test` | Refused by `studio-guard`; then `git checkout -- .` and switch back to your task branch |
| 6 | each | `/studio-end` | Handoff `studio/handoffs/<date>-<login>-task-<n>.md` written; PR opened with the template, `Closes #<n>`; task shows `status:review` |
| 7 | owner | Review and merge both drill PRs (squash) | Both merged; the issues close |
| 8 | both | Claim D4 together (`--ack-conflict` after agreeing in the issue); each on own branch edits **line 3** of `studio/drill/shared.md` differently; push; open PRs | The second PR shows a conflict on GitHub; the second developer runs `git merge origin/main`, gets a CONFLICT, resolves it by hand with the other's agreement, pushes. Nothing was overwritten silently |
| 9 | djacheta | Skill update drill: on a task branch add one line to `skills/session-learning/SKILL.md`, bump `.claude-plugin/plugin.json` (patch +1), PR, owner merges | CI `plugin-version` passes; on the owner's PC `git pull` prints "updating your installed LihFolk skills" and `studio.py start` says the plugin is current (restart Claude Code to load it) |
| 10 | both | `git pull`; `/studio-start` | Both see each other's handoffs and the merged drill files; no local changes |
| 11 | owner | Cleanup PR: delete `studio/drill/`, keep the handoffs; revert the drill line in the skill with another version bump | CI green; merged |
| 12 | owner | Post the results table below on the D1 issue | Every row PASS, or FAIL with the output |

## Results template (post on the D1 issue)

```
| Step | Result | Evidence (issue/PR/commit, command output) |
|---|---|---|
| 1 start | | |
| 2 claim own | | |
| 3 race | | |
| 4 push + conflicts notice | | |
| 5 guard on main | | |
| 6 end/handoff/PR | | |
| 7 merge | | |
| 8 same-line conflict | | |
| 9 skill update via pull | | |
| 10 sync | | |
| 11 cleanup | | |
```

The milestone is met when every row passes on the two real PCs. Until then PROJECT_STATE keeps saying "not demonstrated".
