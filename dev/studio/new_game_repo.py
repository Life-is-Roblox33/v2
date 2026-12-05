#!/usr/bin/env python3
"""Scaffold a PRIVATE repository for one commercial game (studio/PRIVATE_REPO_ARCHITECTURE.md). Standard library + git.

    python dev/studio/new_game_repo.py --game grow-a-monster                         # dry run: prints the plan
    python dev/studio/new_game_repo.py --game grow-a-monster --out ../gam-private --build
    python dev/studio/new_game_repo.py --game grow-a-monster --out ../gam-private --build --publish --org Life-is-Roblox33 --name grow-a-monster

--build  makes a NEW local repo in --out (must not exist): the game folder with its full git history at the same
         path (games/<game>/, via git subtree, so Rojo and tests need no edits), its test reports, the studio
         tooling (dev/, setup/, .claude commands, toolchain configs, studio docs), a fresh PROJECT_STATE, DECISIONS
         and ownership map, labels, THIRD_PARTY.md, CODEOWNERS and a minimal CI workflow. Then runs checks.py all
         inside it. This repository is only read (a temporary clone does the history export).
--publish (either admin; the human developer confirms first) creates <org>/<name> as a PRIVATE, non-fork repository with the GitHub CLI
         and pushes main. It never changes the visibility of an existing repository.
--with-research  also copies research/Roblox Game Research (competitor analysis belongs in the private repo).
"""
import argparse
import datetime
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLING = ["dev/lint", "dev/rbxtest", "dev/review", "dev/studio", "dev/git-hooks", "setup", "rokit.toml", "selene.toml",
           "stylua.toml", ".gitattributes", ".gitignore", ".claude/commands/rbx-test.md", ".claude/commands/studio-start.md",
           ".claude/commands/studio-end.md", ".github/ISSUE_TEMPLATE", ".github/PULL_REQUEST_TEMPLATE.md",
           "studio/README.md", "studio/WORKFLOW.md", "studio/ONBOARDING.md", "studio/OWNERSHIP.md", "studio/ASSET_POLICY.md",
           "studio/STUDIO_COLLAB.md", "studio/OBSIDIAN_SYNC.md", "studio/SECURITY.md", "studio/INTEGRATION_TEST.md",
           "studio/PRIVATE_REPO_ARCHITECTURE.md", "studio/MEDIA_LEARNING.md", "studio/MODELING_GUIDELINES.md",
           "studio/claude-ai-project-instructions.md",
           "studio/external-skills.json", "studio/handoffs/README.md",
           "studio/handoffs/_template.md"]
SKIP_NAMES = {"__pycache__", ".cache", "baseline.json"}


def git(cwd, *args, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()[:400]}")
    return r.stdout.strip()


def copy(src_rel, out):
    src, dst = ROOT / src_rel, out / src_rel
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns(*SKIP_NAMES))
    elif src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def write(out, rel, text):
    p = out / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def ownership(game, repo, research):
    src = json.loads((ROOT / "studio" / "ownership.json").read_text(encoding="utf-8"))
    lead = next((d for d, v in src["developers"].items() if v.get("role") in ("admin", "owner")), None)
    areas = [
        {"id": f"game-{game}-shared", "paths": [f"games/{game}/src/shared/**"], "lead": lead, "shared": True,
         "note": "Modules both server and client require: coordinate before changing"},
        {"id": f"game-{game}", "paths": [f"games/{game}/**", f"test-reports/{game}/**"], "lead": lead, "shared": False},
        {"id": "test-harness", "paths": ["dev/rbxtest/**", ".claude/commands/rbx-test.md"], "lead": lead, "shared": True},
        {"id": "infra", "paths": [".github/**", "dev/**", "setup/**", ".claude/**", "CLAUDE.md", "AGENTS.md", "rokit.toml",
                                  "selene.toml", "stylua.toml", ".gitignore", ".gitattributes", "studio/ownership.json"],
         "lead": lead, "shared": True},
        {"id": "studio-knowledge", "paths": ["studio/**", "learning/**", "reviews/**"], "lead": None, "shared": True},
        {"id": "repo-docs", "paths": ["README.md", "THIRD_PARTY.md"], "lead": lead, "shared": True},
    ]
    if research:
        areas.insert(5, {"id": "research", "paths": ["research/**"], "lead": None, "shared": True})
    return {"_doc": src["_doc"], "repo": repo, "_doc_developers": src.get("_doc_developers", ""), "developers": src["developers"], "areas": areas,
            "knowledge_paths": {"_doc": src["knowledge_paths"]["_doc"],
                                "include": ["learning/**/*.md"] + (["research/**/*.md", "research/**/*.png", "research/**/*.jpg",
                                                                    "research/**/*.webp", "research/**/*.json"] if research else []),
                                "exclude": src["knowledge_paths"]["exclude"]}}


