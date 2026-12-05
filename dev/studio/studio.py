#!/usr/bin/env python3
"""Studio session and task workflow on GitHub Issues. Standard library + the GitHub CLI (`gh`).

    python dev/studio/studio.py start [--no-fetch]        # START checklist: identity, local changes, fetch, tasks, conflicts
    python dev/studio/studio.py tasks [--all]             # open tasks: ready, in progress (who, areas), blocked, review
    python dev/studio/studio.py claim <issue>             # assign yourself, mark in progress, create/switch the task branch
    python dev/studio/studio.py release <issue> [--for <login>]   # give a task back (owner: release an abandoned one)
    python dev/studio/studio.py branch <issue>            # create/switch task/<issue>-<slug> from origin/main (clean tree only)
    python dev/studio/studio.py conflicts [<file>...]     # your changes vs other developers' active tasks and open PRs
    python dev/studio/studio.py status <issue> <ready|in-progress|blocked|review|done> [--note "..."]
    python dev/studio/studio.py new "<title>" --area <id>[,<id>] [--priority P2] [--type task] [--body-file f]
    python dev/studio/studio.py handoff [<issue>] [--topic slug]   # write studio/handoffs/<date>-<you>-<task>.md skeleton
    python dev/studio/studio.py end                       # END checklist: validation, secrets, handoff, status, push hints
    python dev/studio/studio.py skills-update             # update the installed LihFolk plugin if this clone is newer
    python dev/studio/studio.py drill setup               # create the two-developer integration drill issues
    python dev/studio/studio.py labels                    # create/update repo labels from .github/labels.json (owner)
    python dev/studio/studio.py hook-session              # tiny offline status for the Claude Code SessionStart hook

GitHub is the shared, real-time source of truth: an issue's assignee + status label is the lock, never a local file.
Uses only REST calls through `gh api`, so it works on both developers' PCs and in cloud sessions.
"""
import datetime
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks  # noqa: E402

STATUSES = ["ready", "in-progress", "blocked", "review", "done"]
BRANCH_RE = re.compile(r"^task/(\d+)-")


# --------------------------------------------------------------------------- plumbing
def run(cmd, check=True, input=None):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", input=input)
    if check and r.returncode != 0:
        raise SystemExit(f"error: {' '.join(cmd[:4])}...: {(r.stderr or r.stdout).strip()[:500]}")
    return r


def git(*args, check=True):
    return run(["git", *args], check=check).stdout.strip()


def repo():
    return os.environ.get("STUDIO_REPO") or checks.load_ownership()["repo"]


def gh(path, method="GET", fields=None, check=True):
    cmd = ["gh", "api", "-X", method, "-H", "Accept: application/vnd.github+json", path]
    data = None
    if fields is not None:
        cmd += ["--input", "-"]
        data = json.dumps(fields)
    r = run(cmd, check=False, input=data)
    if r.returncode != 0:
        if check:
            raise SystemExit(f"error: GitHub API {method} {path}: {(r.stderr or r.stdout).strip()[:400]}")
        return None
    return json.loads(r.stdout) if r.stdout.strip() else {}


def gh_pages(path):
    out, page = [], 1
    while True:
        sep = "&" if "?" in path else "?"
        batch = gh(f"{path}{sep}per_page=100&page={page}")
        out += batch
        if len(batch) < 100:
            return out
        page += 1


def me():
    login = os.environ.get("STUDIO_DEVELOPER")
    if login:
        return login
    r = run(["gh", "api", "user", "--jq", ".login"], check=False)
    if r.returncode != 0 or not r.stdout.strip():
        raise SystemExit("error: GitHub CLI is not signed in. Run: gh auth login   (each developer uses their own account)")
    return r.stdout.strip()


def slugify(text, n=40):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:n].rstrip("-") or "task"


def labels_of(issue):
    return [lab["name"] for lab in issue.get("labels", [])]


def status_of(issue):
    if issue.get("state") == "closed":
        return "done"
    for s in STATUSES:
        if f"status:{s}" in labels_of(issue):
            return s
    return "ready" if not issue.get("assignees") else "in-progress"


def areas_of(issue):
    return [lab[5:] for lab in labels_of(issue) if lab.startswith("area:")]


