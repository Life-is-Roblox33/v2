#!/usr/bin/env python3
"""End-to-end scenarios for the automatic media-learning workflow (upload_batch.py + the research hooks).

    python "research/Roblox Game Research/_tools/test_media_learning.py"

Everything runs in a temporary folder: a throwaway "repo" with research notes, a throwaway local intake and a
throwaway private studio-intel folder. Real files, real hashing, real ffmpeg, real git merges. What is SIMULATED:
the two developers (STUDIO_DEVELOPER is set per step instead of two accounts and PCs) and the chat (a hook event
JSON is built instead of a real upload). Claude's visual analysis is simulated by filling the row text.

Checks needing Pillow or ffmpeg are reported as SKIP when missing (never as passes).
"""
import io
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
results = []


def check(name, ok, detail=""):
    results.append("PASS" if ok else "FAIL")
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"\n      {detail}" if detail and not ok else ""))


def remove_tree(path):
    """Windows: git object files are read-only, so clear the flag before deleting (ignore_errors left the
    test's git clones behind on Windows)."""
    import stat

    def on_error(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)

    if not Path(path).exists():
        return
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=on_error)
    else:
        shutil.rmtree(path, onerror=on_error)


def skip(name, why):
    results.append("SKIP")
    print(f"SKIP  {name} ({why})")


def quiet(*_):
    pass


def blocks(path, seed, size=(320, 240)):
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


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, capture_output=True)


def gameplay(path):
    """12 s 'gameplay' with four visually different 3 s segments (cuts) and an audio track."""
    srcs = ["testsrc2=size=640x360:rate=30", "mandelbrot=size=640x360:rate=30", "smptebars=size=640x360:rate=30",
            "life=size=640x360:rate=30:mold=10:ratio=0.5"]
    parts = []
    for i, s in enumerate(srcs):
        p = path.parent / f"_seg{i}.mp4"
        ff("-f", "lavfi", "-i", f"{s}", "-t", "3", "-pix_fmt", "yuv420p", "-c:v", "libx264", str(p))
        parts.append(p)
    lst = path.parent / "_list.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
    silent = path.parent / "_silent.mp4"
    ff("-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(silent))
    ff("-i", str(silent), "-f", "lavfi", "-i", "sine=frequency=330:duration=12", "-shortest", "-c:v", "copy", "-c:a", "aac", str(path))
    return path


def fill(note, text="studied: shop layout, price anchor"):
    """Simulate Claude finishing the analysis of every unfilled row."""
    note.write_text(note.read_text(encoding="utf-8").replace("(subject)", text).replace("(outcome)", "merged into playbook"),
                    encoding="utf-8")


def hook(ri, event):
    buf = io.StringIO()
    sys.stdin = io.StringIO(json.dumps(event))
    try:
        with redirect_stdout(buf):
            ri.hook_prompt()
    finally:
        sys.stdin = sys.__stdin__
    out = buf.getvalue().strip()
    return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out else ""


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, capture_output=True, text=True)


