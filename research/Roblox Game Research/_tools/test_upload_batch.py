#!/usr/bin/env python3
"""Self-test for upload_batch.py. Temporary folders only: never reads real media, never writes the repo.

    python "research/Roblox Game Research/_tools/test_upload_batch.py"

Image checks need Pillow; without it they are reported as SKIP (not as passes).
"""
import os
import random
import shutil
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
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        check("temp folder removed", not tmp.exists())
    fails, skips = results.count("FAIL"), results.count("SKIP")
    print(f"\n{len(results) - fails - skips}/{len(results)} passed, {skips} skipped, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