def section(body, heading):
    """Text under a '### heading' of an issue form body."""
    m = re.search(rf"^###\s+{re.escape(heading)}\s*\n(.*?)(?=^###\s|\Z)", body or "", re.M | re.S)
    v = m.group(1).strip() if m else ""
    return "" if v in ("_No response_", "None") else v


def dependencies(issue):
    deps = section(issue.get("body", ""), "Dependencies")
    return sorted({int(n) for n in re.findall(r"#(\d+)", deps)})


def open_issues():
    return [i for i in gh_pages(f"repos/{repo()}/issues?state=open") if "pull_request" not in i]


def open_prs():
    return gh_pages(f"repos/{repo()}/pulls?state=open")


def pr_files(n):
    return [f["filename"] for f in gh_pages(f"repos/{repo()}/pulls/{n}/files")]


def current_branch():
    return git("symbolic-ref", "--short", "-q", "HEAD", check=False) or "(detached)"


def dirty():
    # Not git(): it strips the output, and porcelain lines start with a significant space (" M path").
    out = run(["git", "status", "--porcelain"]).stdout
    return [ln for ln in out.splitlines() if ln.strip()]


def porcelain_path(line):
    return line[3:].split(" -> ")[-1].strip('"')


def my_changed_files():
    base = git("merge-base", "origin/main", "HEAD", check=False)
    files = set()
    if base:
        files |= set(git("diff", "--name-only", base, "HEAD").splitlines())
    files |= {porcelain_path(ln) for ln in dirty()}
    return sorted(f for f in files if f)


# --------------------------------------------------------------------------- conflicts
def conflict_report(my_login, my_files=None, my_issue=None):
    """Areas I touch (files and/or my issue's area labels) vs other developers' active issues and open PRs."""
    own = checks.load_ownership()
    shared = {a["id"] for a in own["areas"] if a.get("shared")}
    mine = {}
    for f in my_files or []:
        a = checks.area_of(f, own)
        mine.setdefault(a["id"] if a else "(none)", []).append(f)
    for a in areas_of(my_issue or {}):
        mine.setdefault(a, [])
    hits = []
    for i in open_issues():
        who = [a["login"] for a in i.get("assignees", [])]
        if not who or my_login in who or status_of(i) not in ("in-progress", "review", "blocked"):
            continue
        for a in set(areas_of(i)) & set(mine):
            hits.append((a, f"#{i['number']} {i['title']} ({', '.join(who)}, {status_of(i)})"))
    issues_by_n = {i["number"]: i for i in open_issues()}
    pr_branches = set()
    for p in open_prs():
        pr_branches.add(p["head"]["ref"])
        if p["user"]["login"] == my_login:
            continue
        files = pr_files(p["number"])
        overlap = sorted(set(files) & set(my_files or []))
        p_areas = {(checks.area_of(f, own) or {"id": "(none)"})["id"] for f in files}
        for a in p_areas & set(mine):
            extra = f"; same files: {', '.join(overlap[:5])}" if overlap else ""
            hits.append((a, f"PR #{p['number']} {p['title']} ({p['user']['login']}){extra}"))
    # Pushed task branches without a PR yet (after the last fetch): work in progress that issues don't show.
    for ref in git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/task/", check=False).splitlines():
        branch = ref[len("origin/"):]
        m = BRANCH_RE.match(branch)
        if not m or branch in pr_branches or branch == current_branch():
            continue
        issue = issues_by_n.get(int(m.group(1)))
        who = [a["login"] for a in (issue or {}).get("assignees", [])]
        if my_login in who:
            continue
        files = [f for f in git("diff", "--name-only", f"origin/main...{ref}", check=False).splitlines() if f]
        overlap = sorted(set(files) & set(my_files or []))
        b_areas = {(checks.area_of(f, own) or {"id": "(none)"})["id"] for f in files}
        for a in b_areas & set(mine):
            extra = f"; same files: {', '.join(overlap[:5])}" if overlap else ""
            hits.append((a, f"branch {branch} ({', '.join(who) or 'owner unknown'}, pushed, no PR yet){extra}"))
    return mine, hits, shared


def print_conflicts(mine, hits, shared):
    if not hits:
        print("  no overlap with other developers' active work")
        return False
    for a, what in hits:
        tag = "SHARED area: agree on the change first" if a in shared else "same area: coordinate"
        print(f"  ! {a}: {what}  [{tag}]")
    return True


