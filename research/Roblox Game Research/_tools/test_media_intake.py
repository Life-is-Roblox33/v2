#!/usr/bin/env python3
"""Self-test for media_intake.py. Uses temporary folders only: never reads real media, never writes the repo.

    python "research/Roblox Game Research/_tools/test_media_intake.py"

Perceptual-hash checks need Pillow; without it they are reported as SKIP (not as passes).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
SCRIPT = TOOLS / "media_intake.py"
results = []


def check(name, ok, detail=""):
    results.append((name, "PASS" if ok else "FAIL"))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"\n      {detail}" if detail and not ok else ""))


def skip(name, why):
    results.append((name, "SKIP"))
    print(f"SKIP  {name} ({why})")


def run(env, *args):
    e = dict(os.environ, **env)
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=e, timeout=300)


def reg_of(intake):
    return json.loads((intake / "_state" / "registry.json").read_text(encoding="utf-8"))


def snapshot(d):
    return {str(p.relative_to(d)): p.stat().st_mtime_ns for p in d.rglob("*") if p.is_file()}


def make_image(path, seed=0, size=(320, 200), crop=None, quality=None):
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (320, 200), (30, 30, 60))
    dr = ImageDraw.Draw(im)
    for i in range(12):
        x = (i * 53 + seed * 97) % 300
        y = (i * 31 + seed * 41) % 180
        dr.rectangle([x, y, x + 40, y + 25], fill=((i * 40 + seed * 70) % 255, (i * 90) % 255, 200 - i * 10))
    if crop:
        im = im.crop(crop)
    im = im.resize(size)
    path.parent.mkdir(parents=True, exist_ok=True)
    if quality:
        im.save(path, "JPEG", quality=quality)
    else:
        im.save(path)


def main():
    try:
        import PIL  # noqa: F401
        have_pil = True
    except ImportError:
        have_pil = False
    tmp = Path(tempfile.mkdtemp(prefix="intake-test-"))
    intake, src = tmp / "Roblox Media Intake", tmp / "Captures"  # real default name: catches path-based relevance
    env = {"ROBLOX_MEDIA_INTAKE": str(intake), "MEDIA_INTAKE_FAKE_PHONE": "none", "MEDIA_INTAKE_MIN_FREE_GB": "0.001"}
    try:
        # --- setup and refusal inside a git work tree
        r = run(env, "init")
        check("init creates the category folders", r.returncode == 0 and (intake / "Android Screenshots").is_dir()
              and (intake / "Duplicate Candidates").is_dir(), r.stdout + r.stderr)
        r2 = run(env, "init")
        check("init is idempotent", r2.returncode == 0)
        (tmp / "fakerepo" / ".git").mkdir(parents=True)
        r = run(dict(env, ROBLOX_MEDIA_INTAKE=str(tmp / "fakerepo" / "intake")), "init")
        check("intake inside a git work tree is refused (public repo)", r.returncode != 0 and "refused" in (r.stdout + r.stderr)
              and not (tmp / "fakerepo" / "intake").exists())
        # sources: only our temp source folder
        (intake / "_state" / "sources.json").write_text(json.dumps([{"path": str(src), "filter": "all"},
                                                                     {"path": str(tmp / "Downloads"), "filter": "roblox"}]))
        src.mkdir()
        (tmp / "Downloads").mkdir()
        (src / "Roblox 2026-01-02 10-00-00.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42" + os.urandom(4096))
        (src / "notes.md").write_text("Grow a Garden shop restocks every five minutes and the seed list rotates " * 20)
        (tmp / "Downloads" / "holiday_photo.png").write_bytes(b"not roblox")
        (tmp / "Downloads" / "roblox-skills.zip").write_bytes(b"PK\x03\x04" + b"z" * 100)

        r = run(env, "scan")
        reg = reg_of(intake)
        paths = [p for v in reg.values() for p in v["paths"]]
        check("scan registers files from sources", r.returncode == 0 and len(reg) == 3, r.stdout + r.stderr + str(paths))
        check("'roblox' filter skips unrelated personal files", not any("holiday_photo" in p for p in paths))
        check("everything defaults to private", all(v["class"] == "private" for v in reg.values()))
        check("filename evidence marks Roblox captures", any(v["relevance"] == "roblox" and v["kind"] == "video" for v in reg.values()))
        before_src = snapshot(src)

        # --- repeated runs are idempotent and read nothing new
        r = run(env, "scan")
        check("repeated scan hashes nothing (incremental cache)", "0 file(s) hashed" in r.stdout, r.stdout)
        check("repeated scan creates no new entries", len(reg_of(intake)) == 3)
        check("source files are never modified", snapshot(src) == before_src)

        # --- exact duplicate, renamed copy, moved file
        shutil.copy2(src / "notes.md", src / "notes renamed.md")
        run(env, "scan")
        reg = reg_of(intake)
        dup = [v for v in reg.values() if len(v["paths"]) == 2]
        check("renamed exact copy joins the same entry", len(reg) == 3 and len(dup) == 1, json.dumps(reg)[:400])
        (src / "sub").mkdir()
        shutil.move(str(src / "notes renamed.md"), str(src / "sub" / "notes renamed.md"))
        run(env, "scan")
        reg = reg_of(intake)
        e = next(v for v in reg.values() if v["kind"] == "doc")
        check("moved file is followed, old path dropped", any("sub" in p for p in e["paths"]) and
              not any(p.endswith("notes renamed.md") and "sub" not in p for p in e["paths"]), str(e["paths"]))

        # --- exact duplicates inside the intake move to Duplicate Candidates (never deleted)
        a = intake / "PC Screenshots" / "shot.png"
        a.write_bytes(b"\x89PNG same bytes")
        (intake / "Pending Analysis" / "shot copy.png").write_bytes(b"\x89PNG same bytes")
        r = run(env, "scan")
        dups = list((intake / "Duplicate Candidates").iterdir())
        check("intake duplicate moved, not deleted", len(dups) == 1 and a.exists(), r.stdout)
        run(env, "scan")
        e = next((v for v in reg_of(intake).values() if any(p.endswith("shot.png") for p in v["paths"])), {"paths": []})
        check("moved duplicate stays visible in the registry", len(e["paths"]) == 2 and len(list((intake / "Duplicate Candidates").iterdir())) == 1,
              str(e["paths"]))

        # --- updated documentation: same path, new content
        (src / "notes.md").write_text("Grow a Garden shop restocks every five minutes and the seed list rotates " * 20 + " plus weather events")
        run(env, "scan")
        reg = reg_of(intake)
        sup = [v for v in reg.values() if v.get("superseded_by")]
        check("edited file records the old content as superseded", len(sup) == 1, json.dumps(reg)[:400])
        rep = run(env, "report")
        audit = (intake / "_reports" / "Duplicate Audit.md").read_text(encoding="utf-8")
        check("near-duplicate text is reported (updated documentation)", "similarity" in audit, audit[:600])
        check("reports are written outside the repo", rep.returncode == 0 and (intake / "_reports" / "Storage.md").exists())

        # --- near-duplicate screenshots: resized, recompressed, cropped
        if have_pil:
            make_image(src / "base.png", seed=1)
            make_image(src / "resized.png", seed=1, size=(160, 100))
            make_image(src / "recompressed.jpg", seed=1, quality=35)
            make_image(src / "cropped.png", seed=1, crop=(10, 6, 310, 194), size=(300, 188))
            make_image(src / "different.png", seed=7)
            run(env, "scan")
            run(env, "report")
            audit = (intake / "_reports" / "Duplicate Audit.md").read_text(encoding="utf-8")
            near_lines = [ln for ln in audit.splitlines() if ln.startswith("- image")]
            hit = lambda n: any("base.png" in ln and n in ln for ln in near_lines)  # noqa: E731
            check("resized screenshot detected as near duplicate", hit("resized.png"), "\n".join(near_lines))
            check("recompressed screenshot detected as near duplicate", hit("recompressed.jpg"), "\n".join(near_lines))
            check("cropped screenshot detected as near duplicate", hit("cropped.png"), "\n".join(near_lines))
            check("a different screenshot is not a near duplicate", not any("different.png" in ln for ln in near_lines),
                  "\n".join(near_lines))
            check("near duplicates are never moved or deleted", (src / "resized.png").exists() and (src / "cropped.png").exists())
        else:
            for n in ("resized", "recompressed", "cropped", "different", "near-dups untouched"):
                skip(f"near duplicate screenshot: {n}", "Pillow not installed")

        # --- large recording: quick fingerprint, copy confirmed by full hash
        big = src / "Roblox big.mp4"
        with open(big, "wb") as f:
            f.write(os.urandom(1 << 20))
            f.seek(70 * (1 << 20))
            f.write(b"end")
        r = run(env, "scan")
        reg = reg_of(intake)
        q = [k for k in reg if k.startswith("qfp:")]
        check("large recording gets a quick fingerprint (not a full read)", len(q) == 1, str(list(reg)))
        shutil.copyfile(big, src / "Roblox big copy.mp4")
        run(env, "scan")
        reg = reg_of(intake)
        e = next(v for v in reg.values() if v["bytes"] == big.stat().st_size)
        check("copy of a large recording is grouped as an exact duplicate", len(e["paths"]) == 2, str(e))

        # --- same quick fingerprint, different content: split after a full-hash check
        def sampled_same(path, marker):
            size = 70 * (1 << 20)
            with open(path, "wb") as f:
                f.truncate(size)
                f.seek(10 * (1 << 20))  # outside the three 4 MB samples (start, middle, end)
                f.write(marker)
        sampled_same(src / "pack_a.zip", b"A")
        sampled_same(src / "pack_b.zip", b"B")
        run(env, "scan")
        reg = reg_of(intake)
        ab = [v for v in reg.values() if any(p.endswith(("pack_a.zip", "pack_b.zip")) for p in v["paths"])]
        check("different files with equal quick fingerprints are split by full hash", len(ab) == 2 and
              all(len(v["paths"]) == 1 for v in ab), json.dumps([v["paths"] for v in ab]))
        r = run(env, "scan")
        check("confirmed full hashes are not recomputed", "0 file(s) hashed" in r.stdout, r.stdout)

        # --- files in the intake are not 'roblox' just because the folder is named Roblox Media Intake
        (intake / "Pending Analysis" / "IMG_2041.jpg").write_bytes(b"\xff\xd8 personal photo bytes")
        run(env, "scan")
        e = next(v for v in reg_of(intake).values() if any(p.endswith("IMG_2041.jpg") for p in v["paths"]))
        check("intake file without Roblox evidence needs a relevance check", e["relevance"] == "unknown", e["relevance"])

        # --- interrupted analysis resumes
        for i in range(30):
            (src / f"Roblox clip {i}.txt").write_text(f"clip {i} unique content {os.urandom(8).hex()}")
        r = run(env, "scan", "--max-files", "10")
        check("bounded scan stops early and says so", r.returncode == 3 and "resume" in r.stdout, r.stdout)
        n1 = len(reg_of(intake))
        r = run(env, "scan")
        n2 = len(reg_of(intake))
        check("next scan resumes and finishes", r.returncode == 0 and n2 == n1 + 20, f"{n1} -> {n2}: {r.stdout}")

        # --- insufficient disk space blocks imports
        r = run(dict(env, MEDIA_INTAKE_FAKE_FREE_BYTES=str(1 << 30), MEDIA_INTAKE_MIN_FREE_GB="10"), "phone", "--import")
        if os.name == "nt":
            # no phone in tests: the space check comes after detection, so test ensure_space directly
            pass
        sys.path.insert(0, str(TOOLS))
        os.environ.update(dict(env, MEDIA_INTAKE_FAKE_FREE_BYTES=str(1 << 30), MEDIA_INTAKE_MIN_FREE_GB="10"))
        import media_intake as mi

        try:
            mi.ensure_space(intake, 0)
            check("low disk space refuses imports", False)
        except SystemExit as ex:
            check("low disk space refuses imports", "refused" in str(ex), str(ex))
        os.environ.pop("MEDIA_INTAKE_FAKE_FREE_BYTES")

        # --- missing phone connection: clear manual instructions, no crash, nothing imported
        r = run(env, "phone")
        out = r.stdout + r.stderr
        check("missing phone: reports not connected with manual steps", r.returncode == 2 and "File transfer" in out
              and ("not connected" in out or "unsupported" in out), out)
        check("missing phone: nothing imported", not any((intake / "Android Screenshots").iterdir()))
        reg_now = reg_of(intake)
        some = next(v for v in reg_now.values() if v["paths"])
        check("phone pre-check knows registered name+size", f"{Path(some['paths'][0]).name.lower()}|{some['bytes']}" in mi.known_name_sizes())
        script = mi.phone_script("Pixel's phone", "Internal storage", "DCIM/Screenshots", intake / "Android Screenshots",
                                 "2026-11-01", True, intake / "_state" / "phone-known.txt", "roblox")
        check("phone script filters Roblox names and skips known files before copying",
              "-notmatch 'roblox'" in script and "$skip -contains" in script and script.index("$skip") < script.index("CopyHere"))
        check("phone script quotes names with apostrophes", "'Pixel''s phone'" in script)
        if os.name == "nt":
            ps = ("$e=$null; [void][System.Management.Automation.Language.Parser]::ParseInput([Console]::In.ReadToEnd(),"
                  "[ref]$null,[ref]$e); $e.Count")
            r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], input=script, capture_output=True, text=True)
            check("generated phone script parses in Windows PowerShell", r.stdout.strip() == "0", r.stdout + r.stderr)
        else:
            skip("generated phone script parses in Windows PowerShell", "not Windows")

        # --- private information and the public repo
        k = next(k for k, v in reg_of(intake).items() if v["kind"] == "doc")
        r = run(env, "promote", k, "--game", "Grow a Garden")
        check("promote refuses private items (public repo)", r.returncode != 0 and "refused" in (r.stdout + r.stderr))
        img = next((k for k, v in reg_of(intake).items() if v["kind"] == "image" and v["paths"]), None)
        run(env, "mark", img, "--class", "public-safe", "--relevance", "roblox")
        fake_inbox = tmp / "repo_inbox"
        mi.ri.INBOX = fake_inbox  # never write the real repo in a test
        mi.ri.ROOT = tmp
        dest = mi.promote(img, "Grow a Garden", out=lambda *_: None)
        check("promote copies a public-safe image into the research inbox", dest.exists() and dest.name.startswith("Grow a Garden - "))
        check("promote leaves the original in place", any(Path(p).exists() for p in reg_of(intake)[img]["paths"]))

        # --- registry corruption recovery
        (intake / "_state" / "registry.json").write_text("{ broken json")
        r = run(env, "status", "--json")
        try:
            items = json.loads(r.stdout)["items"]
        except Exception:
            items = None
        check("corrupt registry falls back to the previous good copy", items and items > 10, r.stdout + r.stderr)

        # --- concurrent runs (two developers' tools, or hook + manual) are serialized
        (intake / "_state" / ".lock").write_text("999 now")
        r = run(env, "scan")
        check("a second concurrent run is refused while the lock is held", r.returncode != 0 and "busy" in (r.stdout + r.stderr))
        (intake / "_state" / ".lock").unlink()
        r = run(env, "scan")
        check("runs again once the lock is released", r.returncode == 0, r.stdout + r.stderr)

        # --- a locked/vanishing file is skipped, the scan finishes, and it is retried next run
        (src / "Roblox recording in progress.mp4").write_bytes(b"\x00" * 1000)
        real_fp = mi.fingerprint

        def locked(p, size, reg):
            if "in progress" in p.name:
                raise PermissionError("being written")
            return real_fp(p, size, reg)
        mi.fingerprint = locked
        try:
            res = mi.scan(out=lambda *_: None)
        finally:
            mi.fingerprint = real_fp
        check("locked file is skipped without stopping the scan", res["complete"] and len(res["skipped"]) == 1, str(res))
        res = mi.scan(out=lambda *_: None)
        check("skipped file is picked up on the next run", res["hashed"] >= 1 and not res["skipped"], str(res))

        # --- typos in mark values are refused (they would drop items from every counter)
        r = run(env, "mark", img, "--relevance", "Roblox")
        check("mark refuses an unknown relevance value", r.returncode != 0 and "must be one of" in (r.stdout + r.stderr))

        # --- status is cheap and read-only
        before = snapshot(intake)
        r = run(env, "status")
        check("status reads only", r.returncode == 0 and snapshot(intake) == before and "media intake:" in r.stdout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        check("temp folder removed", not tmp.exists())
    fails = sum(1 for _, s in results if s == "FAIL")
    skips = sum(1 for _, s in results if s == "SKIP")
    print(f"\n{len(results) - fails - skips}/{len(results)} passed, {skips} skipped, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
