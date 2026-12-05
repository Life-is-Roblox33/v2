#!/usr/bin/env python3
"""Concurrency test for `studio.py claim`: two developers claim the same task at the same moment.

    python dev/studio/test_claim_race.py

Runs studio.cmd_claim against an in-memory fake of the GitHub REST API (thread-safe, ids increase like GitHub's),
with both claimants forced past their pre-checks before either writes (the worst interleaving), many times.
Passes only if exactly one developer ends up holding the task every time and the loser is left with nothing.
Also checks that claim markers from people who are not studio developers (anyone can comment on a public repo)
are ignored, and that release hands the task back. No network.
"""
import contextlib
import io
import itertools
import re
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""), file=sys.__stderr__)


class FakeGitHub:
    def __init__(self):
        self.lock = threading.Lock()
        self.ids = itertools.count(1000)
        self.issue = {"number": 7, "title": "Egg shop UI", "state": "open", "body": "### Dependencies\n\nNone\n",
                      "labels": [{"name": "status:ready"}, {"name": "area:game-grow-a-monster"}], "assignees": []}
        self.comments = []
        self.local = threading.local()
        self.stale_first_read = False
        self.barrier = None  # set to make every claimant finish its reads before anyone writes

    def api(self, path, method="GET", fields=None, check=True):
        path = path.split("?")[0]
        if method != "GET" and self.barrier is not None and not getattr(self.local, "passed", False):
            self.local.passed = True  # each claimant's FIRST write waits until both have done all their reads
            try:
                self.barrier.wait(timeout=5)
            except threading.BrokenBarrierError:
                pass
        with self.lock:
            if re.search(r"/issues/7$", path):
                if method == "PATCH":
                    self.issue.update(fields)
                return dict(self.issue, assignees=list(self.issue["assignees"]), labels=list(self.issue["labels"]))
            if path.endswith("/issues/7/assignees"):
                for who in fields["assignees"]:
                    if method == "POST" and {"login": who} not in self.issue["assignees"]:
                        self.issue["assignees"].append({"login": who})
                    if method == "DELETE" and {"login": who} in self.issue["assignees"]:
                        self.issue["assignees"].remove({"login": who})
                return {}
            if path.endswith("/issues/7/labels"):
                self.issue["labels"] = [{"name": n} for n in fields["labels"]]
                return []
            if path.endswith("/issues/7/comments"):
                if method == "POST":
                    c = {"id": next(self.ids), "body": fields["body"], "user": {"login": studio.me()}}
                    self.comments.append(c)
                    self.local.reads_after_post = 0
                    return c
                n = getattr(self.local, "reads_after_post", None)
                if self.stale_first_read and n == 0:  # GitHub lag: the first read after my post misses others' new posts
                    self.local.reads_after_post = 1
                    return [c for c in self.comments if c["user"]["login"] == studio.me() or c["id"] < 1000]
                return list(self.comments)
            m = re.search(r"/issues/comments/(\d+)$", path)
            if m and method == "DELETE":
                self.comments = [c for c in self.comments if c["id"] != int(m.group(1))]
                return {}
            if path.endswith("/issues") or path.endswith("/pulls"):
                return []
        raise AssertionError(f"unexpected call {method} {path}")


def install(fake):
    studio.CONFIRM_DELAY_S = 0
    who = threading.local()
    studio.gh = fake.api
    studio.gh_pages = lambda path: fake.api(path)
    studio.me = lambda: who.login
    studio.dirty = lambda: []
    studio.cmd_branch = lambda argv, issue=None: 0
    studio.load_developers = lambda: {"alice": {"role": "owner"}, "bob": {"role": "developer"}}
    return who


def claim_as(who, login, out):
    who.login = login
    try:
        out[login] = ("won", studio.cmd_claim(["7"]), "")
    except SystemExit as e:
        out[login] = ("refused", str(e), "")


def race_once(seed, stale=False):
    fake = FakeGitHub()
    fake.stale_first_read = stale
    who = install(fake)
    fake.barrier = threading.Barrier(2)
    out = {}
    order = ["alice", "bob"] if seed % 2 else ["bob", "alice"]
    threads = [threading.Thread(target=claim_as, args=(who, n, out)) for n in order]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=20)
    winners = [n for n, r in out.items() if r[0] == "won"]
    assignees = [a["login"] for a in fake.issue["assignees"]]
    status = [lab["name"] for lab in fake.issue["labels"] if lab["name"].startswith("status:")]
    return winners, assignees, status, out


def main():
    sys.stdout = io.StringIO()  # tool chatter; results go to stderr
    runs, bad = 40, []
    for i in range(runs):
        winners, assignees, status, out = race_once(i)
        if len(winners) != 1 or assignees != winners or status != ["status:in-progress"]:
            bad.append((i, winners, assignees, status, {k: v[1] for k, v in out.items()}))
    check(f"simultaneous claims: exactly one holder in {runs}/{runs} races", not bad, str(bad[:2]))

    bad = []
    for i in range(runs):
        winners, assignees, status, out = race_once(i, stale=True)
        if len(winners) != 1 or assignees != winners or status != ["status:in-progress"]:
            bad.append((i, winners, assignees, status))
    check(f"stale reads (GitHub lag): the confirmation round leaves one holder in {runs}/{runs}", not bad, str(bad[:2]))

    fake = FakeGitHub()
    who = install(fake)
    fake.comments.append({"id": 1, "body": "<!-- studio-claim:mallory -->", "user": {"login": "mallory"}})
    fake.comments.append({"id": 2, "body": "<!-- studio-claim:bob -->", "user": {"login": "mallory"}})
    out = {}
    claim_as(who, "alice", out)
    check("claim markers from non-developers or forged for someone else are ignored", out["alice"][0] == "won", out["alice"][1])

    out = {}
    claim_as(who, "bob", out)
    check("second claim after a completed claim is refused", out["bob"][0] == "refused" and "alice" in out["bob"][1], out["bob"][1])

    who.login = "alice"
    with contextlib.redirect_stdout(io.StringIO()):
        studio.cmd_release(["7"])
    check("release clears the assignee and sets status:ready",
          fake.issue["assignees"] == [] and {"name": "status:ready"} in fake.issue["labels"], str(fake.issue))
    out = {}
    claim_as(who, "bob", out)
    check("after release the other developer can claim", out["bob"][0] == "won", out["bob"][1])

    who.login = "alice"
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            studio.cmd_release(["7"])
        ok = False
    except SystemExit:
        ok = True
    check("a non-holder can't release someone else's task without --for", ok and fake.issue["assignees"] == [{"login": "bob"}])
    with contextlib.redirect_stdout(io.StringIO()):
        studio.cmd_release(["7", "--for", "bob"])
    check("the owner can release an abandoned task with --for", fake.issue["assignees"] == [])
    who.login = "bob"
    out = {}
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            studio.cmd_release(["7", "--for", "alice"])
            out["r"] = "done"
        except SystemExit as e:
            out["r"] = str(e)
    check("a non-admin developer can't use --for", out["r"] != "done")

    # D-007: both studio developers are role "admin"; an admin may release a task for the other.
    studio.load_developers = lambda: {"alice": {"role": "admin"}, "bob": {"role": "admin"}}
    claim_as(who, "alice", {})
    who.login = "bob"
    with contextlib.redirect_stdout(io.StringIO()):
        studio.cmd_release(["7", "--for", "alice"])
    check("an admin can release the other admin's abandoned task with --for", fake.issue["assignees"] == [] and studio.claim_holder(7) is None)

    fails = results.count(False)
    print(f"\n{len(results) - fails}/{len(results)} passed", file=sys.__stderr__)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