def plugin_status(update=True, quiet=False):
    """Skills come from the LihFolk plugin, cached per version. When this clone has a newer version and the
    plugin was installed from this clone, update it (routine, reversible: the old version stays in the cache)."""
    import shutil
    say = (lambda *a: None) if quiet else print
    want = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version")
    exe = shutil.which("claude")
    if not exe:
        say(f"   Skills: claude not on PATH here; plugin version in repo {want}")
        return "no-claude"
    try:
        r = subprocess.run([exe, "plugin", "list", "--json"], capture_output=True, text=True, timeout=60)
        mine = next((p for p in json.loads(r.stdout) if p.get("id", "").startswith("lihfolk@")), None)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        say("   Skills: couldn't read `claude plugin list --json`")
        return "unknown"
    if not mine:
        say(f"   ! Skills: LihFolk plugin not installed. claude plugin marketplace add \"{ROOT}\"; claude plugin install lihfolk@lihfolk")
        return "missing"
    if mine.get("version") == want:
        say(f"   Skills: LihFolk plugin {want} (current)")
        return "current"
    src = mine.get("readFromFolder") or ""
    from_here = src and Path(src).resolve() == ROOT.resolve()
    if not (update and from_here):
        say(f"   ! Skills: installed plugin {mine.get('version')}, repo has {want}" +
            ("" if from_here else f" (installed from {src or 'another marketplace'}, not this clone)") +
            ". Run: python dev/studio/studio.py skills-update")
        return "behind"
    market = mine["id"].split("@", 1)[1]
    for cmd in ([exe, "plugin", "marketplace", "update", market], [exe, "plugin", "update", mine["id"]]):
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if out.returncode != 0:
            say(f"   ! Skills: `{' '.join(cmd[1:])}` failed: {(out.stderr or out.stdout).strip()[:200]}")
            return "failed"
    say(f"   Skills: updated LihFolk plugin {mine.get('version')} -> {want}. Restart Claude Code to load the new skills.")
    return "updated"


def cmd_skills_update(argv):
    state = plugin_status(update=True, quiet="--quiet" in argv)
    return 0 if state in ("current", "updated", "no-claude") else 1


# --------------------------------------------------------------------------- commands
def cmd_start(argv):
    print("== START ==")
    login = me()
    name, email = git("config", "user.name", check=False), git("config", "user.email", check=False)
    devs = load_developers()
    print(f"1. Developer: {login} ({devs.get(login, {}).get('role', 'NOT IN studio/ownership.json')}); git author: {name or '?'} <{email or '?'}>")
    if not name or not email:
        print("   ! set your own git identity: git config --global user.name ...; git config --global user.email ...")
    remote = git("remote", "get-url", "origin", check=False)
    ok_remote = repo().lower() in remote.lower()
    print(f"   Repository: {remote}" + ("" if ok_remote else f"   ! expected {repo()} (old name? git remote set-url origin https://github.com/{repo()}.git)"))
    d = dirty()
    print(f"2. Branch: {current_branch()}; local changes: {len(d)}")
    for ln in d[:10]:
        print(f"     {ln}")
    if "--no-fetch" not in argv:
        r = run(["git", "fetch", "origin", "--prune"], check=False)
        print("3. Fetched origin" + ("" if r.returncode == 0 else f": FAILED ({r.stderr.strip()[:200]})"))
    else:
        print("3. Fetch skipped (--no-fetch)")
    behind = git("rev-list", "--count", "HEAD..origin/main", check=False) or "?"
    print(f"   origin/main is {behind} commit(s) ahead of your branch" + ("; merge it before you integrate: git merge origin/main" if behind not in ("0", "?") else ""))
    state = ROOT / "studio" / "PROJECT_STATE.md"
    last = next((ln for ln in state.read_text(encoding="utf-8").splitlines() if ln.startswith("**Last updated:**")), "?") if state.exists() else "missing"
    print(f"4. Read: studio/PROJECT_STATE.md ({last.replace('**', '')}), CLAUDE.md, the task's area docs")
    hand = sorted((ROOT / "studio" / "handoffs").glob("2*.md"))[-3:]
    for h in hand:
        print(f"     recent handoff: studio/handoffs/{h.name}")
    plugin_status()
    print("5. Tasks:")
    issues = open_issues()
    mine = [i for i in issues if login in [a["login"] for a in i.get("assignees", [])]]
    for i in mine:
        print(f"     mine  #{i['number']} [{status_of(i)}] {i['title']}  areas: {', '.join(areas_of(i)) or '-'}")
    others = [i for i in issues if i.get("assignees") and i not in mine and status_of(i) in ("in-progress", "review", "blocked")]
    for i in others:
        who = ", ".join(a["login"] for a in i["assignees"])
        print(f"     {who:>6} #{i['number']} [{status_of(i)}] {i['title']}  areas: {', '.join(areas_of(i)) or '-'}")
    ready = [i for i in issues if status_of(i) == "ready" and not i.get("assignees")]
    print(f"     {len(ready)} ready to claim" + (": " + ", ".join(f"#{i['number']}" for i in ready[:10]) if ready else ""))
    print("6. Conflicts:")
    m = BRANCH_RE.match(current_branch())
    my_issue = next((i for i in issues if m and i["number"] == int(m.group(1))), None)
    print_conflicts(*conflict_report(login, my_changed_files(), my_issue))
    print("7. Branch: " + (f"on task branch for #{m.group(1)}" if m else
          "not on a task branch: claim one with  python dev/studio/studio.py claim <issue>  (or create: studio.py new ...)"))
    return 0


