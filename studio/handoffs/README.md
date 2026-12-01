---
title: Session Handoffs
tags: [studio, handoffs]
---

# Session handoffs

One file per session: `YYYY-MM-DD-<github-login>-<task-or-topic>.md` (lowercase), made with `python dev/studio/studio.py handoff` from [the template](_template.md). Only edit your own handoffs; unique names mean two developers never conflict here. Keep each under about 40 lines: what the next session (yours or the other developer's) needs, not a diary. Verified facts link their evidence. CI checks names and headings.

At the start of a session read the newest 2-3 (`studio.py start` lists them). Move anything that stays true into `PROJECT_STATE.md`, `DECISIONS.md` or the game docs; handoffs are not long-term memory.