def labels(own):
    base = [lab for lab in json.loads((ROOT / ".github" / "labels.json").read_text(encoding="utf-8")) if not lab["name"].startswith("area:")]
    for a in own["areas"]:
        base.append({"name": f"area:{a['id']}", "color": "006b75" if a.get("shared") else "0052cc",
                     "description": (("Shared: coordinate. " if a.get("shared") else "") + ", ".join(a["paths"][:3]))[:100]})
    return base


def ci_workflow():
    src = (ROOT / ".github" / "workflows" / "game-checks.yml").read_text(encoding="utf-8")
    luau = src.split('LUAU_VERSION: "')[1].split('"')[0]
    lint_install = src[src.index("      - name: Install pinned Luau tools"):src.index("      - name: No new lint")]
    return f'''name: CI

# Generated by dev/studio/new_game_repo.py. Studio checks, Lune offline tests, compile and lint for this game.
on:
  push:
  pull_request:

permissions:
  contents: read

jobs:
  studio:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python dev/studio/checks.py all
      - run: python dev/studio/checks.py secrets --all
      - run: python dev/rbxtest/test_rbxtest.py
      - run: python dev/studio/test_claim_race.py

  lune:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - env:
          GITHUB_TOKEN: ${{{{ github.token }}}}
        run: |
          ver=$(sed -n 's/^lune = "lune-org\\/lune@\\(.*\\)"/\\1/p' rokit.toml)
          python3 dev/studio/fetch_release.py lune-org/lune "v$ver" "*linux-x86_64.zip" "$HOME/lune" --unzip
          chmod +x "$HOME/lune/lune"
          status=0
          for t in games/*/tests/run.luau; do [ -e "$t" ] || continue; "$HOME/lune/lune" run "$t" || status=1; done
          exit $status

  compile:
    runs-on: ubuntu-latest
    env:
      LUAU_VERSION: "{luau}"
    steps:
      - uses: actions/checkout@v4
      - run: |
          curl -sSfL --retry 4 --retry-all-errors -o luau.zip "https://github.com/luau-lang/luau/releases/download/${{LUAU_VERSION}}/luau-ubuntu.zip"
          unzip -q luau.zip -d "$HOME/luau"
          status=0
          while IFS= read -r f; do "$HOME/luau/luau-compile" "$f" > /dev/null || {{ echo "::error file=$f::compile failed"; status=1; }}; done < <(find games dev -name '*.luau' -o -name '*.lua' | sort)
          exit $status

  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
{lint_install}      - run: python3 dev/lint/lint.py
'''


def plan(a, out, repo):
    return [f"temporary clone of {ROOT} -> git subtree split --prefix games/{a.game} (history of the game only)",
            f"new repo {out} (branch main) <- git subtree add --prefix games/{a.game} (same paths, full history)",
            f"copy test-reports/{a.game}/" + (" and research/Roblox Game Research/" if a.with_research else ""),
            "copy tooling: " + ", ".join(TOOLING[:9]) + ", .claude commands, studio docs",
            f"generate studio/ownership.json (repo {repo}), .github/labels.json, CODEOWNERS, PROJECT_STATE, DECISIONS, "
            "SKILLS.md, CLAUDE.md, AGENTS.md, README.md, THIRD_PARTY.md, .claude/settings.json, .github/workflows/ci.yml",
            "run python dev/studio/checks.py all inside the new repo",
            f"--publish: gh api -X POST orgs/{a.org}/repos name={a.name} private=true; git push -u origin main" if a.publish
            else "(no --publish: nothing is created on GitHub)"]