def cmd_tasks(argv):
    issues = gh_pages(f"repos/{repo()}/issues?state={'all' if '--all' in argv else 'open'}")
    issues = [i for i in issues if "pull_request" not in i]
    order = {s: n for n, s in enumerate(["in-progress", "review", "blocked", "ready", "done"])}
    for i in sorted(issues, key=lambda i: (order[status_of(i)], i["number"])):
        prio = next((lab[9:] for lab in labels_of(i) if lab.startswith("priority:")), "--")
        who = ",".join(a["login"] for a in i.get("assignees", [])) or "-"
        deps = dependencies(i)
        print(f"#{i['number']:<4} {status_of(i):<11} {prio:<3} {who:<14} {i['title'][:60]:<60} "
              f"{','.join(areas_of(i)) or '-'}" + (f"  deps: {','.join('#' + str(d) for d in deps)}" if deps else ""))
    return 0


def set_status(n, status, note=None, issue=None):
    issue = issue or gh(f"repos/{repo()}/issues/{n}")
    keep = [lab for lab in labels_of(issue) if not lab.startswith("status:")]
    if status != "done":
        keep.append(f"status:{status}")
    gh(f"repos/{repo()}/issues/{n}/labels", "PUT", {"labels": keep})
    if status == "done" and issue["state"] != "closed":
        gh(f"repos/{repo()}/issues/{n}", "PATCH", {"state": "closed", "state_reason": "completed"})
    if note:
        gh(f"repos/{repo()}/issues/{n}/comments", "POST", {"body": note + "\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_"})


def task_branch(issue):
    return f"task/{issue['number']}-{slugify(issue['title'])}"


def cmd_branch(argv, issue=None):
    n = int(argv[0].lstrip("#"))
    issue = issue or gh(f"repos/{repo()}/issues/{n}")
    name = task_branch(issue)
    existing = [b for b in git("branch", "--list", f"task/{n}-*", "--format=%(refname:short)").splitlines() if b]
    remote = [b.strip() for b in git("branch", "-r", "--list", f"origin/task/{n}-*", "--format=%(refname:short)").splitlines() if b]
    if current_branch() in existing:
        print(f"already on {current_branch()}")
        return 0
    if dirty():
        raise SystemExit("error: you have uncommitted changes. Commit them to their own task branch or `git stash` them first; "
                         "nothing was switched (never carry someone's work onto another branch by accident).")
    run(["git", "fetch", "origin", "--prune"], check=False)
    if existing:
        git("switch", existing[0])
        print(f"switched to {existing[0]}")
    elif remote:
        local = remote[0][len("origin/"):]
        git("switch", "-c", local, "--track", remote[0])
        print(f"switched to {local} (tracking {remote[0]})")
    else:
        git("switch", "-c", name, "origin/main")
        print(f"created {name} from origin/main")
    return 0


