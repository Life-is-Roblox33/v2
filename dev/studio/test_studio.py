#!/usr/bin/env python3
"""Self-test for the studio tools and git guard hooks (no network, no GitHub).

    python dev/studio/test_studio.py

Builds a throwaway origin + clone in a temp folder, installs dev/git-hooks there and checks every rule with real
git commands (commits and pushes to main, task branches, force pushes, secrets, place files). Always deletes the
temp folder. Exit 0 = all passed.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import checks  # noqa: E402
import studio  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))


def fake(*parts):
    """Build secret-shaped test strings at runtime so this file never contains one."""
    return "".join(parts)


def unit_tests():
    rx = checks.glob_re
    check("glob ** crosses folders", rx("games/**").match("games/a/b/c.luau"))
    check("glob * stays in one folder", not rx("studio/*.md").match("studio/handoffs/x.md"))
    check("glob **/ matches zero folders", rx("research/**/*.md").match("research/a.md"))
    own = checks.load_ownership()
    area = lambda p: (checks.area_of(p, own) or {}).get("id")  # noqa: E731
    check("shared game module maps to the shared area", area("games/grow-a-monster/src/shared/Config.luau") == "game-grow-a-monster-shared")
    check("game server file maps to the game area", area("games/grow-a-monster/src/server/Main.server.luau") == "game-grow-a-monster")
    check("test harness beats infra", area("dev/rbxtest/rbxtest.py") == "test-harness")
    check("lint tool is infra", area("dev/lint/lint.py") == "infra")
    check("ownership map itself is infra", area("studio/ownership.json") == "infra")
    check("handoffs are studio knowledge", area("studio/handoffs/2026-12-01-x-y.md") == "studio-knowledge")
    k = lambda p: checks.is_knowledge(p, own)  # noqa: E731
    check("vault note is a notes path", k("LihFolk Vault V2/02 Luau Scripting/Note.md"))
    check("vault tool script is not", not k("LihFolk Vault V2/_tools/vault.py"))
    check("research index json is a notes path", k("research/Roblox Game Research/research-index.json"))
    check("game source is not", not k("games/grow-a-monster/src/shared/Config.luau"))
    check("CLAUDE.md is not (instructions go through review)", not k("CLAUDE.md"))
    check("ownership map is not", not k("studio/ownership.json"))
    check("dot-dot paths are never notes", not k("research/x/../../games/a.md"))
    check("upper-case lookalike folders are not notes", not k("LEARNING/evil.md"))
    check("code inside the vault's .obsidian plugins is not notes", not k("LihFolk Vault V2/.obsidian/plugins/x/main.js"))

    positives = {
        "GitHub token": fake("token = gh", "p_", "a1B2" * 9),
        "Anthropic key": fake("key: sk-", "ant-", "api03-", "x" * 30),
        "AWS key": fake("AK", "IA", "ABCDEFGHIJKLMNOP"),
        "private key": fake("-----BEGIN ", "RSA PRIVATE", " KEY-----"),
        "Roblox cookie": fake("_|WARNING:-DO-NOT-", "SHARE-THIS.--Sharing"),
        "hard-coded credential": fake('apiKey = "', "Zm9vYmFyYmF6cXV4cXV1eDEyMzQ1", '"'),
        "Discord webhook": fake("https://discord.com/api/", "webhooks/123456/", "abcdefghijklmnopqrstuvwxyz"),
    }
    for label, line in positives.items():
        check(f"secret scan catches {label}", checks.scan_text("f", [(1, line)]))
    negatives = ['local token = "REPLACE_ME_WITH_YOUR_TOKEN_VALUE"', "STUDIO_BRIDGE_TOKEN=change-me",
                 'password = "<your password here, never commit>"', "sk-ant is the prefix of Anthropic keys",
                 fake("x = gh", "p_", "short")]
    for line in negatives:
        check(f"secret scan ignores: {line[:40]}", not checks.scan_text("f", [(1, line)]))
    check("allow marker silences a line", not checks.scan_text("f", [(1, positives["AWS key"] + "  # secret-scan: allow")]))

    P = checks.PERSONAL
    check("personal Windows path flagged", P.search(fake("C:\\Users\\", "somebody\\OneDrive\\x")))
    check("placeholder Windows path allowed", not P.search("C:\\Users\\<you>\\Documents"))
    check("env-var paths allowed", not P.search("%LOCALAPPDATA%\\Roblox\\mcp.bat $env:USERPROFILE\\.claude"))

    check("porcelain path keeps its first letter", studio.porcelain_path(" M .claude/settings.json") == ".claude/settings.json")
    check("porcelain rename path", studio.porcelain_path("R  old.md -> new.md") == "new.md")
    check("slug", studio.slugify("Add Egg Shop UI (v2)!") == "add-egg-shop-ui-v2")
    body = "### Summary\n\nx\n\n### Dependencies\n\nNeeds #12 and #7\n\n### Acceptance criteria\n\n- [ ] y\n"
    check("issue form section parsed", studio.section(body, "Dependencies") == "Needs #12 and #7")
    check("dependencies parsed", studio.dependencies({"body": body}) == [7, 12])
    check("'_No response_' means empty", studio.section("### Dependencies\n\n_No response_\n", "Dependencies") == "")
    issue = {"state": "open", "labels": [{"name": "status:blocked"}, {"name": "area:infra"}], "assignees": [{"login": "a"}]}
    check("status from label", studio.status_of(issue) == "blocked")
    check("areas from labels", studio.areas_of(issue) == ["infra"])
    check("closed means done", studio.status_of({"state": "closed", "labels": []}) == "done")
    check("unlabelled + unassigned means ready", studio.status_of({"state": "open", "labels": [], "assignees": []}) == "ready")


def remove_tree(path):
    """Windows: git object files are read-only, so clear the flag before deleting."""
    import stat

    def on_error(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)

    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=on_error)
    else:
        shutil.rmtree(path, onerror=on_error)


def git(cwd, *args, env=None, ok=True):
    e = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t",
             GIT_COMMITTER_EMAIL="t@example.com", **(env or {}))
    e.pop("STUDIO_GUARD", None) if not env or "STUDIO_GUARD" not in env else None
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=e)
    if ok and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr}")
    return r


def write(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def hook_tests():
    if shutil.which("sh") is None:
        print("SKIP  git hook tests (no sh on PATH)")
        return
    tmp = Path(tempfile.mkdtemp(prefix="studio_test_"))
    try:
        origin, repo = tmp / "origin.git", tmp / "work"
        git(tmp, "init", "-q", "--bare", "-b", "main", str(origin))
        git(tmp, "clone", "-q", str(origin), str(repo))
        git(repo, "checkout", "-q", "-b", "main")
        for rel in ["dev/git-hooks/_lib.sh", "dev/git-hooks/pre-commit", "dev/git-hooks/pre-push", "dev/studio/checks.py",
                    "studio/ownership.json"]:
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, repo / rel)
        write(repo, "games/demo/src/Main.luau", "print('v1')\n")
        write(repo, "learning/Lessons Log.md", "# Lessons\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "init", env={"STUDIO_GUARD": "off"})
        git(repo, "push", "-q", "origin", "main", env={"STUDIO_GUARD": "off"})
        git(repo, "config", "core.hooksPath", "dev/git-hooks")

        write(repo, "games/demo/src/Main.luau", "print('v2 unfinished')\n")
        git(repo, "add", "games/demo/src/Main.luau")
        r = git(repo, "commit", "-m", "vault backup: code", ok=False)
        check("hook: code commit on main refused", r.returncode != 0 and "studio-guard" in r.stderr, r.stderr[-300:])
        git(repo, "reset", "-q", "games/demo/src/Main.luau")

        git(repo, "mv", "games/demo/src/Main.luau", "learning/Main.md")
        r = git(repo, "commit", "-m", "vault backup: rename", ok=False)
        check("hook: moving game code into a notes folder on main refused", r.returncode != 0 and "studio-guard" in r.stderr, r.stderr[-300:])
        git(repo, "reset", "-q", "--hard", "HEAD")
        write(repo, "games/demo/src/Main.luau", "print('v2 unfinished')\n")  # the next scenarios use this edit

        write(repo, "learning/Lessons Log.md", "# Lessons\n- new note\n")
        git(repo, "add", "learning/Lessons Log.md")
        r = git(repo, "commit", "-m", "vault backup: notes", ok=False)
        check("hook: notes-only commit on main allowed", r.returncode == 0, r.stderr[-300:])
        r = git(repo, "push", "origin", "main", ok=False)
        check("hook: notes-only push to main allowed (Obsidian sync keeps working)", r.returncode == 0, r.stderr[-300:])

        git(repo, "add", "games/demo/src/Main.luau")
        git(repo, "commit", "-q", "-m", "bypassed", env={"STUDIO_GUARD": "off"})
        r = git(repo, "push", "origin", "main", ok=False)
        check("hook: push of source to main refused", r.returncode != 0 and "pull requests" in r.stderr, r.stderr[-300:])
        git(repo, "reset", "-q", "--hard", "origin/main")

        git(repo, "switch", "-q", "-c", "task/1-demo")
        write(repo, "games/demo/src/Main.luau", "print('task work')\n")
        git(repo, "add", "-A")
        r = git(repo, "commit", "-m", "task work", ok=False)
        check("hook: code commit on a task branch allowed", r.returncode == 0, r.stderr[-300:])
        r = git(repo, "push", "-u", "origin", "task/1-demo", ok=False)
        check("hook: task branch push allowed", r.returncode == 0, r.stderr[-300:])
        git(repo, "commit", "-q", "--amend", "-m", "rewritten")
        r = git(repo, "push", "--force", "origin", "task/1-demo", ok=False)
        check("hook: force push refused", r.returncode != 0 and "force" in r.stderr, r.stderr[-300:])
        git(repo, "reset", "-q", "--hard", "origin/task/1-demo")

        write(repo, "games/demo/src/Secrets.luau", "local k = \"" + fake("gh", "p_", "Q" * 36) + "\"\n")
        git(repo, "add", "-A")
        r = git(repo, "commit", "-m", "oops", ok=False)
        check("hook: staged secret refused", r.returncode != 0 and "secret" in r.stderr, r.stderr[-300:])
        git(repo, "reset", "-q")
        (repo / "games/demo/src/Secrets.luau").unlink()

        write(repo, "games/demo/Place.rbxl", "binary place")
        git(repo, "add", "-f", "games/demo/Place.rbxl")
        r = git(repo, "commit", "-m", "place", ok=False)
        check("hook: place file refused", r.returncode != 0 and "Place.rbxl" in r.stderr, r.stderr[-300:])
        git(repo, "reset", "-q")

        write(repo, "games/demo/src/Leak.luau", "-- " + fake("AK", "IA", "ZZZZZZZZZZZZZZZZ") + "\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "leak", env={"STUDIO_GUARD": "off"})
        r = git(repo, "push", "origin", "task/1-demo", ok=False)
        check("hook: push adding a secret refused", r.returncode != 0 and "secret" in r.stderr, r.stderr[-300:])

        r = git(repo, "push", "origin", ":main", ok=False)
        check("hook: deleting main refused", r.returncode != 0 and "delete" in r.stderr, r.stderr[-300:])
    finally:
        try:
            remove_tree(tmp)
        except OSError as e:
            print(f"cleanup error: {e}")
        check("temp folder removed", not tmp.exists())


def main():
    unit_tests()
    hook_tests()
    fails = results.count(False)
    print(f"\n{len(results) - fails}/{len(results)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