def main():
    try:
        import PIL  # noqa: F401
    except ImportError:
        skip("all scenarios", "Pillow not installed")
        return 0
    tmp = Path(tempfile.mkdtemp(prefix="media-learning-test-"))
    os.environ["ROBLOX_MEDIA_INTAKE"] = str(tmp / "intake")
    os.environ["STUDIO_INTEL"] = str(tmp / "intel")
    import upload_batch as ub
    import research_index as ri
    import media_intake as mi
    ub.INTEL_URL = str(tmp / "no-such-remote.git")  # never clone the real private repo from a test
    try:
        root = tmp / "repo"
        notes = root / "research" / "TikTok Notes"
        games = root / "research" / "Roblox Game Research" / "Games"
        notes.mkdir(parents=True)
        games.mkdir(parents=True)
        ub.NOTE_DIRS = [notes, games]
        ri.ROOT = root
        ri.REGISTRY = root / "media-registry.json"
        ri.GAMES = games
        up = tmp / "uploads"
        up.mkdir()
        day = mi.now()[:10]
        a = blocks(up / "a.png", 11)
        b = blocks(up / "b.png", 22)

        # 1. username34577 attaches a screenshot (cloud/app upload: @"<path>" prefix in the prompt)
        os.environ["STUDIO_DEVELOPER"] = "username34577"
        ctx = hook(ri, {"prompt": f'@"{a}" ', "session_id": "s1", "cwd": str(root)})
        check("1 hook recognises an attached screenshot with no instruction", "Media attached: 1 image" in ctx and "-> image new" in ctx, ctx)
        owner_note = notes / f"screenshots-{day}-username34577.md"
        ub.scaffold(owner_note, "@creatorA", [str(a)], out=quiet)
        fill(owner_note)
        t = owner_note.read_text(encoding="utf-8")
        check("1 the row records the contributor, date, source, class and completeness",
              f"| {day} | username34577 | chat upload | 1 | public-safe | full |" in t, t)

        # 2. djacheta attaches a different screenshot: own note, own provenance
        os.environ["STUDIO_DEVELOPER"] = "djacheta"
        dj_note = notes / f"screenshots-{day}-djacheta.md"
        ub.scaffold(dj_note, "@creatorB", [str(b)], out=quiet)
        fill(dj_note)
        check("2 djacheta's contribution is attributed to djacheta", "| djacheta | chat upload |" in dj_note.read_text(encoding="utf-8"))

        # 3. both developers submit the same screenshot
        ctx = hook(ri, {"prompt": f'@"{a}" ', "session_id": "s2"})
        check("3 the second submission is recognised as already researched (names the note)",
              "-> image exact [[screenshots-" in ctx and "username34577" in ctx, ctx)
        added = ub.scaffold(dj_note, "@creatorA", [str(a)], out=quiet)
        check("3 scaffold adds no duplicate row for it", added == 0)

        # 4. different screenshots of the same mechanic: hashes cannot see it (honest limitation)
        a_other_view = blocks(up / "a_other_view.png", 33)
        r = ub.classify([a_other_view])[0]
        rows = ub.subjects("@creatorA", out=quiet)
        check("4 another view of the same subject is 'new' by hash; subjects lists earlier rows to compare by eye",
              r["class"] == "new" and len(rows) == 1, (r, rows))
        from PIL import Image
        with Image.open(a) as im:
            im.crop((10, 8, 310, 232)).resize((330, 250)).save(up / "a_crop.jpg", quality=70)
        r = ub.classify([up / "a_crop.jpg"])[0]
        check("4 a cropped, resized, recompressed copy is 'similar' (look, add only what is new)", r["class"] == "similar", r)

        # 5. new gameplay footage
        if not mi.ffmpeg_ok():
            skip("5-6 video scenarios", "ffmpeg not installed")
        else:
            vid = gameplay(up / "gameplay.mp4")
            res = ub.classify([vid])[0]
            check("5 new footage is 'new' and gets a video fingerprint", res["class"] == "new" and len(res["vfp"]) == 16 * mi.VIDEO_SAMPLES, res.get("vfp"))
            cov, dest = ub.frames(vid, tmp / "frames", max_frames=16, out=quiet)
            check("5 frames: even + scene-change frames with timestamps, outside the repo",
                  len(cov["frames"]) >= 6 and any(f["why"] == "scene change" for f in cov["frames"]) and root not in dest.parents, cov["frames"])
            check("5 coverage states audio was not transcribed and what was inspected",
                  "not transcribed" in cov["audio"] and cov["completeness"].startswith("frames:"), cov)
            try:
                ub.frames(vid, root / "research" / "x", out=quiet)
                check("5 frames refuse to write into the repo", False)
            except SystemExit:
                check("5 frames refuse to write into the repo", not (root / "research" / "x").exists())
            game_note = games / "Test Game.md"
            game_note.write_text("# Test Game\n\n## Files\n| # | Creator | Subject | Fingerprint | Relation | Outcome |\n|---|---|---|---|---|---|\n", encoding="utf-8")
            ub.scaffold(game_note, "own capture", [str(vid)], out=quiet, analysis=f"frames:{len(cov['frames'])}")
            fill(game_note, "rebirth button flow 00:03-00:06")
            gt = game_note.read_text(encoding="utf-8")
            check("5 the video row keeps its fingerprint and the partial-analysis label",
                  "<!-- vfp:" in gt and f"frames:{len(cov['frames'])} |" in gt, gt)

            # 6. previously analysed footage: same file, a re-encode, a trimmed highlight
            ff("-i", str(vid), "-vf", "scale=320:180", "-crf", "34", "-c:v", "libx264", "-an", str(up / "reenc.mp4"))
            ff("-ss", "3.2", "-t", "5.5", "-i", str(vid), "-c:v", "libx264", "-an", str(up / "trim.mp4"))
            got = {Path(x["file"]).stem: x for x in ub.classify([vid, up / "reenc.mp4", up / "trim.mp4"])}
            check("6 the same recording again is 'exact'", got["gameplay"]["class"] == "exact", got["gameplay"])
            check("6 a re-encoded, downscaled copy is 'similar'", got["reenc"]["class"] == "similar", got["reenc"])
            check("6 a trimmed highlight is flagged 'overlap' (look before calling it a duplicate)",
                  got["trim"]["class"] in ("overlap", "similar"), got["trim"])

            # 6b. recordings scanned before ffmpeg was installed get their video fingerprint on the next scan
            rec = tmp / "recs"
            rec.mkdir()
            shutil.copy(vid, rec / "roblox_capture.mp4")
            real_ok = mi.ffmpeg_ok
            mi.ffmpeg_ok = lambda: False
            mi.scan(sources=[{"path": str(rec), "filter": "all"}], out=quiet)
            mi.ffmpeg_ok = real_ok
            reg = mi.load_json(mi.state_dir() / "registry.json", {})
            before = [v.get("video_fp") for v in reg.values() if v.get("kind") == "video"]
            mi.scan(sources=[{"path": str(rec), "filter": "all"}], out=quiet)
            reg = mi.load_json(mi.state_dir() / "registry.json", {})
            after = [v.get("video_fp") for v in reg.values() if v.get("kind") == "video"]
            check("6b a recording scanned without ffmpeg is fingerprinted once ffmpeg is there",
                  before and str(before[0]).startswith("pending") and len(after[0] or "") == 16 * mi.VIDEO_SAMPLES, (before, after))

        # 7. private / sensitive screenshot
        secret = blocks(up / "unreleased.png", 44)
        try:
            ub.scaffold(notes / "leak.md", "own", [str(secret)], out=quiet, cls="confidential")
            check("7 confidential findings are refused in the public repo", False)
        except SystemExit:
            check("7 confidential findings are refused in the public repo", not (notes / "leak.md").exists())
        ub.intel("init", out=quiet)
        pnote = ub.intel_root() / "research" / "Games" / "Unreleased Mechanic.md"
        ub.scaffold(pnote, "own", [str(secret)], out=quiet, cls="confidential", private=True)
        fill(pnote)
        check("7 the private note is written outside the public repo", pnote.exists() and root not in pnote.parents)
        r = ub.classify([secret])[0]
        check("7 a later upload finds it, marked private", r["class"] == "exact" and "private" in r["match"], r)
        check("7 the public audit never reads private notes", all("Unreleased" not in p for p in ub.audit(out=quiet)))
        st = ub.intel("status", out=quiet)
        check("7 status reports private findings as NOT synchronized (no remote)", st["exists"] and not st["remote"], st)
        try:
            ub.scaffold(root / "research" / "x.md", "own", [str(secret)], out=quiet, cls="private")
            check("7 'private' without --private is refused", False)
        except SystemExit:
            check("7 'private' without --private is refused", True)

        # 7b. private sync between two developers through a private remote (real git, bare repo as the "GitHub" side)
        bare = tmp / "studio-intel.git"
        git(tmp, "init", "-q", "--bare", "-b", "main", str(bare))
        seed = tmp / "seed"
        (seed / "tools").mkdir(parents=True)
        (seed / "tools" / "guard.py").write_text("import subprocess,sys\nfs=subprocess.run(['git','diff','--cached','--name-only'],"
                                                "capture_output=True,text=True).stdout.split()\nsys.exit(1 if any(f.endswith('.png') for f in fs) else 0)\n")
        git(seed, "init", "-q", "-b", "main")
        git(seed, "add", "-A")
        git(seed, "commit", "-q", "-m", "seed")
        git(seed, "push", "-q", str(bare), "main")
        ub.INTEL_URL = str(bare)
        clones = {}
        for dev in ("username34577", "djacheta"):
            os.environ["STUDIO_INTEL"] = str(tmp / f"intel-{dev}")
            ub.intel("init", out=quiet)
            for k in ("user.name", "user.email"):
                git(ub.intel_root(), "config", k, "t@t" if k == "user.email" else dev)
            clones[dev] = ub.intel_root()
        check("7b intel init clones the private repo for each developer", all((c / "tools" / "guard.py").exists() for c in clones.values()))
        for dev, seed_n in (("username34577", 71), ("djacheta", 72)):
            os.environ["STUDIO_INTEL"], os.environ["STUDIO_DEVELOPER"] = str(clones[dev]), dev
            n = clones[dev] / "research" / "TikTok Notes" / f"screenshots-{day}-{dev}.md"
            ub.scaffold(n, "own", [str(blocks(up / f"p{seed_n}.png", seed_n))], out=quiet, cls="private", private=True)
            fill(n)
        os.environ["STUDIO_INTEL"], os.environ["STUDIO_DEVELOPER"] = str(clones["username34577"]), "username34577"
        r1 = ub.intel("sync", out=quiet)
        os.environ["STUDIO_INTEL"], os.environ["STUDIO_DEVELOPER"] = str(clones["djacheta"]), "djacheta"
        r2 = ub.intel("sync", out=quiet)  # behind the owner's push: merges, then pushes
        os.environ["STUDIO_INTEL"], os.environ["STUDIO_DEVELOPER"] = str(clones["username34577"]), "username34577"
        r3 = ub.intel("pull", out=quiet)
        got = sorted(p.name for p in (clones["username34577"] / "research" / "TikTok Notes").glob("*.md"))
        check("7b concurrent private contributions both arrive on both PCs (no overwrite)",
              (r1, r2, r3) == ("synchronized", "synchronized", "up to date") and len(got) == 2, (r1, r2, r3, got))
        shutil.copy(up / "p71.png", clones["username34577"] / "research" / "leak.png")
        check("7b the guard refuses media in the private repo; nothing committed", ub.intel("sync", out=quiet) == "guard failed")
        (clones["username34577"] / "research" / "leak.png").unlink()
        os.environ["STUDIO_INTEL"] = str(tmp / "intel")

        # 8. unsupported / failed mobile attachments
        ctx = hook(ri, {"prompt": "[2 attachments did not arrive] what is this game?", "session_id": "s3"})
        check("8 attachments that did not arrive are reported (ask to resend)", "did not arrive" in ctx and "resend" in ctx, ctx)
        ctx = hook(ri, {"prompt": f'@"{up / "missing.mp4"}" look', "session_id": "s3"})
        check("8 a path that is not there is reported, not invented", "1 path(s) not found" in ctx, ctx)
        ctx = hook(ri, {"prompt": "[Image #1] which game?", "session_id": "no-cache"})
        check("8 a CLI-pasted image with no file says the duplicate check could not run", "fingerprint pending" in ctx, ctx)
        check("8 a quoted file name in an ordinary prompt is not an attachment",
              hook(ri, {"prompt": 'rename "icon.png" to "logo.png" in the shop', "session_id": "s", "cwd": str(root)}) == "")
        (root / "assets").mkdir()
        blocks(root / "assets" / "logo.png", 9)
        check("8 a path to an image inside the project is not an attachment",
              hook(ri, {"prompt": f"fix the border in {root / 'assets' / 'logo.png'} please", "session_id": "s", "cwd": str(root)}) == "")
        ctx = hook(ri, {"prompt": f"{a} what game is this", "session_id": "s", "cwd": str(root)})
        check("8 a file dragged in from outside the project (plain path) is an attachment", "Media attached: 1 image" in ctx, ctx)
        (up / "notes.pdf").write_bytes(b"%PDF-1.4")
        check("8 a non-media attachment does not trigger research", hook(ri, {"prompt": f'@"{up / "notes.pdf"}" summarise', "session_id": "s"}) == "")

        # 9. interrupted analysis
        c = blocks(up / "c.png", 55)
        ub.scaffold(owner_note, "@creatorC", [str(c)], out=quiet)  # session dies before the row is filled
        todo = ub.incomplete(out=quiet)
        r = ub.classify([c])[0]
        check("9 the unfilled row is found and the image reported 'incomplete' (resume, don't redo)",
              len(todo) == 1 and r["class"] == "incomplete", (todo, r))
        check("9 a rerun adds no second row", ub.scaffold(owner_note, "@creatorC", [str(c)], out=quiet) == 0)
        fill(owner_note)
        check("9 once filled it is no longer incomplete", ub.incomplete(out=quiet) == [])

        # 10. concurrent contributions on two branches (real git)
        g = tmp / "gitrepo"
        (g / "research" / "TikTok Notes").mkdir(parents=True)
        git(g, "init", "-q", "-b", "main")
        (g / "research" / "README.md").write_text("x\n")
        git(g, "add", "-A")
        git(g, "commit", "-q", "-m", "base")
        d = blocks(up / "d.png", 66)
        for dev in ("username34577", "djacheta"):
            git(g, "checkout", "-q", "-b", f"task-{dev}", "main")
            os.environ["STUDIO_DEVELOPER"] = dev
            ub.NOTE_DIRS = [g / "research" / "TikTok Notes"]
            ri.ROOT = g
            n = g / "research" / "TikTok Notes" / f"screenshots-{day}-{dev}.md"
            ub.scaffold(n, "@creatorD", [str(d)], out=quiet)  # the same image, unaware of each other
            fill(n)
            git(g, "add", "-A")
            git(g, "commit", "-q", "-m", dev)
        git(g, "checkout", "-q", "main")
        m1 = git(g, "merge", "-q", "--no-edit", "task-username34577")
        m2 = git(g, "merge", "-q", "--no-edit", "task-djacheta")
        check("10 per-contributor batch notes merge without conflicts", m1.returncode == 0 and m2.returncode == 0, m2.stdout + m2.stderr)
        probs = ub.audit(out=quiet)
        check("10 the duplicate researched row from the concurrent work is caught by audit (CI)", len(probs) == 1, probs)
        dn = g / "research" / "TikTok Notes" / f"screenshots-{day}-djacheta.md"
        sha = ub.FP.search(dn.read_text(encoding="utf-8")).group(1)
        lines = [ln.replace("|  |", f"| exact:{sha[:12]} |", 1) if sha in ln else ln for ln in dn.read_text(encoding="utf-8").splitlines()]
        dn.write_text("\n".join(lines) + "\n", encoding="utf-8")
        check("10 after turning the later row into a cross-reference, audit is clean", ub.audit(out=quiet) == [])

        # 11/12. retrieval of the other developer's research at session start
        ub.NOTE_DIRS = [notes, games]
        ri.ROOT = root
        rows = ub.recent(7, out=quiet)
        who = {r["contributor"] for r in rows}
        check("12 recent() shows both developers' contributions with notes", {"username34577", "djacheta"} <= who, rows)
        lines = ri.shared_lines()
        check("12 the session hook tells each Claude what the other developer added", any("djacheta:" in x for x in lines), lines)
        check("12 the session hook warns that private notes are not shared yet", any("NOT shared" in x for x in lines), lines)
        hits = ri.search("unreleased mechanic shop layout", limit=20)
        check("12 consult searches the private notes on this PC", any(h["kind"] == "private" for h in hits), [h["path"] for h in hits][:5])

        check("privacy: no upload file name or temp path in any public note",
              not any(str(up) in p.read_text(encoding="utf-8") or "a.png" in p.read_text(encoding="utf-8")
                      for p in list(notes.glob("*.md")) + list(games.glob("*.md"))))
    finally:
        remove_tree(tmp)
        check("temp folder removed", not tmp.exists())
    fails, skips = results.count("FAIL"), results.count("SKIP")
    print(f"\n{len(results) - fails - skips}/{len(results)} passed, {skips} skipped, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