CONFIRM_DELAY_S = float(os.environ.get("STUDIO_CLAIM_CONFIRM_S", "4"))
CLAIM_RE = re.compile(r"<!-- studio-(claim|release):([A-Za-z0-9-]+) -->")


ADMIN_ROLES = ("admin", "owner")  # D-007: both developers are equal admins; "owner" kept for older ownership maps


def load_developers():
    return checks.load_ownership()["developers"]


def claim_holder(n):
    """Who holds issue n according to its comment stream. Comments are ordered by id (GitHub ids only grow), so
    every developer computes the same answer. Only studio developers count, and only for themselves (an admin may
    also release for someone): anyone can comment on a public repo, so markers alone prove nothing."""
    devs = load_developers()
    owners = {d for d, v in devs.items() if v.get("role") in ADMIN_ROLES}
    holder = None
    for c in sorted(gh_pages(f"repos/{repo()}/issues/{n}/comments"), key=lambda c: c["id"]):
        author = (c.get("user") or {}).get("login")
        for kind, who in CLAIM_RE.findall(c.get("body") or ""):
            if who not in devs or (author != who and not (kind == "release" and author in owners)):
                continue
            if kind == "claim" and holder is None:
                holder = who
            elif kind == "release" and who == holder:
                holder = None
    return holder


def cmd_claim(argv):
    if not argv:
        raise SystemExit("usage: studio.py claim <issue> [--ack-conflict]")
    n = int(argv[0].lstrip("#"))
    login = me()
    if login not in load_developers():
        raise SystemExit(f"refused: {login} is not a studio developer in studio/ownership.json")
    issue = gh(f"repos/{repo()}/issues/{n}")
    if "pull_request" in issue:
        raise SystemExit(f"#{n} is a pull request, not a task")
    if issue["state"] == "closed":
        raise SystemExit(f"#{n} is closed")
    holders = [a["login"] for a in issue.get("assignees", [])]
    if holders and login not in holders:
        raise SystemExit(f"refused: #{n} is assigned to {', '.join(holders)}. Ask them (comment on the issue) before taking it over.")
    current = claim_holder(n)
    if current and current != login:
        raise SystemExit(f"refused: #{n} is claimed by {current}. Ask them to release it (studio.py release {n}).")
    open_deps = []
    for d in dependencies(issue):
        dep = gh(f"repos/{repo()}/issues/{d}", check=False)
        if dep and dep.get("state") == "open":
            open_deps.append(d)
    if open_deps:
        print(f"warning: #{n} depends on open task(s) {', '.join('#' + str(d) for d in open_deps)}")
    mine, hits, shared = conflict_report(login, [], issue)
    print("conflict check:")
    clash = print_conflicts(mine, hits, shared)
    if clash and "--ack-conflict" not in argv:
        raise SystemExit("refused: another developer is active in the same area. Agree on who changes what (comment on both issues), "
                         "then rerun with --ack-conflict.")
    if dirty():
        raise SystemExit("error: commit or stash your local changes first; nothing was claimed.")
    branch = task_branch(issue)
    if current != login:
        # Take a ticket, then read the queue back: the first live claim wins, whoever was faster at writing.
        note = f"Claimed by {login}. Branch: `{branch}`." + (f" Overlap acknowledged: {'; '.join(w for _, w in hits)}." if hits else "")
        mine_c = gh(f"repos/{repo()}/issues/{n}/comments", "POST",
                    {"body": f"<!-- studio-claim:{login} -->\n{note}\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_"})
        winner = claim_holder(n)
        if winner != login:
            gh(f"repos/{repo()}/issues/comments/{mine_c['id']}", "DELETE", check=False)
            raise SystemExit(f"refused: {winner} claimed #{n} a moment before you. Nothing was changed on your side.")
    gh(f"repos/{repo()}/issues/{n}/assignees", "POST", {"assignees": [login]})
    # Second look after GitHub's lists have caught up (they can lag a few seconds): if another ticket is first, undo.
    time.sleep(CONFIRM_DELAY_S)
    winner = claim_holder(n)
    if winner not in (login, None):
        gh(f"repos/{repo()}/issues/{n}/assignees", "DELETE", {"assignees": [login]}, check=False)
        if current != login:
            gh(f"repos/{repo()}/issues/comments/{mine_c['id']}", "DELETE", check=False)
        raise SystemExit(f"refused: {winner} claimed #{n} first (seen on the second check). Your claim was undone.")
    set_status(n, "in-progress", None, gh(f"repos/{repo()}/issues/{n}"))
    print(f"claimed #{n}: {issue['title']}")
    return cmd_branch([str(n)], issue)


