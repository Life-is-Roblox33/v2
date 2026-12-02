---
description: END checklist for a studio session (validate, lessons, task status, handoff, commit, push, PR)
---

Run the studio END checklist (studio/README.md → Session lifecycle). Report only what actually ran.

1. `python dev/studio/studio.py end`: studio checks, lint gate, secret scan; then the tests that apply to what changed: `lune run games/<game>/tests/run.luau`, `/rbx-test <game>` (only with Studio open on this PC). A check that didn't run is reported as "not run" with the reason, never as passed.
2. Verified lessons: follow the `session-learning` skill (learning/). Skip if nothing was learned.
3. Decisions made this session: append to `studio/DECISIONS.md` (and the research Reference Log for design choices). Update `studio/PROJECT_STATE.md` only if something it states changed.
4. Handoff: `python dev/studio/studio.py handoff`, then fill in Done / Verified / Not done / Watch out (under ~40 lines).
4b. Research from attached media (v2 clone only): `python "research/Roblox Game Research/_tools/upload_batch.py" audit` and `incomplete` must be clean; if `upload_batch.py intel status` shows private notes, commit them in `~/GitHub/studio-intel` (push only if it has a remote) and say whether they are shared.
5. Commit on the task branch with explicit paths (`git add <paths>`, never blind `-A`), message says what changed. Never commit on main (the hook refuses source there anyway).
6. Push the task branch: `git push -u origin <branch>` (routine; allowed once the checks pass). Never force-push.
7. Open or update the PR with `.github/PULL_REQUEST_TEMPLATE.md`, `Closes #<issue>`. Major architecture, security, destructive, permission, paid or publishing changes: add the `needs-owner-approval` label and say so. Then `python dev/studio/studio.py status <issue> review --note "PR #<n>"`.
8. Tell the developer in 5 lines max: what's done, what's verified, PR link, what's next, anything waiting for the owner.
