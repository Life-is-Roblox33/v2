---
description: START checklist for a studio session (identity, local changes, fetch, state, tasks, conflicts, branch)
argument-hint: "[issue number to claim, optional]"
---

Run the studio START checklist (studio/README.md → Session lifecycle). Change nothing until it is done.

1. Run `python dev/studio/studio.py start` (Windows without `python`: `py -3`). It verifies the GitHub login and git author, the `origin` remote, local changes, fetches, lists tasks, ownership and conflicts. If `gh` isn't signed in, stop and ask the developer to run `gh auth login` with **their own** account.
2. Uncommitted changes you didn't make in this session: leave them alone and tell the developer. Never stash, reset, checkout or clean them.
3. Read `studio/PROJECT_STATE.md`, the newest 2-3 files in `studio/handoffs/`, and the docs of the area you'll touch (`studio/ownership.json` → area; game README/TESTING/DESIGN).
4. Task: if `$ARGUMENTS` names an issue, `python dev/studio/studio.py claim $ARGUMENTS`. Otherwise show the ready tasks and ask which to claim, or create one with `studio.py new "<title>" --area <id> --priority P2` (fill in acceptance criteria and testing requirements). Never take a task assigned to someone else.
5. If claim reports overlap with the other developer's active work (especially a `shared` area), stop and propose how to split the work; comment on both issues; rerun with `--ack-conflict` only after the developer agrees.
6. Confirm you're on `task/<issue>-<slug>` and summarize in 5 lines max: who, branch, task, conflicts, what you'll do first.