def cmd_release(argv):
    """Give a task back (status:ready, no assignee). An admin may release an abandoned task: --for <login>."""
    if not argv:
        raise SystemExit("usage: studio.py release <issue> [--for <login>] [--note ...]")
    n = int(argv[0].lstrip("#"))
    login = me()
    target = argv[argv.index("--for") + 1] if "--for" in argv else login
    if target != login and load_developers().get(login, {}).get("role") not in ADMIN_ROLES:
        raise SystemExit("refused: only an admin can release someone else's task")
    holder = claim_holder(n)
    issue = gh(f"repos/{repo()}/issues/{n}")
    assignees = [a["login"] for a in issue.get("assignees", [])]
    if holder != target and target not in assignees:
        raise SystemExit(f"refused: #{n} is not held by {target} (holder: {holder or 'nobody'})")
    note = argv[argv.index("--note") + 1] if "--note" in argv else ""
    gh(f"repos/{repo()}/issues/{n}/comments", "POST",
       {"body": f"<!-- studio-release:{target} -->\nReleased{'' if target == login else ' for ' + target} by {login}. {note}"
                "\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_"})
    if target in assignees:
        gh(f"repos/{repo()}/issues/{n}/assignees", "DELETE", {"assignees": [target]})
    set_status(n, "ready", None, gh(f"repos/{repo()}/issues/{n}"))
    print(f"released #{n} ({target})")
    return 0


def cmd_status(argv):
    if len(argv) < 2 or argv[1] not in STATUSES:
        raise SystemExit(f"usage: studio.py status <issue> <{'|'.join(STATUSES)}> [--note ...]")
    note = argv[argv.index("--note") + 1] if "--note" in argv else None
    set_status(int(argv[0].lstrip("#")), argv[1], note)
    print(f"#{argv[0]} -> {argv[1]}")
    return 0


def cmd_new(argv):
    if not argv or argv[0].startswith("--"):
        raise SystemExit("usage: studio.py new \"<title>\" --area <id>[,<id>] [--priority P2] [--type task] [--body-file f]")
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d  # noqa: E731
    areas = [a for a in (opt("--area", "") or "").split(",") if a]
    known = {a["id"] for a in checks.load_ownership()["areas"]}
    bad = [a for a in areas if a not in known]
    if not areas or bad:
        raise SystemExit(f"--area must be one or more of: {', '.join(sorted(known))}")
    body = Path(opt("--body-file")).read_text(encoding="utf-8") if opt("--body-file") else (
        "### Summary\n\n_fill in_\n\n### Files and systems\n\n_fill in_\n\n### Dependencies\n\nNone\n\n"
        "### Acceptance criteria\n\n- [ ] _fill in_\n\n### Testing requirements\n\n- [ ] `python dev/lint/lint.py` shows new 0\n\n"
        "### Branch\n\ntask/<this issue number>-<slug>\n")
    labels = [f"type:{opt('--type', 'task')}", f"priority:{opt('--priority', 'P2')}", "status:ready"] + [f"area:{a}" for a in areas]
    issue = gh(f"repos/{repo()}/issues", "POST", {"title": argv[0], "body": body, "labels": labels})
    print(f"created #{issue['number']}: {issue['html_url']}")
    return 0


def cmd_conflicts(argv):
    login = me()
    files = [a.replace("\\", "/") for a in argv] or my_changed_files()
    print(f"{len(files)} changed file(s) on {current_branch()}")
    m = BRANCH_RE.match(current_branch())
    issue = gh(f"repos/{repo()}/issues/{m.group(1)}", check=False) if m else None
    mine, hits, shared = conflict_report(login, files, issue)
    for a, fs in sorted(mine.items()):
        print(f"  area {a}{' (shared)' if a in shared else ''}: {len(fs)} file(s)")
    return 1 if print_conflicts(mine, hits, shared) else 0


