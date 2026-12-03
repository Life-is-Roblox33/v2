---
description: One-time setup and verification of automatic media learning on this PC (plugin, Pillow, FFmpeg, identity, private studio-intel, Obsidian link), then a live test
---

Set up and verify automatic media learning for the developer at this keyboard (studio/MEDIA_LEARNING.md). Report only what actually ran. Never ask for, read or store passwords, tokens or cookies: sign-ins happen in the developer's own browser (`gh auth login`).

1. Identity: `gh api user --jq .login` must be `username34577` or `djacheta` (studio/ownership.json). If gh isn't signed in, ask the developer to run `gh auth login` themselves.
2. On Windows: `powershell -ExecutionPolicy Bypass -File setup\onboard.ps1 -Install -SkipStudio`. It asks before each install (y/N). It checks and repairs git hooks, `V2_REPO`, the LihFolk plugin and its version, Pillow, FFmpeg (winget), `STUDIO_DEVELOPER`, the local media intake, the private `studio-intel` clone (`~/GitHub/studio-intel`) and the Obsidian link. Elsewhere, run the same steps by hand from MEDIA_LEARNING → *Setup per developer*.
3. Read `.studio-local/onboarding-report.md`. For each item that isn't OK, say what it blocks and the exact fix. If studio-intel says "no access yet", the owner adds the developer as a collaborator and the developer accepts the GitHub invitation.
4. Self-tests: `python "research/Roblox Game Research/_tools/test_media_learning.py"` (and `test_upload_batch.py`). Report SKIPs as not verified.
5. Live test (real, on this PC): ask the developer to drag one Roblox screenshot into this chat with no words. The workflow must run without further instructions (skill game-research, section D) and end with the 6-line reply. Then ask them to drag the same file again: expect `Duplicates: 1` and no new row.
6. Write the result to `studio/handoffs/<date>-<developer>-media-setup.md`: what passed, what was only simulated, and what still needs the other developer.
