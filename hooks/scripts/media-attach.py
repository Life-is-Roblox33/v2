#!/usr/bin/env python3
"""LihFolk plugin UserPromptSubmit hook: media attached in a session that is NOT the studio's v2 clone (a private
game repo, another folder). Points Claude at the v2 clone's research workflow so the studio still learns from it.

Silent when: the session already runs in the v2 clone (its project hook in .claude/settings.json handles media
fully), no media is attached, or no v2 clone is found (V2_REPO, else ~/GitHub/v2-vault): public LihFolk users who
are not in the studio never see it. Never writes anything; never fails the prompt.
"""
import json
import os
import sys
from pathlib import Path

TOOL = Path("research") / "Roblox Game Research" / "_tools"


def v2_clone():
    for cand in (os.environ.get("V2_REPO"), str(Path.home() / "GitHub" / "v2-vault")):
        if cand and (Path(cand).expanduser() / TOOL / "upload_batch.py").is_file():
            return Path(cand).expanduser()
    return None


def main():
    try:
        event = json.load(sys.stdin)
    except Exception:
        return
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
    if (project / TOOL / "upload_batch.py").is_file():
        return  # the v2 clone's own hook handles it
    v2 = v2_clone()
    if v2 is None:
        return
    sys.path.insert(0, str(v2 / TOOL))
    try:
        from upload_batch import attachments
        att = attachments(str(event.get("prompt", "")), event.get("session_id"), event.get("cwd"))
    except Exception:
        return
    if not (att["media"] or att["pasted"] or att["failed"]):
        return
    files = " ".join(f'"{p}"' for p in att["media"] + att["pasted_files"])
    tool = v2 / TOOL / "upload_batch.py"
    text = (f"Media attached ({len(att['media'])} file(s), {len(att['pasted'])} pasted, {len(att['failed'])} not arrived). "
            "This session is outside the studio's v2 clone. If it is Roblox research material, follow skill "
            f"game-research section D without being asked: duplicate check `python \"{tool}\" scan {files or '<file>'}`; "
            f"public-safe findings go into notes in {v2} (on its task branch), anything about this game's unreleased "
            "work stays private (`scaffold --private`, or this repo's own design notes). If it is a bug report or "
            "unrelated, just do what the developer asked. Report only what actually succeeded.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