def cmd_handoff(argv):
    login = (os.environ.get("STUDIO_DEVELOPER") or me()).lower()
    m = BRANCH_RE.match(current_branch())
    n = argv[0].lstrip("#") if argv and not argv[0].startswith("--") else (m.group(1) if m else None)
    topic = argv[argv.index("--topic") + 1] if "--topic" in argv else (f"task-{n}" if n else slugify(current_branch()))
    date = datetime.date.today().isoformat()
    path = ROOT / "studio" / "handoffs" / f"{date}-{slugify(login)}-{slugify(topic)}.md"
    if path.exists():
        print(f"exists: {path.relative_to(ROOT).as_posix()} (edit it)")
        return 0
    tpl = (ROOT / "studio" / "handoffs" / "_template.md").read_text(encoding="utf-8")
    base = git("merge-base", "origin/main", "HEAD", check=False)
    commits = git("log", "--format=- %h %s", f"{base}..HEAD", check=False) if base else ""
    files = my_changed_files()
    text = (tpl.replace("{{date}}", date).replace("{{developer}}", login).replace("{{branch}}", current_branch())
            .replace("{{task}}", f"#{n}" if n else "(no issue)")
            .replace("{{commits}}", commits or "- (none yet)")
            .replace("{{files}}", "\n".join(f"- `{f}`" for f in files[:30]) or "- (none)"))
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {path.relative_to(ROOT).as_posix()}: fill in Done / Verified / Not done / Watch out, keep it under ~40 lines")
    return 0


def cmd_end(argv):
    print("== END ==")
    py = sys.executable
    steps = [("studio checks", [py, "dev/studio/checks.py", "all"]),
             ("lint gate (selene, luau-lsp, StyLua)", [py, "dev/lint/lint.py"])]
    base = git("merge-base", "origin/main", "HEAD", check=False)
    if base:
        steps.append(("secret scan (branch)", [py, "dev/studio/checks.py", "secrets", "--range", f"{base}..HEAD"]))
    steps.append(("secret scan (uncommitted)", [py, "dev/studio/checks.py", "secrets", "--staged"]))
    failed = False
    for label, cmd in steps:
        r = run(cmd, check=False)
        state = {0: "PASS", 2: "NOT RUN (tool missing)"}.get(r.returncode, "FAIL")
        failed |= state == "FAIL"
        print(f"  [{state}] {label}")
        if r.returncode not in (0,):
            print("     " + "\n     ".join((r.stdout + r.stderr).strip().splitlines()[-8:]))
    print("  Studio tests: run /rbx-test <game> for the games you touched (only report suites that actually ran)")
    print("  Offline tests: lune run games/<game>/tests/run.luau (if the game has them)")
    m = BRANCH_RE.match(current_branch())
    hand = sorted((ROOT / "studio" / "handoffs").glob(f"{datetime.date.today().isoformat()}-*.md"))
    print(f"  Handoff today: {', '.join(h.name for h in hand) or 'none yet: python dev/studio/studio.py handoff'}")
    print("  Lessons: session-learning skill -> learning/Lessons Log.md (verified only)")
    d = dirty()
    print(f"  Uncommitted: {len(d)} file(s)" + ("; commit to this task branch (git add <paths>; git commit)" if d else ""))
    if m:
        ahead = git("rev-list", "--count", f"origin/{current_branch()}..HEAD", check=False)
        print(f"  Push: git push -u origin {current_branch()}" + (f"  ({ahead} unpushed)" if ahead else "  (branch not on GitHub yet)"))
        print(f"  Then: python dev/studio/studio.py status {m.group(1)} review --note \"PR: ...\"  (after opening the PR)")
    else:
        print("  ! not on a task branch: don't push. Move the work: python dev/studio/studio.py branch <issue>")
    return 1 if failed else 0


def cmd_labels(argv):
    want = json.loads((ROOT / ".github" / "labels.json").read_text(encoding="utf-8"))
    have = {lab["name"]: lab for lab in gh_pages(f"repos/{repo()}/labels")}
    for lab in want:
        cur = have.get(lab["name"])
        if not cur:
            gh(f"repos/{repo()}/labels", "POST", lab)
            print(f"created {lab['name']}")
        elif cur.get("color") != lab["color"] or (cur.get("description") or "") != lab["description"]:
            from urllib.parse import quote
            gh(f"repos/{repo()}/labels/{quote(lab['name'], safe='')}", "PATCH", {"color": lab["color"], "description": lab["description"]})
            print(f"updated {lab['name']}")
    return 0


