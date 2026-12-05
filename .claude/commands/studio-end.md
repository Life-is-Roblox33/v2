---
description: END checklist for a studio session (validate, lessons, task status, handoff, commit, push, PR)
---

Run the studio END checklist (studio/README.md → Session lifecycle). Report only what actually ran.

1. `python dev/studio/studio.py end`: studio checks, lint gate, secret scan; then the tests that apply to what changed: `lune run games/<game>/tests/run.luau`, `/rbx-test <game>` (only with Studio open on this PC). A check that didn't run is reported as "not run" with the reason, never as passed.
2. Verified lessons: follow the `session-learning` skill (learning/). Skip if nothing was learned.
3. Decisions made this session: append to `studio/DECISIONS.md` (and the research Reference Log for design choices). Update `studio/PROJECT_STATE.md` only if something it states changed.
4. Handoff: `python dev/studio/studio.py handoff`, then fill in Done / Verified / Not done / Watch out (under ~40 lines).
4b. Research from attached media (v2 clone only): `python "research/Roblox Game Research/_tools/upload_batch.py" audit` and `incomplete` must be clean; then `upload_batch.py intel sync` (private notes: guard, commit, merge, push to `Life-is-Roblox33/studio-intel`). Say whether they were synchronized.
5. Commit on the task branch with explicit paths (`git add <paths>`, never blind `-A`), message says what changed. Never commit on main (the hook refuses source there anyway).
6. Push the task branch: `git push -u origin <branch>` (routine; allowed once the checks pass). Never force-push.
7. Open or update the PR with `.github/PULL_REQUEST_TEMPLATE.md`, `Closes #<issue>`. Major architecture, security, destructive, permission, paid or publishing changes: add the `high-impact` label and link the review packet. Then `python dev/studio/studio.py status <issue> review --note "PR #<n>"`, and once the validation above passed, merge it yourself: `gh pr merge <n> --auto --merge` (no approval from the other developer needed; studio/WORKFLOW.md rule 11). Never `--squash`/`--rebase` a shared branch, never `--admin` past failing checks.
8. Tell the developer in 5 lines max: what's done, what's verified, PR link, what's next, anything still waiting (CI, a human decision on paid/publishing/destructive steps).
