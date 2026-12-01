#!/usr/bin/env python3
"""Builds the private-repo scaffold for a real game into a temp folder (no GitHub) and checks it.

    python dev/studio/test_new_game_repo.py

Passes when: the game's own commits come across, files sit at the same paths (Rojo project, tests), the new repo's
studio checks pass, research is NOT copied unless asked, and this repository is left untouched (no new branches,
no file changes). Needs a non-shallow clone for a meaningful history count.
"""
import os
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


def git(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True).stdout.strip()


def main():
    game = "grow-a-monster"
    before = (git(ROOT, "status", "--porcelain"), git(ROOT, "for-each-ref", "--format=%(refname)"))
    tmp = Path(tempfile.mkdtemp(prefix="newgame_test_"))
    out = tmp / "private"
    try:
        env = dict(os.environ, GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@example.com",
                   GIT_COMMITTER_NAME="test", GIT_COMMITTER_EMAIL="test@example.com")  # CI runners have no git identity
        r = subprocess.run([sys.executable, str(HERE / "new_game_repo.py"), "--game", game, "--out", str(out), "--build"],
                           capture_output=True, text=True, timeout=600, env=env)
        check("scaffold builds and its studio checks pass", r.returncode == 0 and "checks PASS" in r.stdout, (r.stdout + r.stderr)[-400:])
        src_commits = int(git(ROOT, "rev-list", "--count", "HEAD", "--", f"games/{game}") or 0)
        merge = git(out, "log", "--merges", "--format=%H", "-1")
        imported = int(git(out, "rev-list", "--count", f"{merge}^2") or 0) if merge else 0
        check("the game's history came across", imported >= src_commits >= 1 if git(ROOT, "rev-parse", "--is-shallow-repository") == "false"
              else imported >= 1, f"imported {imported}, source {src_commits}")
        check("same paths: Rojo project and tests", (out / f"games/{game}/default.project.json").exists()
              and (out / f"games/{game}/tests/run.luau").exists() and (out / "dev/rbxtest/luau").exists())
        check("competitor research is not copied without --with-research", not (out / "research").exists())
        check("no LihFolk vault copy (it stays public in v2)", not (out / "LihFolk Vault V2").exists())
        tp = out / "THIRD_PARTY.md"
        check("THIRD_PARTY.md credits LihFolk (CC BY 4.0)", tp.exists() and "CC BY 4.0" in tp.read_text(encoding="utf-8"))
        check("new repo is clean and has guard hooks", git(out, "status", "--porcelain") == "" and git(out, "config", "core.hooksPath") == "dev/git-hooks")
        check("this repository is untouched (files and refs)",
              (git(ROOT, "status", "--porcelain"), git(ROOT, "for-each-ref", "--format=%(refname)")) == before)
        r = subprocess.run([sys.executable, str(HERE / "new_game_repo.py"), "--game", game, "--out", str(out), "--build"],
                           capture_output=True, text=True)
        check("never overwrites an existing folder", r.returncode != 0 and "already exists" in (r.stdout + r.stderr))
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
