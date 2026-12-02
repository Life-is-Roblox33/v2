#!/usr/bin/env python3
"""Offline studio checks. Standard library only; no network, no GitHub. Exit 0 = OK, 1 = findings.

    python dev/studio/checks.py all                      # everything CI runs (docs, skills, ownership, pins, paths)
    python dev/studio/checks.py docs                     # studio/ docs: required files, links, PROJECT_STATE size, handoff names
    python dev/studio/checks.py skills [--write]         # studio/SKILLS.md is current (--write regenerates it)
    python dev/studio/checks.py ownership                # studio/ownership.json valid; every tracked file has an area
    python dev/studio/checks.py area <file>...           # which area owns these files
    python dev/studio/checks.py pins                     # tool versions agree across rokit.toml, setup/tool-pins.json, CI
    python dev/studio/checks.py personal-paths           # no personal absolute paths in shared scripts and docs
    python dev/studio/checks.py secrets [--staged | --range A..B | --all]
    python dev/studio/checks.py plugin-version --range BASE...HEAD    # skill/agent/command/hook changes bump the plugin version
    python dev/studio/checks.py large [--staged | --range A..B]        # place files, Blender backups, files over 20 MB
    python dev/studio/checks.py knowledge-only [--staged | --range A..B | <file>...]   # only notes paths (Obsidian sync)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
OWNERSHIP = STUDIO / "ownership.json"
REQUIRED_DOCS = ["README.md", "PROJECT_STATE.md", "DECISIONS.md", "OWNERSHIP.md", "WORKFLOW.md", "ONBOARDING.md",
                 "SKILLS.md", "ASSET_POLICY.md", "STUDIO_COLLAB.md", "OBSIDIAN_SYNC.md", "SECURITY.md",
                 "handoffs/README.md", "handoffs/_template.md"]
PROJECT_STATE_MAX_LINES = 150
HANDOFF_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]*-[a-z0-9][a-z0-9-]*\.md$")
HANDOFF_HEADINGS = ["## Task", "## Done", "## Verified", "## Not done / next", "## Watch out"]
SHARED_SCRIPT_GLOBS = ["setup/**", "dev/**", ".github/**", ".claude/**", "hooks/**", "studio/**", "CLAUDE.md",
                       "AGENTS.md", "games/**/*.json", "games/**/*.ps1", "games/**/*.bat", "games/**/*.sh"]


# --------------------------------------------------------------------------- helpers
def git(*args, check=True):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def tracked_files():
    return [f for f in git("ls-files", "-z").split("\0") if f]


_GLOB_CACHE = {}


def glob_re(pattern):
    """Gitignore-style glob -> regex: ** crosses folders, * and ? stay inside one."""
    if pattern not in _GLOB_CACHE:
        out, i = "", 0
        while i < len(pattern):
            if pattern.startswith("**/", i):
                out, i = out + "(?:.*/)?", i + 3
            elif pattern.startswith("**", i):
                out, i = out + ".*", i + 2
            elif pattern[i] == "*":
                out, i = out + "[^/]*", i + 1
            elif pattern[i] == "?":
                out, i = out + "[^/]", i + 1
            else:
                out, i = out + re.escape(pattern[i]), i + 1
        _GLOB_CACHE[pattern] = re.compile(out + r"\Z")
    return _GLOB_CACHE[pattern]


def matches(path, patterns):
    return any(glob_re(p).match(path) for p in patterns)


def load_ownership():
    return json.loads(OWNERSHIP.read_text(encoding="utf-8"))


def area_of(path, own=None):
    own = own or load_ownership()
    for a in own["areas"]:
        if matches(path, a["paths"]):
            return a
    return None


def is_knowledge(path, own=None):
    if any(part in ("..", ".", "") for part in path.replace("\\", "/").split("/")):
        return False  # git never stores such paths; refuse them anyway rather than trust the glob
    k = (own or load_ownership())["knowledge_paths"]
    return matches(path, k["include"]) and not matches(path, k["exclude"])


def changed_files(mode, arg=None):
    # --no-renames: a rename is reported as delete old + add new, so moving game code into a notes folder can't
    # pass as "notes only" (it deletes the code at its old path).
    if mode == "staged":
        out = git("diff", "--cached", "--name-only", "-z", "--no-renames", "--diff-filter=ACMRD")
    else:
        out = git("diff", "--name-only", "-z", "--no-renames", "--diff-filter=ACMRD", arg)
    return [f for f in out.split("\0") if f]


def frontmatter(text):
    m = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return {}
    out, key = {}, None
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if km:
            key, val = km.group(1), km.group(2).strip()
            out[key] = "" if val in (">", "|", ">-", "|-") else val.strip("'\"")
        elif key and line.startswith((" ", "\t")):
            out[key] = (out[key] + " " + line.strip()).strip()
    return out


# --------------------------------------------------------------------------- skills registry
def skills_markdown():
    rows = {"Studio workflow": [], "LihFolk plugin": [], "Roblox specialists": [], "rbx-* audits": []}
    workflow = {"agent-work-review", "session-learning", "game-research", "game-style-spec", "first-60-seconds-review",
                "council-method", "quality-score"}
    for sk in sorted((ROOT / "skills").glob("*/SKILL.md")):
        fm = frontmatter(sk.read_text(encoding="utf-8"))
        name = fm.get("name") or sk.parent.name
        desc = re.sub(r"\s+", " ", fm.get("description", "")).strip()
        desc = desc if len(desc) <= 140 else desc[:137].rstrip() + "..."
        group = ("Studio workflow" if name in workflow else "LihFolk plugin" if name.startswith("lihfolk")
                 else "rbx-* audits" if name.startswith("rbx-") else "Roblox specialists")
        rows[group].append(f"| `{name}` | {desc.replace('|', '/')} |")
    L = ["---", "title: Shared Skill Registry", "tags: [studio, skills, index]", "---", "", "# Shared skill registry", "",
         "Generated by `python dev/studio/checks.py skills --write` from each `skills/*/SKILL.md`. **Do not edit by hand.** "
         "CI fails when it is out of date. The skills load in Claude Code through the LihFolk plugin installed from this "
         "repo (see [ONBOARDING](ONBOARDING.md)).", ""]
    total = sum(len(v) for v in rows.values())
    L.append(f"{total} skills in `skills/`.")
    for group, r in rows.items():
        L += ["", f"## {group} ({len(r)})", "", "| Skill | What it is for |", "|---|---|"] + r
    L += ["", "## Commands", "", "| Command | File |", "|---|---|"]
    for c in sorted((ROOT / "commands").glob("*.md")):
        L.append(f"| `/lihfolk:{c.stem}` | `commands/{c.name}` |")
    for c in sorted((ROOT / ".claude" / "commands").glob("*.md")):
        L.append(f"| `/{c.stem}` (project) | `.claude/commands/{c.name}` |")
    L += ["", "## Agents", "", "| Agent | File |", "|---|---|"]
    for a in sorted((ROOT / "agents").glob("*.md")):
        L.append(f"| `{a.stem}` | `agents/{a.name}` |")
    ext = json.loads((STUDIO / "external-skills.json").read_text(encoding="utf-8"))["skills"]
    L += ["", "## External skills (installed per machine, not in git)", "", "| Skill | Source | Licence | Used by |", "|---|---|---|---|"]
    for e in ext:
        L.append(f"| `{e['name']}` | {e['source']} | {e['license']} | {', '.join(e['used_by'])} |")
    L += ["", "Adding a skill: put it in `skills/<name>/SKILL.md` on a task branch, run `python dev/studio/checks.py skills --write`, "
          "and say in the PR which sessions should use it. Third-party skills keep their licence file and go in "
          "`studio/external-skills.json` instead of being copied into git.", ""]
    return "\n".join(L)


def cmd_skills(argv):
    target = STUDIO / "SKILLS.md"
    text = skills_markdown()
    if "--write" in argv:
        target.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {target.relative_to(ROOT).as_posix()}")
        return []
    if not target.exists() or target.read_text(encoding="utf-8").replace("\r\n", "\n") != text:
        return ["studio/SKILLS.md is out of date: run `python dev/studio/checks.py skills --write`"]
    return []


# --------------------------------------------------------------------------- docs
MD_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
WIKI = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")


def doc_files():
    files = [p for p in STUDIO.rglob("*.md")]
    files += [ROOT / "CLAUDE.md", ROOT / "AGENTS.md"]
    return [f for f in files if f.exists()]


def cmd_docs(argv):
    problems = []
    for d in REQUIRED_DOCS:
        if not (STUDIO / d).exists():
            problems.append(f"missing studio/{d}")
    basenames = {Path(f).stem.lower() for f in tracked_files() if f.endswith(".md")}
    basenames |= {p.stem.lower() for p in STUDIO.rglob("*.md")}
    for f in doc_files():
        text = f.read_text(encoding="utf-8")
        text_nocode = re.sub(r"```.*?```", "", text, flags=re.S)
        text_nocode = re.sub(r"`[^`\n]*`", "", text_nocode)
        relf = f.relative_to(ROOT).as_posix()
        for target in MD_LINK.findall(text_nocode):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            path = target.split("#", 1)[0]
            from urllib.parse import unquote
            if path and not (f.parent / unquote(path)).exists():
                problems.append(f"{relf}: broken link ({target})")
        for w in WIKI.findall(text_nocode):
            if Path(w.strip()).stem.lower() not in basenames:
                problems.append(f"{relf}: wikilink to a missing note [[{w}]]")
    ps = STUDIO / "PROJECT_STATE.md"
    if ps.exists():
        lines = ps.read_text(encoding="utf-8").splitlines()
        if len(lines) > PROJECT_STATE_MAX_LINES:
            problems.append(f"studio/PROJECT_STATE.md has {len(lines)} lines (max {PROJECT_STATE_MAX_LINES}): "
                            "move detail into DECISIONS, handoffs or game docs")
        if not any(re.match(r"^\*\*Last updated:\*\* \d{4}-\d{2}-\d{2}", ln) for ln in lines):
            problems.append("studio/PROJECT_STATE.md needs a '**Last updated:** YYYY-MM-DD ...' line")
    for h in (STUDIO / "handoffs").glob("*.md"):
        if h.name in ("README.md", "_template.md"):
            continue
        if not HANDOFF_NAME.match(h.name):
            problems.append(f"studio/handoffs/{h.name}: name must be YYYY-MM-DD-<github-login>-<task-or-topic>.md (lowercase)")
        text = h.read_text(encoding="utf-8")
        for head in HANDOFF_HEADINGS:
            if head not in text:
                problems.append(f"studio/handoffs/{h.name}: missing heading '{head}'")
    return problems


# --------------------------------------------------------------------------- ownership
def cmd_ownership(argv):
    problems = []
    try:
        own = load_ownership()
    except (OSError, ValueError) as e:
        return [f"studio/ownership.json unreadable: {e}"]
    devs = set(own.get("developers", {}))
    ids = set()
    files = tracked_files() + [p.relative_to(ROOT).as_posix() for p in STUDIO.rglob("*") if p.is_file()]
    for a in own.get("areas", []):
        if a["id"] in ids:
            problems.append(f"ownership: duplicate area id {a['id']}")
        ids.add(a["id"])
        if not re.match(r"^[a-z0-9-]+$", a["id"]):
            problems.append(f"ownership: area id '{a['id']}' must be lowercase letters, digits and dashes (it becomes a label)")
        if a.get("lead") and a["lead"] not in devs:
            problems.append(f"ownership: area {a['id']} lead '{a['lead']}' is not in developers")
        if not any(matches(f, a["paths"]) for f in files):
            problems.append(f"ownership: area {a['id']} matches no file (stale paths?)")
    unmapped = sorted({f for f in files if area_of(f, own) is None})
    for f in unmapped[:20]:
        problems.append(f"ownership: no area owns {f}")
    if len(unmapped) > 20:
        problems.append(f"ownership: ... and {len(unmapped) - 20} more unowned files")
    labels = json.loads((ROOT / ".github" / "labels.json").read_text(encoding="utf-8"))
    names = {lab["name"] for lab in labels}
    for a in own.get("areas", []):
        if f"area:{a['id']}" not in names:
            problems.append(f".github/labels.json lacks label area:{a['id']} (run checks.py ownership after adding areas)")
    return problems


def cmd_area(argv):
    own = load_ownership()
    for f in argv:
        a = area_of(f.replace("\\", "/"), own)
        print(f"{f}\t{a['id'] if a else '(none)'}\t{'shared' if a and a.get('shared') else ''}")
    return []


# --------------------------------------------------------------------------- tool pins
def cmd_pins(argv):
    problems = []
    pins = json.loads((ROOT / "setup" / "tool-pins.json").read_text(encoding="utf-8"))
    rokit = (ROOT / "rokit.toml").read_text(encoding="utf-8")
    for name in pins.get("rokit_tools", []):
        if not re.search(rf"^{re.escape(name)}\s*=", rokit, re.M):
            problems.append(f"rokit.toml has no '{name}' entry but setup/tool-pins.json expects one")
    luau = pins["luau"]["version"]
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        for v in re.findall(r'LUAU_VERSION:\s*"([^"]+)"', wf.read_text(encoding="utf-8")):
            if v != luau:
                problems.append(f"{wf.name} pins Luau {v} but setup/tool-pins.json pins {luau}")
    for tool, ver in re.findall(r'^([\w-]+)\s*=\s*"[^"@]+@([^"]+)"', rokit, re.M):
        for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
            text = wf.read_text(encoding="utf-8")
            for m in re.findall(rf"releases/download/v?([\d.]+)/{re.escape(tool)}-", text):
                if m != ver.lstrip("v"):
                    problems.append(f"{wf.name} downloads {tool} {m} but rokit.toml pins {ver}")
    return problems


# --------------------------------------------------------------------------- personal paths
PERSONAL = re.compile(r"(?i)(?:[a-z]:[\\/]+users[\\/]+(?!public\b|default\b|me\b|you\b|<|%|\$|\{)[\w.-]+"
                      r"|/home/(?!user\b|runner\b|<|\$)[a-z][\w.-]+/|/Users/(?!<|\$|me\b)[A-Za-z][\w.-]+/)")


def cmd_personal_paths(argv):
    problems = []
    for f in tracked_files() + [p.relative_to(ROOT).as_posix() for p in STUDIO.rglob("*") if p.is_file()]:
        if not matches(f, SHARED_SCRIPT_GLOBS) or not (ROOT / f).is_file():
            continue
        try:
            text = (ROOT / f).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if PERSONAL.search(line) and "personal-path: allow" not in line:
                problems.append(f"{f}:{n}: personal absolute path ({PERSONAL.search(line).group(0)}): use $env:USERPROFILE, %LOCALAPPDATA%, $PSScriptRoot or a repo-relative path")
    return sorted(set(problems))


# --------------------------------------------------------------------------- secrets
SECRET_PATTERNS = [
    ("Roblox .ROBLOSECURITY cookie", re.compile(r"_\|WARNING:-DO-NOT-SHARE-THIS")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("OpenAI-style API key", re.compile(r"\bsk-(?!ant-)(?:proj-)?[A-Za-z0-9_-]{32,}")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("Discord webhook", re.compile(r"discord(?:app)?\.com/api/webhooks/\d+/[\w-]{20,}")),
    ("Private key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----")),
    ("Hard-coded credential", re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password|passwd|cookie)\b[\"']?\s*[:=]\s*[\"']"
                                         r"(?!REPLACE|change-me|your|<|\$|%|\{|x{4}|\*{4})[A-Za-z0-9+/_=.-]{24,}[\"']")),
]
SECRET_FILES = [".env", ".env.*", "**/.env", "**/.env.*", "*.pem", "**/*.pem", "*.pfx", "**/*.pfx", "*.p12", "**/*.p12",
                "**/id_rsa*", "**/id_ed25519*", "id_rsa*", "id_ed25519*", "**/credentials.json", "credentials.json",
                ".claude/settings.local.json", "**/.ROBLOSECURITY*", "**/*.rbxcookie"]
SECRET_FILE_OK = ["**/.env.example", ".env.example", "**/*.env.example"]
ALLOW_MARK = "secret-scan: allow"


def scan_text(name, lines):
    found = []
    for n, line in lines:
        if ALLOW_MARK in line:
            continue
        for label, rx in SECRET_PATTERNS:
            if rx.search(line):
                found.append(f"{name}:{n}: possible {label}")
    return found


def added_lines(diff_args):
    out = git("diff", "-U0", "--no-color", "--no-ext-diff", *diff_args)
    cur, n, res = None, 0, {}
    for line in out.splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            n = int(m.group(1)) if m else 0
        elif line.startswith("+") and cur:
            res.setdefault(cur, []).append((n, line[1:]))
            n += 1
    return res


def cmd_secrets(argv):
    problems = []
    if "--staged" in argv:
        files, per_file = changed_files("staged"), added_lines(["--cached"])
    elif "--range" in argv:
        rng = argv[argv.index("--range") + 1]
        files, per_file = changed_files("range", rng), added_lines([rng])
    else:
        files = tracked_files()
        per_file = {}
        for f in files:
            p = ROOT / f
            if p.is_file() and p.stat().st_size < 2_000_000:
                try:
                    per_file[f] = list(enumerate(p.read_text(encoding="utf-8").splitlines(), 1))
                except (UnicodeDecodeError, OSError):
                    pass
    for f in files:
        if matches(f, SECRET_FILES) and not matches(f, SECRET_FILE_OK) and (ROOT / f).exists():
            problems.append(f"{f}: file type that holds credentials must never be committed")
    for f, lines in per_file.items():
        problems += scan_text(f, lines)
    return problems


# --------------------------------------------------------------------------- large files and place files
MAX_BYTES = 20 * 1024 * 1024  # studio/ASSET_POLICY.md
MAX_BYTES_RESEARCH_MEDIA = 95 * 1024 * 1024  # research media: the research tool moves bigger files to git-ignored _large/
NEVER_COMMIT = ["**/*.rbxl", "**/*.rbxlx", "*.rbxl", "*.rbxlx", "**/*.rbxl.lock", "**/*.rbxlx.lock", "**/*.blend1",
                "**/*.blend@", "**/*.exe", "*.exe", "**/*.dll"]


def cmd_large(argv):
    files = changed_files("staged") if "--staged" in argv else (
        changed_files("range", argv[argv.index("--range") + 1]) if "--range" in argv else tracked_files())
    problems = []
    for f in files:
        p = ROOT / f
        if not p.is_file():
            continue
        if matches(f, NEVER_COMMIT):
            problems.append(f"{f}: place files, Blender backups and executables stay out of git (studio/ASSET_POLICY.md)")
            continue
        limit = MAX_BYTES_RESEARCH_MEDIA if matches(f, ["research/**/Media/**"]) else MAX_BYTES
        size = p.stat().st_size
        if size > limit:
            problems.append(f"{f}: {size // (1 << 20)} MB is over the {limit // (1 << 20)} MB limit: store it outside git "
                            "and link it (studio/ASSET_POLICY.md)")
    return problems


# --------------------------------------------------------------------------- private paths
# The private studio-intel clone is linked into this (PUBLIC) repo as `studio-intel/` (a git-ignored junction or
# symlink) so Obsidian shows one graph. `git add -f` would still stage it: as a gitlink (leaking a private commit id
# and the link) or, through some tools, as files. Nothing under it may ever be committed, on any branch.
PRIVATE_PREFIXES = ("studio-intel/", "studio-intel")


def cmd_private_paths(argv):
    files = changed_files("staged") if "--staged" in argv else (
        changed_files("range", argv[argv.index("--range") + 1]) if "--range" in argv else tracked_files())
    return [f"{f}: private studio-intel content can never enter the public repo (git rm --cached it; "
            "studio/MEDIA_LEARNING.md)" for f in files
            if f == "studio-intel" or f.startswith(PRIVATE_PREFIXES[0])]


# --------------------------------------------------------------------------- plugin version
PLUGIN_PATHS =["skills/**", "agents/**", "commands/**", "hooks/**", ".claude-plugin/marketplace.json"]


def plugin_version_at(ref):
    out = subprocess.run(["git", "show", f"{ref}:.claude-plugin/plugin.json"], cwd=ROOT, capture_output=True, text=True)
    return json.loads(out.stdout).get("version") if out.returncode == 0 else None


def cmd_plugin_version(argv):
    """Installed plugins are cached per version: a skill change without a version bump never reaches the other
    developer's Claude (`claude plugin update` says 'already at the latest version')."""
    if "--range" not in argv:
        return ["usage: checks.py plugin-version --range BASE...HEAD"]
    rng = argv[argv.index("--range") + 1]
    base, head = re.split(r"\.\.\.?", rng, maxsplit=1)
    base = git("merge-base", base, head).strip() if "..." in rng else base
    touched = [f for f in changed_files("range", f"{base}..{head}") if matches(f, PLUGIN_PATHS)]
    if touched and plugin_version_at(base) == plugin_version_at(head):
        return [f"plugin files changed ({', '.join(touched[:3])}{'...' if len(touched) > 3 else ''}) but .claude-plugin/plugin.json "
                f"version is still {plugin_version_at(head)}: bump it, or the other developer's installed plugin never updates"]
    return []


