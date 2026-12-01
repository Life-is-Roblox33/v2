#!/usr/bin/env python3
"""End-to-end: does a skill change made by one developer reach the other's Claude Code with a plain `git pull`?

    python dev/studio/test_skills_update.py        # needs the `claude` CLI; skips without it

Builds an origin and two clones of this working tree, installs the LihFolk plugin from clone A into an isolated
Claude config (CLAUDE_CONFIG_DIR, so your real setup is untouched), lets developer B edit a skill, bump the plugin
version and push, then has A run `git pull`. Passes when A's installed plugin holds B's edit (post-merge hook ->
studio.py skills-update), and when a pull without a version change updates nothing.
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


def sh(cmd, cwd, env, ok=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env, timeout=600)
    if ok and r.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, cmd))}: {r.stderr[-400:]}")
    return r


def main():
    claude = shutil.which("claude")
    if not claude or not shutil.which("sh"):
        print("SKIP  skills update test (needs the claude CLI and sh)")
        return 0
    tmp = Path(tempfile.mkdtemp(prefix="studio_skills_"))
    try:
        env = dict(os.environ, CLAUDE_CONFIG_DIR=str(tmp / "claude-config-a"), GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
        env.pop("STUDIO_GUARD", None)
        seed = tmp / "seed"
        files = sh(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], ROOT, env).stdout.split("\0")
        for f in filter(None, files):
            if (ROOT / f).is_file():
                (seed / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / f, seed / f)
        sh(["git", "init", "-q", "-b", "main"], seed, env)
        sh(["git", "add", "-A"], seed, env)
        sh(["git", "commit", "-q", "-m", "snapshot"], seed, env)
        origin = tmp / "origin.git"
        sh(["git", "clone", "-q", "--bare", str(seed), str(origin)], tmp, env)
        a, b = tmp / "alice", tmp / "bob"
        for d in (a, b):
            sh(["git", "clone", "-q", str(origin), str(d)], tmp, env)
            sh(["git", "config", "core.hooksPath", "dev/git-hooks"], d, env)

        sh([claude, "plugin", "marketplace", "add", str(a)], tmp, env)
        sh([claude, "plugin", "install", "lihfolk@lihfolk"], tmp, env)
        listed = json.loads(sh([claude, "plugin", "list", "--json"], tmp, env).stdout)
        mine = next(p for p in listed if p["id"] == "lihfolk@lihfolk")
        v0 = mine["version"]
        check("developer A has the plugin installed from their clone", Path(mine["readFromFolder"]).resolve() == a.resolve())

        # B: notes-only edit and no version bump -> A's pull must not touch the plugin
        (b / "learning" / "Probe.md").write_text("probe\n", encoding="utf-8")
        sh(["git", "add", "learning/Probe.md"], b, env)
        sh(["git", "commit", "-q", "-m", "notes only"], b, env)
        sh(["git", "push", "-q", "origin", "main"], b, env)
        r = sh(["git", "pull", "-q", "--no-rebase"], a, env)
        check("pull without a plugin version change leaves the plugin alone", "updating your installed" not in r.stderr, r.stderr[-200:])

        # B: edit a skill and bump the version on a task branch, merged to main (stands in for the PR merge)
        sh(["git", "switch", "-q", "-c", "task/99-skill-probe"], b, env)
        skill = b / "skills" / "session-learning" / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\nPROBE-FROM-DEVELOPER-B\n", encoding="utf-8")
        pj = b / ".claude-plugin" / "plugin.json"
        data = json.loads(pj.read_text(encoding="utf-8"))
        parts = data["version"].split(".")
        data["version"] = ".".join(parts[:-1] + [str(int(parts[-1]) + 1)])
        pj.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        sh(["git", "commit", "-qam", "skill probe + version bump"], b, env)
        r = sh([sys.executable, "dev/studio/checks.py", "plugin-version", "--range", "main...HEAD"], b, env, ok=False)
        check("CI check accepts a skill change that bumps the version", r.returncode == 0, r.stdout[-200:])
        sh(["git", "push", "-q", "origin", "task/99-skill-probe:main"], b, dict(env, STUDIO_GUARD="off"))

        r = sh(["git", "pull", "--no-rebase"], a, env)
        listed = json.loads(sh([claude, "plugin", "list", "--json"], tmp, env).stdout)
        mine = next(p for p in listed if p["id"] == "lihfolk@lihfolk")
        cached = Path(mine["installPath"]) / "skills" / "session-learning" / "SKILL.md"
        check("A's `git pull` updated the installed plugin version", mine["version"] == data["version"] != v0,
              f"{v0} -> {mine['version']}; hook said: {r.stderr[-300:]}")
        check("A's installed skill now has B's edit", cached.exists() and "PROBE-FROM-DEVELOPER-B" in cached.read_text(encoding="utf-8"))
        check("A's working tree is clean after the update", sh(["git", "status", "--porcelain"], a, env).stdout.strip() == "")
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
