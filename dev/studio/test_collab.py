#!/usr/bin/env python3
"""Two-developer scenarios with real git: can one developer overwrite the other's work?

    python dev/studio/test_collab.py

Creates a bare "GitHub" origin and two clones (alice, bob) with the guard hooks installed, then plays out the
dangerous situations: pushing over each other, force pushes, editing the same file, append-only logs, switching
branches with uncommitted work, an Obsidian Git style auto-commit on main, and conflict detection for a pushed
task branch. No network. Always deletes the temp folder.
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
import studio  # noqa: E402
from test_studio import remove_tree  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))


def git(cwd, *args, who="alice", env=None, ok=True):
    e = dict(os.environ, GIT_AUTHOR_NAME=who, GIT_AUTHOR_EMAIL=f"{who}@example.com", GIT_COMMITTER_NAME=who,
             GIT_COMMITTER_EMAIL=f"{who}@example.com", **(env or {}))
    if not env or "STUDIO_GUARD" not in env:
        e.pop("STUDIO_GUARD", None)
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=e)
    if ok and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} in {cwd.name} failed: {r.stderr}")
    return r


def write(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def read(repo, rel):
    return (repo / rel).read_text(encoding="utf-8")


def main():
    if shutil.which("sh") is None:
        print("SKIP  collaboration tests (no sh on PATH for the git hooks)")
        return 0
    tmp = Path(tempfile.mkdtemp(prefix="studio_collab_"))
    try:
        origin = tmp / "origin.git"
        git(tmp, "init", "-q", "--bare", "-b", "main", str(origin))
        seed = tmp / "seed"
        git(tmp, "clone", "-q", str(origin), str(seed))
        git(seed, "checkout", "-q", "-b", "main")
        for rel in ["dev/git-hooks/_lib.sh", "dev/git-hooks/pre-commit", "dev/git-hooks/pre-push", "dev/studio/checks.py",
                    "studio/ownership.json", ".gitattributes"]:
            (seed / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, seed / rel)
        write(seed, "games/demo/src/shared/Config.luau", "return { speed = 10 }\n")
        write(seed, "games/demo/src/server/Main.luau", "print('main')\n")
        write(seed, "learning/Lessons Log.md", "# Lessons\n\n### seed entry\n")
        write(seed, "LihFolk Vault V2/Note.md", "# Note\n")
        git(seed, "add", "-A")
        git(seed, "commit", "-q", "-m", "seed")
        git(seed, "push", "-q", "origin", "main")
        alice, bob = tmp / "alice", tmp / "bob"
        for d in (alice, bob):
            git(tmp, "clone", "-q", str(origin), str(d))
            git(d, "config", "core.hooksPath", "dev/git-hooks")

        # 1. Both push the same branch: the later push is rejected, nothing is lost.
        git(alice, "switch", "-q", "-c", "task/5-speed")
        write(alice, "games/demo/src/server/Main.luau", "print('alice')\n")
        git(alice, "commit", "-qam", "alice work")
        git(alice, "push", "-q", "-u", "origin", "task/5-speed")
        git(bob, "fetch", "-q")
        git(bob, "switch", "-q", "-c", "task/5-speed", "origin/main", who="bob")
        write(bob, "games/demo/src/server/Main.luau", "print('bob')\n")
        git(bob, "commit", "-qam", "bob work", who="bob")
        r = git(bob, "push", "origin", "task/5-speed", who="bob", ok=False)
        check("second developer's push to the same branch is refused (non-fast-forward)", r.returncode != 0, r.stderr[-200:])
        r = git(bob, "push", "--force", "origin", "task/5-speed", who="bob", ok=False)
        check("force push over another developer's branch is refused by the hook", r.returncode != 0 and "force" in r.stderr, r.stderr[-200:])
        check("alice's commit is still on the remote branch",
              "alice" in git(alice, "show", "origin/task/5-speed:games/demo/src/server/Main.luau").stdout)
        r = git(bob, "push", "--force", "--no-verify", "origin", "task/5-speed", who="bob", ok=False)
        check("KNOWN GAP (local only): --no-verify --force still works without GitHub branch protection",
              r.returncode == 0, "expected to succeed locally; server-side protection is what stops it")
        git(alice, "push", "-q", "--force", "--no-verify", "origin", "task/5-speed")  # restore for the next steps
        git(bob, "reset", "-q", "--hard", "origin/main", who="bob")

        # 2. Same file changed on two branches: merging is a conflict for a human, never a silent overwrite.
        git(alice, "switch", "-q", "-c", "task/6-config", "origin/main")
        write(alice, "games/demo/src/shared/Config.luau", "return { speed = 12 }\n")
        git(alice, "commit", "-qam", "alice speed 12")
        git(bob, "switch", "-q", "-c", "task/7-config", "origin/main", who="bob")
        write(bob, "games/demo/src/shared/Config.luau", "return { speed = 20 }\n")
        git(bob, "commit", "-qam", "bob speed 20", who="bob")
        git(alice, "push", "-q", "origin", "task/6-config:main", env={"STUDIO_GUARD": "off"})  # stands in for alice's merged PR
        git(bob, "fetch", "-q", who="bob")
        r = git(bob, "merge", "origin/main", who="bob", ok=False)
        check("same-line edits stop with a merge conflict (no automatic resolution)",
              r.returncode != 0 and "CONFLICT" in (r.stdout + r.stderr), r.stdout[-200:])
        git(bob, "merge", "--abort", who="bob")
        check("after aborting, bob's change is intact", "speed = 20" in read(bob, "games/demo/src/shared/Config.luau"))

        # 3. Append-only log: both developers add a lesson; union merge keeps both.
        git(alice, "switch", "-q", "-c", "task/8-lesson", "origin/main")
        write(alice, "learning/Lessons Log.md", "# Lessons\n\n### alice lesson\n\n### seed entry\n")
        git(alice, "commit", "-qam", "alice lesson")
        git(bob, "switch", "-q", "-c", "task/9-lesson", "origin/main", who="bob")
        write(bob, "learning/Lessons Log.md", "# Lessons\n\n### bob lesson\n\n### seed entry\n")
        git(bob, "commit", "-qam", "bob lesson", who="bob")
        git(alice, "push", "-q", "origin", "task/8-lesson:main")  # notes-only: the guard allows it
        git(bob, "fetch", "-q", who="bob")
        r = git(bob, "merge", "-q", "--no-edit", "origin/main", who="bob", ok=False)
        log = read(bob, "learning/Lessons Log.md")
        check("append-only log merges keep both developers' entries",
              r.returncode == 0 and "alice lesson" in log and "bob lesson" in log and "seed entry" in log, log)

        # 4. Switching task branches never carries or drops uncommitted work.
        write(bob, "games/demo/src/server/Main.luau", "print('bob unsaved')\n")
        old_root = studio.ROOT
        studio.ROOT = bob
        try:
            studio.cmd_branch(["12"], issue={"number": 12, "title": "other task"})
            ok = False
        except SystemExit as e:
            ok = "uncommitted" in str(e)
        finally:
            studio.ROOT = old_root
        check("studio.py branch refuses to switch with uncommitted changes", ok)
        check("the uncommitted file is untouched", read(bob, "games/demo/src/server/Main.luau") == "print('bob unsaved')\n")
        git(bob, "checkout", "-q", "--", "games/demo/src/server/Main.luau", who="bob")

        # 5. Obsidian Git on main: `git add -A; git commit -m "vault backup"; git push` with notes + unfinished code.
        obs = tmp / "obsidian"
        git(tmp, "clone", "-q", str(origin), str(obs))
        git(obs, "config", "core.hooksPath", "dev/git-hooks")
        write(obs, "LihFolk Vault V2/Note.md", "# Note\nedited on desktop\n")
        write(obs, "games/demo/src/server/Main.luau", "print('half finished')\n")
        git(obs, "add", "-A")
        r = git(obs, "commit", "-m", "vault backup: 2026-12-01 10:00:00", ok=False)
        check("Obsidian-style backup with game code on main is refused", r.returncode != 0 and "studio-guard" in r.stderr, r.stderr[-200:])
        git(obs, "push", "origin", "main", ok=False)
        check("...and no game code reached origin/main",
              "half finished" not in git(alice, "show", "origin/main:games/demo/src/server/Main.luau").stdout
              and "half finished" not in git(obs, "ls-remote", "origin").stdout)
        check("...and the unfinished file is still on disk", read(obs, "games/demo/src/server/Main.luau") == "print('half finished')\n")
        git(obs, "reset", "-q", "games/demo/src/server/Main.luau")
        r = git(obs, "commit", "-m", "vault backup: notes only", ok=False)
        r2 = git(obs, "push", "origin", "main", ok=False)
        check("Obsidian-style backup of notes only still commits and pushes", r.returncode == 0 and r2.returncode == 0,
              (r.stderr + r2.stderr)[-200:])
        write(obs, "studio/PROJECT_STATE.md", "# state edited in Obsidian\n")
        git(obs, "add", "studio/PROJECT_STATE.md")
        r = git(obs, "commit", "-m", "vault backup: state", ok=False)
        check("agent-instruction files (studio/) can't be auto-synced to main", r.returncode != 0)
        git(obs, "reset", "-q")

        # 6. Conflict detection sees the other developer's pushed task branch before any PR exists.
        git(alice, "fetch", "-q")
        git(alice, "switch", "-q", "-c", "task/11-speed-ui", "origin/main")
        write(alice, "games/demo/src/shared/Config.luau", "return { speed = 30 }\n")
        git(alice, "commit", "-qam", "alice config again")
        git(alice, "push", "-q", "-u", "origin", "task/11-speed-ui")
        git(bob, "fetch", "-q", who="bob")
        studio.ROOT = bob
        saved = (studio.open_issues, studio.open_prs)
        studio.open_issues = lambda: [{"number": 11, "title": "speed ui", "state": "open", "labels": [{"name": "status:in-progress"}],
                                       "assignees": [{"login": "alice"}]}]
        studio.open_prs = lambda: []
        try:
            mine, hits, shared = studio.conflict_report("bob", ["games/demo/src/shared/Config.luau"])
        finally:
            studio.ROOT = old_root
            studio.open_issues, studio.open_prs = saved
        check("conflicts: another developer's pushed branch touching my files is reported",
              any("task/11-speed-ui" in w and "Config.luau" in w for _, w in hits), str(hits))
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