# --------------------------------------------------------------------------- knowledge-only
def cmd_knowledge_only(argv):
    if "--staged" in argv:
        files = changed_files("staged")
    elif "--range" in argv:
        files = changed_files("range", argv[argv.index("--range") + 1])
    else:
        files = [a.replace("\\", "/") for a in argv]
    own = load_ownership()
    return [f"{f}: not a knowledge path (source code and config go through a task branch and PR)"
            for f in files if not is_knowledge(f, own)]


# --------------------------------------------------------------------------- main
COMMANDS = {"docs": cmd_docs, "skills": cmd_skills, "ownership": cmd_ownership, "area": cmd_area, "pins": cmd_pins,
            "personal-paths": cmd_personal_paths, "secrets": cmd_secrets, "large": cmd_large, "plugin-version": cmd_plugin_version, "knowledge-only": cmd_knowledge_only,
            "private-paths": cmd_private_paths}
ALL = ["docs", "skills", "ownership", "pins", "personal-paths", "large", "private-paths"]


def main(argv):
    if not argv or argv[0] not in COMMANDS and argv[0] != "all":
        print(__doc__)
        return 2
    names = ALL if argv[0] == "all" else [argv[0]]
    total = 0
    for name in names:
        problems = COMMANDS[name](argv[1:])
        for p in problems:
            print(f"{name}: {p}")
        if name not in ("area",) and not (name == "skills" and "--write" in argv):
            print(f"[{'FAIL' if problems else 'ok'}] {name}" + (f" ({len(problems)})" if problems else ""))
        total += len(problems)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