DRILL = [
    ("[drill] D1 owner: harmless file + handoff", "username34577", "studio/drill/username34577.md (new file, one line)"),
    ("[drill] D2 djacheta: harmless file + handoff", "djacheta", "studio/drill/djacheta.md (new file, one line)"),
    ("[drill] D3 race: both claim at the same moment", "either (first claim wins)", "none: claim test only, release after"),
    ("[drill] D4 shared file: both edit the same line", "both, one branch each", "studio/drill/shared.md line 3"),
]


def cmd_drill(argv):
    """Create the two-developer integration drill issues (studio/INTEGRATION_TEST.md). Harmless: every file it
    asks for lives under studio/drill/, removed by the cleanup PR at the end."""
    if not argv or argv[0] != "setup":
        raise SystemExit("usage: studio.py drill setup")
    # The issue LIST can lag several seconds behind writes (observed: a rerun duplicated D1-D4), so also fetch the
    # newest numbers one by one: a GET by number is current.
    listed = gh_pages(f"repos/{repo()}/issues?state=all&sort=created&direction=desc")
    existing = {i["title"] for i in listed if i.get("state") == "open"}
    n = max([i["number"] for i in listed] or [0])
    misses = 0
    while misses < 3:
        n += 1
        i = gh(f"repos/{repo()}/issues/{n}", check=False)
        if not i:
            misses += 1
            continue
        if i.get("state") == "open":
            existing.add(i["title"])
    for title, who, files in DRILL:
        if title in existing:
            print(f"exists: {title}")
            continue
        body = (f"### Summary\n\nIntegration drill step (studio/INTEGRATION_TEST.md). No game code.\n\n### Assigned developer\n\n{who}\n\n"
                f"### Files and systems\n\n{files}\n\n### Dependencies\n\nNone\n\n### Acceptance criteria\n\n"
                "- [ ] Done exactly as studio/INTEGRATION_TEST.md says, results posted as a comment\n\n### Testing requirements\n\n"
                "- [ ] `python dev/studio/checks.py all` passes\n\n### Branch\n\ntask/<number>-<slug>\n")
        issue = gh(f"repos/{repo()}/issues", "POST", {"title": title, "body": body,
                   "labels": ["type:infra", "priority:P2", "status:ready", "area:studio-knowledge"]})
        print(f"created #{issue['number']}: {title}")
    return 0


def cmd_hook_session(argv):
    """Offline and fast (SessionStart hook): never fetches, never writes."""
    try:
        branch, d = current_branch(), dirty()
        behind = git("rev-list", "--count", "HEAD..origin/main", check=False)
        m = BRANCH_RE.match(branch)
        msg = (f"Studio session: branch {branch}" + (f" (task #{m.group(1)})" if m else " (not a task branch)") +
               f", {len(d)} uncommitted file(s)" + (f", origin/main {behind} commit(s) ahead at last fetch" if behind and behind != "0" else "") +
               ("" if git("config", "--get", "core.hooksPath", check=False) == "dev/git-hooks" else
                ". WARNING: guard hooks are NOT active in this clone (main/force-push/secret protection off); ask the developer "
                "before running `git config core.hooksPath dev/git-hooks` (setup/onboard.ps1 does it)") +
               ". Before changing anything run the START checklist: `python dev/studio/studio.py start` (or /studio-start). "
               "Shared state: studio/PROJECT_STATE.md. Never commit source to main; work on task/<issue>-<slug> branches.")
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": msg}}))
    except Exception:
        pass
    return 0


COMMANDS = {"drill": cmd_drill, "skills-update": cmd_skills_update, "start": cmd_start, "tasks": cmd_tasks, "claim": cmd_claim, "release": cmd_release, "branch": cmd_branch, "conflicts": cmd_conflicts,
            "status": cmd_status, "new": cmd_new, "handoff": cmd_handoff, "end": cmd_end, "labels": cmd_labels,
            "hook-session": cmd_hook_session}


def main(argv):
    if not argv or argv[0] not in COMMANDS:
        print(__doc__)
        return 2
    return COMMANDS[argv[0]](argv[1:]) or 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