def build(a, out, repo):
    game_dir = ROOT / "games" / a.game
    if not (game_dir / "default.project.json").exists():
        raise SystemExit(f"games/{a.game} has no default.project.json")
    if out.exists():
        raise SystemExit(f"{out} already exists: choose a new --out (nothing is ever overwritten)")
    import os
    if not (os.environ.get("GIT_AUTHOR_NAME") or git(ROOT, "config", "user.name", check=False)):
        raise SystemExit("set your git identity first (git config --global user.name / user.email): commits use it")
    src_sha = git(ROOT, "rev-parse", "HEAD")
    with tempfile.TemporaryDirectory(prefix="game_export_") as tmp:
        exp = Path(tmp) / "src"
        git(ROOT.parent, "clone", "-q", "--no-local", str(ROOT), str(exp))
        git(exp, "checkout", "-q", src_sha)
        git(exp, "subtree", "split", "-q", f"--prefix=games/{a.game}", "-b", "export")
        out.mkdir(parents=True)
        git(out, "init", "-q", "-b", "main")
        git(out, "commit", "-q", "--allow-empty", "-m", f"Start private repository for {a.game}")
        git(out, "subtree", "add", "-q", f"--prefix=games/{a.game}", str(exp), "export", "-m",
            f"Import games/{a.game} with its history from {repo_src()}@{src_sha[:7]}")
        imported = git(out, "rev-list", "--count", "HEAD^2")  # the subtree side of the import merge
    if (ROOT / "test-reports" / a.game).exists():
        copy(f"test-reports/{a.game}", out)
    if a.with_research:
        copy("research/Roblox Game Research", out)
    for rel in TOOLING:
        copy(rel, out)
    today = datetime.date.today().isoformat()
    own = ownership(a.game, repo, a.with_research)
    write(out, "studio/ownership.json", json.dumps(own, indent=2) + "\n")
    write(out, ".github/labels.json", json.dumps(labels(own), indent=1) + "\n")
    lead = next((d for d, v in own["developers"].items() if v.get("role") in ("admin", "owner")), "owner")
    admins = " ".join(f"@{d}" for d, v in own["developers"].items() if v.get("role") in ("admin", "owner")) or "@owner"
    write(out, ".github/CODEOWNERS", "# Review routing for visibility only: either admin may change and merge these (v2 DECISIONS D-007).\n" +
          "".join(f"/{p:<22} {admins}\n" for p in [".github/", "dev/", "setup/", ".claude/", "CLAUDE.md", "AGENTS.md", "studio/ownership.json"]))
    write(out, ".github/workflows/ci.yml", ci_workflow())
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    hooks = settings["hooks"]
    if not a.with_research:
        hooks["SessionStart"][0]["hooks"] = [h for h in hooks["SessionStart"][0]["hooks"] if "research_index" not in h["command"]]
        hooks.pop("UserPromptSubmit", None)
    write(out, ".claude/settings.json", json.dumps(settings, indent=2) + "\n")
    write(out, "learning/Lessons Log.md", "---\ntitle: Lessons Log\ntags: [learning, log]\n---\n\n# Lessons Log\n\n"
          "Newest first. Same format and rules as the v2 repo (`learning/Learning Workflow.md` there).\n")
    write(out, "studio/PROJECT_STATE.md", f"---\ntitle: Project State\ntags: [studio, state]\n---\n\n# Project state: {a.game}\n\n"
          f"**Last updated:** {today} by new_game_repo.py (scaffold)\n\n| Item | State | Evidence |\n|---|---|---|\n"
          f"| Repository | `{repo}`, private (once published) | dev/studio/new_game_repo.py |\n"
          f"| Source | `games/{a.game}` with history from `{repo_src()}`@{git(ROOT, 'rev-parse', '--short', 'HEAD')} | git log |\n"
          "| Branch protection | Needs GitHub Team on private repos (admin decision; D-007 rules apply as written policy until then) | studio/PRIVATE_REPO_ARCHITECTURE.md |\n")
    write(out, "studio/DECISIONS.md", "---\ntitle: Decisions\ntags: [studio, decisions]\n---\n\n# Decisions\n\n"
          "Append-only, newest at the bottom (format as in the v2 repo).\n\n"
          f"## D-001: Commercial game in its own private repository\n- Date / by: {today}, {lead} (+ Claude)\n- Status: Accepted\n"
          "- Context: the knowledge vault repo is public; game code, designs and research must not be.\n"
          f"- Decision: `{repo}` holds the game, its tests, research and shared memory; the public v2 repo keeps the LihFolk "
          "vault and skills, installed as a plugin from each developer's v2 clone.\n"
          "- Consequences: tooling updates are copied from v2 by PR.\n- Evidence: studio/PRIVATE_REPO_ARCHITECTURE.md\n")
    write(out, "CLAUDE.md", f"# CLAUDE.md ({a.game}, private)\n\n"
          "Same studio rules as the v2 repo: read `studio/README.md` and `studio/WORKFLOW.md`. START with `/studio-start`, END "
          "with `/studio-end`; GitHub Issues are the task locks; never commit source to `main`, never force-push.\n\n"
          "- Roblox knowledge: the LihFolk vault lives in your v2 clone (`$env:V2_REPO`); follow its `AGENTS.md` "
          "(`python \"$V2_REPO/LihFolk Vault V2/_tools/vault.py\" \"<task>\"`). Skills come from the LihFolk plugin installed from that clone.\n"
          "- Quality gate: `python dev/studio/checks.py all` and `python dev/lint/lint.py` (new 0) before review; "
          "`/rbx-test <game>` for Studio suites; report only checks that ran.\n"
          "- This repository is private and commercial: never paste its code, designs or research into public issues, "
          "the public v2 repo, or anywhere outside it.\n")
    write(out, "AGENTS.md", "# AGENTS.md\n\nFollow `CLAUDE.md` and `studio/WORKFLOW.md`. Roblox knowledge: the LihFolk vault in the "
          "v2 clone (`V2_REPO`), searched per its `AGENTS.md`.\n")
    write(out, "README.md", f"# {a.game} (private)\n\nCommercial Roblox game. Rojo project: `games/{a.game}/default.project.json`. "
          "Setup: `setup/onboard.ps1`. Workflow: `studio/README.md`.\n\nAll rights reserved. Not for redistribution.\n")
    write(out, "THIRD_PARTY.md", "# Third-party material\n\n| Material | Licence | Credit / rule |\n|---|---|---|\n"
          "| LihFolk Vault V2 notes, plugin code and rig files (derived code, tooling) | CC BY 4.0 | Credit \"LihFolk Vault V2\" "
          "with a link to https://creativecommons.org/licenses/by/4.0/ |\n"
          "| LihFolk Asset Pack | Use in games; no redistribution | Upload to Roblox as private assets; never commit the pack |\n"
          "| rxz roblox-vfx skill (generated effects) | rxz free licence | Outputs are ours; keep its licence with any copied skill files |\n"
          "| Rojo, Rokit, Lune (MPL-2.0); Luau (MIT); selene, StyLua, luau-lsp | Tool licences | Downloaded, not redistributed |\n")
    git(out, "add", "-A")
    git(out, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", f"Add studio tooling from {repo_src()}@{src_sha[:7]}")
    py = sys.executable
    subprocess.run([py, "dev/studio/checks.py", "skills", "--write"], cwd=out, capture_output=True)
    git(out, "add", "-A")
    git(out, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "Generate skill registry")
    git(out, "config", "core.hooksPath", "dev/git-hooks")
    r = subprocess.run([py, "dev/studio/checks.py", "all"], cwd=out, capture_output=True, text=True)
    print(r.stdout.strip())
    print(f"built {out}: imported {imported} commits of games/{a.game} history; checks {'PASS' if r.returncode == 0 else 'FAIL'}")
    return r.returncode


def repo_src():
    return json.loads((ROOT / "studio" / "ownership.json").read_text(encoding="utf-8"))["repo"]


def publish(a, out, repo):
    if not (out / ".git").exists():
        raise SystemExit("--publish needs --build first (or an existing build in --out)")
    created = subprocess.run(["gh", "api", "-X", "POST", f"orgs/{a.org}/repos", "-f", f"name={a.name}", "-F", "private=true",
                              "-f", "description=Private commercial Roblox game (studio scaffold)", "--jq", ".full_name + \" private=\" + (.private|tostring)"],
                             capture_output=True, text=True)
    if created.returncode != 0:
        raise SystemExit(f"repo creation failed: {(created.stderr or created.stdout).strip()[:300]}")
    print(created.stdout.strip())
    if "private=true" not in created.stdout:
        raise SystemExit("GitHub did not report the new repository as private: stopping before any push")
    git(out, "remote", "add", "origin", f"https://github.com/{repo}.git")
    git(out, "push", "-u", "origin", "main")
    print(f"pushed main to {repo}. Next: enable Issues there, run STUDIO_REPO={repo} python dev/studio/studio.py labels, "
          "add djacheta (Write), decide GitHub Team for branch protection.")


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--game", required=True)
    ap.add_argument("--out")
    ap.add_argument("--org", default="Life-is-Roblox33")
    ap.add_argument("--name")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--publish", action="store_true")
    ap.add_argument("--with-research", action="store_true")
    a = ap.parse_args(argv)
    a.name = a.name or a.game
    out = Path(a.out or ROOT.parent / f"{a.name}-private").resolve()
    repo = f"{a.org}/{a.name}"
    for n, step in enumerate(plan(a, out, repo), 1):
        print(f"{n}. {step}")
    if not a.build and not a.publish:
        print("Dry run: nothing changed. Add --build to make the local repository.")
        return 0
    code = build(a, out, repo) if a.build else 0
    if a.publish:
        if code != 0:
            raise SystemExit("checks failed in the new repository: fix before publishing")
        publish(a, out, repo)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
