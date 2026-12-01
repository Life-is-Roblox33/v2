#!/usr/bin/env python3
"""Read-only guarantee: session hooks and checks must not modify tracked files.

    python dev/studio/test_readonly.py

Copies the working tree into a fresh temp git repo, then runs, exactly as Claude Code would (POSIX branch of each
polyglot hook command): every SessionStart and UserPromptSubmit hook in .claude/settings.json, the plugin's
PostToolUse Luau check hook, `studio.py hook-session`, `checks.py all` and the vault check tools. Passes only if
`git status --porcelain` stays empty. Also checks RESEARCH_HOOK=readonly leaves a waiting inbox file alone.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from test_studio import remove_tree  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))


def run(cmd, cwd, stdin=None, env=None, shell=False):
    e = dict(os.environ, **(env or {}))
    return subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True, env=e, shell=shell, timeout=600)


def status(repo):
    return run(["git", "status", "--porcelain"], repo).stdout.strip()


def main():
    if shutil.which("sh") is None:
        print("SKIP  read-only test (needs sh to run the hook commands)")
        return 0
    tmp = Path(tempfile.mkdtemp(prefix="studio_ro_"))
    repo = tmp / "repo"
    try:
        files = run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], ROOT).stdout.split("\0")
        for f in filter(None, files):
            src = ROOT / f
            if src.is_file():
                (repo / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, repo / f)
        env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
        run(["git", "init", "-q", "-b", "main"], repo)
        run(["git", "add", "-A"], repo)
        r = run(["git", "commit", "-q", "-m", "snapshot"], repo, env=env)
        check("snapshot repo created", r.returncode == 0 and status(repo) == "", r.stderr[-200:])
        py = sys.executable
        hook_env = {"CLAUDE_PROJECT_DIR": str(repo), "CLAUDE_PLUGIN_ROOT": str(repo), "PATH": f"{Path(py).parent}{os.pathsep}{os.environ['PATH']}"}

        settings = json.loads((repo / ".claude" / "settings.json").read_text(encoding="utf-8"))
        for event, groups in settings["hooks"].items():
            for g in groups:
                for h in g["hooks"]:
                    stdin = json.dumps({"hook_event_name": event, "prompt": "Redesign the egg shop UI and economy for my Roblox game"})
                    r = run(["sh", "-c", h["command"]], repo, stdin=stdin, env=hook_env)
                    label = h["command"].split("/")[-1].split('"')[0][:40]
                    check(f"{event} hook ({label}) runs and leaves tracked files alone",
                          r.returncode == 0 and status(repo) == "", (r.stderr or status(repo))[-300:])

        plugin = json.loads((repo / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        luau = next(repo.glob("games/*/src/**/*.luau"))
        for g in plugin["hooks"]["PostToolUse"]:
            for h in g["hooks"]:
                stdin = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(luau)}})
                r = run(["sh", "-c", h["command"]], repo, stdin=stdin, env=hook_env)
                check("plugin PostToolUse Luau check leaves tracked files alone", status(repo) == "", status(repo)[-300:])

        commands = [
            ("studio.py hook-session", [py, "dev/studio/studio.py", "hook-session"]),
            ("checks.py all", [py, "dev/studio/checks.py", "all"]),
            ("vault build_index --check", [py, "LihFolk Vault V2/_tools/build_index.py", "--check"]),
            ("vault api_check --strict", [py, "LihFolk Vault V2/_tools/api_check.py", "--strict"]),
            ("vault consistency --strict", [py, "LihFolk Vault V2/_tools/consistency.py", "--strict"]),
            ("vault eval", [py, "LihFolk Vault V2/_tools/eval.py", "--min-hit3", "0.85"]),
            ("vault search", [py, "LihFolk Vault V2/_tools/vault.py", "datastore session locking"]),
            ("research --consult", [py, "research/Roblox Game Research/_tools/research_index.py", "--consult", "egg shop"]),
        ]
        for label, cmd in commands:
            r = run(cmd, repo, env=hook_env)
            check(f"{label} leaves tracked files alone", status(repo) == "", status(repo)[-300:])

        inbox = repo / "research" / "Roblox Game Research" / "_inbox" / "Fish It - test.png"
        inbox.write_bytes(b"\x89PNG\r\n\x1a\nfake")
        before = status(repo)
        cmd = settings["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        r = run(["sh", "-c", cmd], repo, env=dict(hook_env, RESEARCH_HOOK="readonly"))
        check("RESEARCH_HOOK=readonly: inbox file left in place, nothing else changed",
              inbox.exists() and status(repo) == before, status(repo)[-300:])
    finally:
        try:
            remove_tree(tmp)
        except OSError as e:
            print(f"cleanup error: {e}")
        check("temp folder removed", not tmp.exists())
    fails = results.count(False)
    print(f"\n{len(results) - fails}/{len(results)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
