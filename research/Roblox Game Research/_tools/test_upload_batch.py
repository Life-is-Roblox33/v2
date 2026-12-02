#!/usr/bin/env python3
"""Self-test for upload_batch.py. Temporary folders only: never reads real media, never writes the repo.

    python "research/Roblox Game Research/_tools/test_upload_batch.py"

Image checks need Pillow; without it they are reported as SKIP (not as passes).
"""
import os
import random
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
results = []


def check(name, ok, detail=""):
    results.append("PASS" if ok else "FAIL")
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"\n      {detail}" if detail and not ok else ""))


def skip(name, why):
    results.append("SKIP")
    print(f"SKIP  {name} ({why})")


def blocks(path, seed, size=(320, 240)):
    """A blocky random picture (dHash needs structure, not pixel noise)."""
    from PIL import Image, ImageDraw
    rnd = random.Random(seed)
    im = Image.new("RGB", size, (rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)))
    d = ImageDraw.Draw(im)
    for _ in range(12):
        x, y = rnd.randrange(size[0]), rnd.randrange(size[1])
        d.rectangle([x, y, x + rnd.randrange(40, 160), y + rnd.randrange(30, 120)],
                    fill=(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)))
    im.save(path)
    return path


def main():
    try:
        import PIL  # noqa: F401
    except ImportError:
        skip("all image checks", "Pillow not installed")
        return 0
    tmp = Path(tempfile.mkdtemp(prefix="upload-batch-test-"))
    os.environ["ROBLOX_MEDIA_INTAKE"] = str(tmp / "intake")
    os.environ["STUDIO_INTEL"] = str(tmp / "intel")  # never read the real private notes
    os.environ["STUDIO_DEVELOPER"] = "tester"  # never ask GitHub who we are
    import upload_batch as ub
    import research_index as ri
    try:
        root = tmp / "repo"
        notes = root / "research" / "TikTok Notes"
        notes.mkdir(parents=True)
        ub.NOTE_DIRS = [notes]
        ri.ROOT = root
        ri.REGISTRY = root / "media-registry.json"  # absent: no filed repo media
        up = tmp / "uploads"
        up.mkdir()
        a = blocks(up / "a.png", 1)
        b = blocks(up / "b.png", 2)
        from PIL import Image
        with Image.open(a) as im:
            im.resize((240, 180)).save(up / "a_small.jpg", quality=80)  # re-save + resize of a
        shutil.copy(a, up / "a_copy.png")
        note = notes / "screenshots-test.md"
        files = [a, b, up / "a_small.jpg", up / "a_copy.png"]

        # --- first batch: nothing researched yet
        res = ub.classify(files)
        check("first upload: unrelated images are new", [r["class"] for r in res[:2]] == ["new", "new"], res)
        check("in-batch resize is similar, not new", res[2]["class"] == "in-batch similar", res[2])
        check("in-batch copy is an exact duplicate", res[3]["class"] == "in-batch exact", res[3])

        added = ub.scaffold(note, "@creator", [str(f) for f in files], out=lambda *_: None)
        text = note.read_text(encoding="utf-8")
        check("scaffold adds one row per distinct image (copy skipped)", added == 3 and text.count("sha256:") == 3, text)
        check("scaffold creates the note from the template", "## Files" in text and "| # | Creator |" in text)
        check("rows carry no file names or local paths", "a.png" not in text and str(tmp) not in text, text)

        # --- idempotent: the same upload again adds nothing
        again = ub.scaffold(note, "@creator", [str(f) for f in files], out=lambda *_: None)
        check("re-running scaffold on the same upload adds no rows", again == 0 and note.read_text(encoding="utf-8") == text)
        check("scaffold records one provenance row", text.count("| chat upload |") == 1, text)

        # --- an unfilled row (interrupted analysis) is reported as incomplete, then exact once filled
        res = ub.classify([a])
        check("an unfilled row is 'incomplete' (resume it)", res[0]["class"] == "incomplete", res)
        note.write_text(note.read_text(encoding="utf-8").replace("(subject)", "shop UI").replace("(outcome)", "noted"),
                        encoding="utf-8")
        text = note.read_text(encoding="utf-8")

        # --- a later upload is compared against the note
        res = ub.classify([a, up / "a_small.jpg"])
        check("later upload of a researched image is exact", res[0]["class"] == "exact" and "screenshots-test" in res[0]["match"])
        res = ub.classify([blocks(up / "c.png", 3)])
        check("a genuinely new image stays new", res[0]["class"] == "new", res)
        with Image.open(a) as im:
            im.crop((10, 8, 310, 232)).resize((330, 250)).save(up / "a_crop.png")
        res = ub.classify([up / "a_crop.png"])
        check("a cropped re-save of a researched image is similar", res[0]["class"] == "similar", res)
        n = ub.scaffold(note, "@creator", [str(up / "a_crop.png")], out=lambda *_: None)
        check("a similar image gets a row with its relation", n == 1 and "similar:" in note.read_text(encoding="utf-8"))

        # --- subjects lists earlier rows per creator
        rows = ub.subjects("@creator", out=lambda *_: None)
        check("subjects lists the creator's earlier rows", len(rows) == 4, rows)
        check("subjects filters by creator", ub.subjects("@other", out=lambda *_: None) == [])

        # --- privacy guard
        for bad in (tmp / "outside.md", notes / "x.png"):
            try:
                ub.scaffold(bad, "@c", [str(a)], out=lambda *_: None)
                check(f"refuses to write {bad.name}", False)
            except SystemExit:
                check(f"refuses to write {bad.name}", not bad.exists())

        # --- pending (PC side): nothing in the local intake yet
        missing, unmarked = ub.pending(out=lambda *_: None)
        check("pending lists every cited screenshot missing locally", len(missing) == 4 and unmarked == [])

        # --- review fixes (PR #20, 2026-12-02) -----------------------------------------------------------
        # private notes need a real clone first (else they never reach the other developer)
        intel = Path(os.environ["STUDIO_INTEL"])
        try:
            ub.scaffold("research/Games/X.md", "@c", [str(a)], out=lambda *_: None, cls="private", private=True)
            check("scaffold --private refuses before `intel init`", False)
        except SystemExit as ex:
            check("scaffold --private refuses before `intel init`", "intel init" in str(ex) and not intel.exists())
        # git never walks up from the private folder into an enclosing repository
        outer = tmp / "outer"
        (outer / "inner").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(outer)], check=True)
        os.environ["STUDIO_INTEL"] = str(outer / "inner")
        code, _ = ub.git_out(outer / "inner", "rev-parse", "--show-toplevel")
        check("git commands in the private folder never act on an enclosing repo", code != 0)
        os.environ["STUDIO_INTEL"] = str(intel)
        # a private note in a deeper folder is still seen by the duplicate check
        deep = intel / "research" / "Roblox Game Research" / "Games"
        deep.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(intel)], check=True)
        sha = ub.mi.full_sha(a).split(":", 1)[1]
        (deep / "Deep.md").write_text(f"| 01 | @c | shop | sha256:{sha} |  | seen |\n", encoding="utf-8")
        check("private notes in subfolders are found by the duplicate check", sha in ub.prior())
        # an @-mention of a project file is not an upload; the same file outside the project is
        proj = tmp / "proj"
        (proj / "assets").mkdir(parents=True)
        shutil.copy(a, proj / "assets" / "shop.png")
        att = ub.attachments("make the button match @assets/ui/../shop.png", cwd=str(proj))
        att2 = ub.attachments("make the button match @assets/shop.png", cwd=str(proj))
        att3 = ub.attachments(f'@"{a}"', cwd=str(proj))
        check("@-mention of a project file is not an attachment", not att2["media"] and not att["media"], str(att2))
        check("@-marked upload outside the project is an attachment", att3["media"] == [str(a)], str(att3))
        # the hook never blows its timeout: past the budget files are listed as not pre-scanned
        ctx = ub.attachment_context({"prompt": f'@"{a}"', "cwd": str(proj)}, budget_s=-1)
        check("hook stops pre-scanning when its time budget is spent", "not pre-scanned" in ctx, ctx[-300:])
        # two researched rows for one fingerprint inside the SAME public note are caught by audit
        dup = notes / "Dup.md"
        dup.write_text(f"| 01 | @c | a | sha256:{sha} |  | x |\n| 02 | @c | a | sha256:{sha} |  | y |\n", encoding="utf-8")
        check("audit catches duplicate rows inside one note", any("twice in" in p for p in ub.audit(out=lambda *_: None)))
        dup.unlink()
        # intel pull/sync report failure through the exit code
        os.environ["STUDIO_INTEL_LOG"] = str(tmp / "intel-sync.log")  # never the real log
        code = ub.main(["intel", "sync"])
        check("intel sync without a remote exits non-zero", code == 2)

        # --- sync failure is logged, nothing is lost, and the next session start recovers it (real git) ------
        bare, clone = tmp / "intel-remote.git", tmp / "intel-clone"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
        subprocess.run(["git", "clone", "-q", str(bare), str(clone)], check=True, capture_output=True)
        g = lambda *a: subprocess.run(["git", "-C", str(clone), *a], capture_output=True, text=True)  # noqa: E731
        g("config", "user.name", "t"); g("config", "user.email", "t@example.invalid")
        (clone / "research").mkdir()
        (clone / "research" / "seed.md").write_text("seed\n", encoding="utf-8")
        g("add", "."); g("commit", "-qm", "seed"); g("push", "-q", "-u", "origin", "main")
        os.environ["STUDIO_INTEL"] = str(clone)
        note = clone / "research" / "finding.md"
        note.write_text("a private finding\n", encoding="utf-8")
        g("remote", "set-url", "origin", str(tmp / "missing-remote.git"))  # push will fail (offline/unreachable)
        os.environ["STUDIO_INTEL_TRIGGER"] = "session-end"
        st = ub.intel("sync", out=lambda *_: None)
        log_text = Path(os.environ["STUDIO_INTEL_LOG"]).read_text(encoding="utf-8")
        check("a failed sync is logged with its trigger", st not in ub.OK_STATES and "session-end sync" in log_text
              and ub.last_intel_failure() is not None, f"{st} | {log_text[-200:]}")
        committed = g("log", "--oneline", "-1", "--", "research/finding.md").stdout.strip()
        check("the finding is committed locally, not lost", bool(committed) and note.exists())
        g("remote", "set-url", "origin", str(bare))  # back online
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import research_index as ri_mod
        lines = ri_mod.shared_lines(sync=True)
        remote_has = subprocess.run(["git", "--git-dir", str(bare), "log", "--oneline", "-1", "--", "research/finding.md"],
                                    capture_output=True, text=True).stdout.strip()
        check("next session start reports the failure and pushes the finding", bool(remote_has)
              and any("last sync failed" in m for m in lines), " / ".join(lines))
        check("after recovery no failure is outstanding", ub.last_intel_failure() is None)
        os.environ["STUDIO_INTEL"] = str(intel)
    finally:
        def writable(func, p, _exc):  # Windows: git object files are read-only
            os.chmod(p, stat.S_IWRITE)
            func(p)
        if tmp.exists():
            shutil.rmtree(tmp, **({"onexc": writable} if sys.version_info >= (3, 12) else {"onerror": writable}))
        check("temp folder removed", not tmp.exists())
    fails, skips = results.count("FAIL"), results.count("SKIP")
    print(f"\n{len(results) - fails - skips}/{len(results)} passed, {skips} skipped, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
