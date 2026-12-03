#!/usr/bin/env python3
"""Screenshots and videos uploaded straight into a Claude chat (phone or PC), checked against earlier research.

Built on media_intake.py (same SHA-256, same dHash, same local registry): this is not a second intake. The
images never enter the repo (it is public). Only their fingerprints and Claude's written findings do.

    python upload_batch.py scan <image or folder>...        # classify every image against earlier research
    python upload_batch.py scaffold --note <research note> --creator @x <image>...   # add rows for new images only
    python upload_batch.py subjects [--creator @x]           # earlier rows to compare subjects against
    python upload_batch.py pending                           # PC: cited screenshots missing from the local intake
    python upload_batch.py frames <video> [--max 40] [--scene 0.3]   # timestamped frames + coverage.json (scratch)
    python upload_batch.py attachments [--json] < hook-event.json    # what a prompt attached (the hook uses this)
    python upload_batch.py incomplete                        # rows left unfilled by an interrupted analysis
    python upload_batch.py audit                             # one researched row per fingerprint across notes (CI)
    python upload_batch.py recent [--days 7]                 # research added lately, by contributor
    python upload_batch.py intel init|status|link            # private studio-intel notes (local until approved)

scaffold writes PRIVATE studio-intel notes by default (competitive research); --public (class public-safe only) writes a v2 note.
scaffold options: --contributor <login> (default: STUDIO_DEVELOPER, then the cached GitHub login),
  --source "chat upload" | "phone" | "PC", --class public-safe|private|confidential, --analysis full|partial|frames:<n>,
  --private (write the note into the private studio-intel folder instead of the public repo).

Four classes (scan):
  exact     same SHA-256 as a screenshot cited in a note, a filed repo media file, or the local intake
  similar   dHash within 6 of 64 bits (re-saves, resizes, crops, recolours, other screenshot of the same frame)
  new       neither; may still show the same subject from another view: hashes cannot see that (measured on
            the 2026-12-01 batch: same-scene pairs scored dHash 27, unrelated pairs median 28). Claude compares
            its description with `subjects` and records `same-subject:<sha256 prefix>` in the row by hand.
  in-batch  the same checks between the images of this upload
  incomplete  already has a row, but the row was never filled (an interrupted analysis): resume it, don't add one
Videos: exact by SHA-256 (and the quick fingerprint of big recordings in the local intake); similar when the aligned
  video fingerprint (12 frame dHashes, media_intake.video_fp) is within 8 bits; overlap when half its frames appear in
  an earlier video (trims, highlight cuts: look before calling it a duplicate).

Fingerprints live in research notes as `sha256:<64 hex> dhash:<16 hex>`, which is how a later upload, the other
developer and their Claude find them. A personal screenshot (own profile, messages, location) gets no row: leave
it out of `scaffold` and keep it only in the local intake.
"""
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import media_intake as mi  # noqa: E402
import research_index as ri  # noqa: E402

NOTE_DIRS = [ri.ROOT / "research" / "TikTok Notes", ri.SECTION / "Games", ri.SECTION]
FP = re.compile(r"sha256:([0-9a-f]{64})(?:\s+dhash:([0-9a-f]{16}))?(?:\s*(?:<!--\s*)?vfp:([0-9a-fx]+))?")
NEAR = mi.NEAR_IMAGE
MEDIA = mi.IMAGE | mi.VIDEO
COLUMNS = "| # | Creator | Subject | Fingerprint | Relation | Outcome |"
PROV_HEADER = "| Date | Contributor | Source | Items | Class | Analysis |"
TEMPLATE = ri.SECTION / "_templates" / "Screenshot Batch.md"
PLACEHOLDERS = ("(subject)", "(outcome)")
CLASSES = ("public-safe", "private", "confidential")
SKIP_NOTES = {"TikTok Research Index.md", "Research Index.md", "Studio Intel.md"}


def intel_root():
    """Private studio-intel notes: STUDIO_INTEL, default ~/GitHub/studio-intel (a sibling of the v2 clone). It
    becomes the clone of the private repo Life-is-Roblox33/studio-intel once the owner creates it; until then it
    is local to one PC and NOT shared with the other developer."""
    return Path(os.environ.get("STUDIO_INTEL") or (Path.home() / "GitHub" / "studio-intel")).expanduser().resolve()


def intel_dirs():
    base = intel_root() / "research"
    return [base / "TikTok Notes", base / "Games", base] if base.exists() else []


def note_files(private=True):
    """Public: the fixed note folders. Private: every note anywhere under studio-intel/research (check_note_path
    accepts any depth there, so the duplicate check, `incomplete` and `recent` must see every depth too)."""
    seen = set()
    groups = [(d, d.glob("*.md")) for d in NOTE_DIRS if d.exists()]
    base = intel_root() / "research"
    if private and base.exists():
        groups.append((base, base.rglob("*.md")))
    for _d, found in groups:
        for p in sorted(found, key=lambda q: q.as_posix()):
            if p.name not in SKIP_NOTES and p.resolve() not in seen:
                seen.add(p.resolve())
                yield p


def own_repo(root):
    """True only if `root` is itself a git repository (has its own .git). git would otherwise walk up and act on
    an enclosing repository (a game repo, a dotfiles home), committing and pushing private notes there."""
    return (Path(root) / ".git").exists()


def is_private_note(path):
    root = intel_root()
    return root == Path(path).resolve() or root in Path(path).resolve().parents


def row_cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_primary(line):
    """A researched row (not a cross-reference written after a concurrent merge: Relation `exact:<sha>`)."""
    cells = row_cells(line)
    return line.lstrip().startswith("|") and not (len(cells) > 4 and cells[4].startswith("exact:"))


def prior(private=True):
    """Every fingerprint cited in research notes: sha256 -> {dhash, vfp, note, row, private, incomplete}.
    Includes the local private studio-intel notes when they exist (they never leave this PC through this tool)."""
    out = {}
    for path in note_files(private):
        priv = is_private_note(path)
        for line in path.read_text(encoding="utf-8").splitlines():
            for sha, dh, vf in FP.findall(line):
                e = out.get(sha)
                if e is None or (not is_primary(e["row"]) and is_primary(line)):
                    e = out[sha] = {"sha256": sha, "dhash": dh, "vfp": vf, "note": path.stem, "row": line.strip(),
                                    "private": priv, "path": path}
                e["dhash"], e["vfp"] = e["dhash"] or dh, e["vfp"] or vf
                e["incomplete"] = any(ph in e["row"] for ph in PLACEHOLDERS)
    return out


def known_files():
    """Repo media registry and (on the PC) the local intake registry: id -> (where, analysed?).
    Ids are sha256 hex, or `qfp:<hex>` for big recordings the intake only quick-fingerprinted."""
    out = {v["sha256"]: (f"repo media {k}", True) for k, v in mi.load_json(ri.REGISTRY, {}).items()}
    reg_path = mi.state_dir() / "registry.json"
    if reg_path.exists():
        for k, e in mi.load_json(reg_path, {}).items():
            key = k[7:] if k.startswith("sha256:") else k if k.startswith("qfp:") else None
            if key:
                out.setdefault(key, ("local intake", e.get("analysis") == "full"))
    return out


def intake_videos():
    """Local intake videos with a perceptual fingerprint: [(id, vfp)]."""
    reg_path = mi.state_dir() / "registry.json"
    reg = mi.load_json(reg_path, {}) if reg_path.exists() else {}
    return [(k, v["video_fp"]) for k, v in reg.items() if (v.get("video_fp") or "")[:1] not in ("", "p")]


def images(args):
    """Image and video files from paths or folders (the name is historical: videos are included)."""
    files = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.suffix.lower() in MEDIA)
        elif p.is_file():
            files.append(p)
        else:
            raise SystemExit(f"not found: {a}")
    return files


def is_video(path):
    return Path(path).suffix.lower() in mi.VIDEO


def fingerprint(path, fast=False):
    """Image: SHA-256 + dHash. Video: SHA-256 (+ the intake's quick fingerprint for big files) + video_fp.
    fast=True skips the video fingerprint (the prompt hook has a few seconds)."""
    if is_video(path):
        size = Path(path).stat().st_size
        return {"kind": "video", "sha256": ri.sha256(path), "dhash": "", "dhashes": [],
                "qfp": mi.quick_fp(path, size) if size > mi.QUICK_LIMIT else "",
                "vfp": "" if fast else (mi.video_fp(path) or "")}
    dh = mi.dhash(path)
    return {"kind": "image", "sha256": ri.sha256(path), "dhash": dh[0] if dh else "", "dhashes": dh or [], "vfp": ""}


def _note_ref(e):
    return f"[[{e['note']}]]" + (" (private, this PC)" if e.get("private") else "")


def classify(files, fast=False):
    """One result per file, in order. Never reads or writes anything but the given files and the notes."""
    old, have = prior(), known_files()
    vids_old = [e for e in old.values() if e.get("vfp")]
    seen, results = [], []
    for i, f in enumerate(files, 1):
        fp = fingerprint(f, fast)
        r = {"label": f"{i:02d}", "file": f.name, **fp, "class": "new", "match": ""}
        same = next((x for x in seen if x["sha256"] == fp["sha256"]), None)
        intake = have.get(fp["sha256"]) or (have.get(fp["qfp"]) if fp.get("qfp") else None)
        if fp["sha256"] in old:
            e = old[fp["sha256"]]
            r["class"], r["match"] = ("incomplete" if e["incomplete"] else "exact"), _note_ref(e)
        elif intake and intake[1]:
            r["class"], r["match"] = "exact", intake[0]
        elif same:
            r["class"], r["match"] = "in-batch exact", same["label"]
        elif fp["kind"] == "video":
            if intake:
                r["match"] = f"{intake[0]} (not analysed yet)"
            if fp["vfp"]:
                near = sorted(((mi.video_distance(fp["vfp"], e["vfp"]), e) for e in vids_old), key=lambda t: (t[0] is None, t[0] or 0))
                near = [t for t in near if t[0] is not None]
                over = sorted(((mi.video_overlap(fp["vfp"], e["vfp"]), e) for e in vids_old), key=lambda t: -t[0])
                local = [(mi.video_distance(fp["vfp"], v), k) for k, v in intake_videos()]
                local = sorted(t for t in local if t[0] is not None)
                batch = [(mi.video_distance(fp["vfp"], x["vfp"]), x) for x in seen if x.get("vfp")]
                batch = sorted((t for t in batch if t[0] is not None), key=lambda t: t[0])
                if near and near[0][0] <= mi.NEAR_VIDEO:
                    r["class"], r["match"] = "similar", f"{_note_ref(near[0][1])} ({near[0][0]} bits)"
                    r["similar_to"] = near[0][1]["sha256"]
                elif over and over[0][0] >= 0.5:
                    r["class"], r["match"] = "overlap", f"{_note_ref(over[0][1])} ({over[0][0]:.0%} of frames)"
                    r["similar_to"] = over[0][1]["sha256"]
                elif batch and batch[0][0] <= mi.NEAR_VIDEO:
                    r["class"], r["match"] = "in-batch similar", f"{batch[0][1]['label']} ({batch[0][0]} bits)"
                elif local and local[0][0] <= mi.NEAR_VIDEO:
                    r["match"] = f"same footage as local intake {local[0][1][:20]} (not analysed yet)"
        else:
            if intake:
                r["match"] = f"{intake[0]} (not analysed yet)"
            near = sorted(((mi.image_distance(fp["dhashes"], [e["dhash"]]), e) for e in old.values() if e["dhash"]),
                          key=lambda t: t[0])
            batch = sorted(((mi.image_distance(fp["dhashes"], x["dhashes"]), x) for x in seen if x["dhashes"]),
                           key=lambda t: t[0])
            if near and near[0][0] <= NEAR:
                r["class"], r["match"] = "similar", f"{_note_ref(near[0][1])} ({near[0][0]} bits)"
                r["similar_to"] = near[0][1]["sha256"]
            elif batch and batch[0][0] <= NEAR:
                r["class"], r["match"] = "in-batch similar", f"{batch[0][1]['label']} ({batch[0][0]} bits)"
        seen.append(r)
        results.append(r)
    return results


COUNTED = ("new", "similar", "overlap", "exact", "incomplete", "in-batch exact", "in-batch similar")


def scan(args, as_json=False, out=print, fast=False):
    res = classify(images(args), fast)
    if as_json:
        out(json.dumps([{k: v for k, v in r.items() if k != "dhashes"} for r in res], indent=1))
        return res
    for r in res:
        out(f"{r['label']}  {r['kind']:5s} {r['class']:16s} sha256:{r['sha256'][:16]}  {r['match']}")
    counts = {c: sum(r["class"] == c for r in res) for c in COUNTED}
    out("summary  " + ", ".join(f"{v} {k}" for k, v in counts.items() if v or k in ("new", "exact")))
    out("next     look at every 'new', 'similar' and 'overlap' file (videos: `frames`); resume 'incomplete' rows; "
        "compare subjects with `subjects --creator`; then `scaffold`")
    return res


def check_note_path(note, private=False):
    """Public notes live under research/ of this repo; private ones under the studio-intel folder (outside it)."""
    note = Path(note).resolve()
    base = (intel_root() / "research") if private else (ri.ROOT / "research").resolve()
    where = "the private studio-intel research/ folder" if private else "research/"
    if note.suffix != ".md" or base not in note.parents:
        raise SystemExit(f"refused: {note} must be a .md note under {where} (images and other files never go in the repo)")
    if not private and is_private_note(note):
        raise SystemExit("refused: that path is the private studio-intel folder; pass --private")
    return note


def developer(explicit=None):
    """Who contributed: --contributor, STUDIO_DEVELOPER, the login cached in .studio-local/developer, then
    `gh api user` (cached). Anything that is not a studio developer is reported as given, never guessed."""
    if explicit:
        return explicit
    if os.environ.get("STUDIO_DEVELOPER"):
        return os.environ["STUDIO_DEVELOPER"]
    cache = ri.ROOT / ".studio-local" / "developer"
    if cache.exists():
        return cache.read_text(encoding="utf-8").strip() or "unknown"
    try:
        r = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True, timeout=10)
        login = r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        login = ""
    if login:
        try:
            cache.parent.mkdir(exist_ok=True)
            cache.write_text(login + "\n", encoding="utf-8")
        except OSError:
            pass
    return login or "unknown"


def add_provenance(lines, row):
    """Append one row to the note's ## Provenance table (created when missing)."""
    hdr = next((i for i, line in enumerate(lines) if line.strip() == PROV_HEADER), None)
    if hdr is None:
        files = next((i for i, line in enumerate(lines) if line.strip() == "## Files"), len(lines))
        lines[files:files] = ["## Provenance", PROV_HEADER, "|---|---|---|---|---|---|", row, ""]
        return
    end = hdr + 2
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    lines[end:end] = [row]


def scaffold(note, creator, args, out=print, contributor=None, source="chat upload", cls="public-safe",
             analysis="full", private=False):
    """Add one row per file whose fingerprint is not in the note yet, plus one provenance row for the batch.
    Idempotent: a second run adds nothing. Videos carry their video fingerprint in an HTML comment."""
    if cls not in CLASSES:
        raise SystemExit(f"refused: --class must be one of {', '.join(CLASSES)}")
    if cls != "public-safe" and not private:
        raise SystemExit(f"refused: {cls} findings never go into the public repo; pass --private (studio-intel)")
    if private and not own_repo(intel_root()):
        raise SystemExit(f"refused: {intel_root()} is not set up yet: run `upload_batch.py intel init` first, so "
                         "private notes land in the clone of the private repo (and reach the other developer)")
    note = check_note_path(note, private)
    if not note.exists():
        note.parent.mkdir(parents=True, exist_ok=True)
        text = TEMPLATE.read_text(encoding="utf-8").replace("{{date}}", mi.now()[:10]).replace("{{title}}", note.stem)
        note.write_text(text, encoding="utf-8")
    text = note.read_text(encoding="utf-8")
    present = {sha for sha, *_ in FP.findall(text)}
    labels = [int(m) for m in re.findall(r"^\|\s*(\d+)\s*\|", text, re.M)]
    nxt = max(labels, default=0) + 1
    rows, added = [], 0
    for r in classify(images(args)):
        if r["sha256"] in present or r["class"] in ("exact", "in-batch exact", "incomplete"):
            why = "already in this note" if r["sha256"] in present else r["class"] + (f" {r['match']}" if r["match"] else "")
            out(f"skip  {r['label']} {why}")
            continue
        rel = f"{'overlap' if r['class'] == 'overlap' else 'similar'}:{r['similar_to'][:12]}" if r.get("similar_to") else ""
        fpc = f"sha256:{r['sha256']} dhash:{r['dhash']}" if r["kind"] == "image" else \
            f"sha256:{r['sha256']}" + (f" <!-- vfp:{r['vfp']} -->" if r["vfp"] else "")
        subject = "(subject)" if r["kind"] == "image" else "(subject) video"
        rows.append(f"| {nxt:02d} | {creator} | {subject} | {fpc} | {rel} | (outcome) |")
        present.add(r["sha256"])
        nxt += 1
        added += 1
    if rows:
        lines = text.splitlines()
        hdr = next((i for i, line in enumerate(lines) if line.strip() == COLUMNS), None)
        if hdr is None:
            lines += ["", "## Files", COLUMNS, "|---|---|---|---|---|---|"]
            end = len(lines)
        else:
            end = hdr + 2
            while end < len(lines) and lines[end].startswith("|"):
                end += 1
        lines[end:end] = rows
        add_provenance(lines, f"| {mi.now()[:10]} | {developer(contributor)} | {source} | {added} | {cls} | {analysis} |")
        note.write_text("\n".join(lines) + "\n", encoding="utf-8")
    where = " (private studio-intel: shared by `intel sync`, and at session start/end)" if private else ""
    out(f"{added} row(s) added to {note.name}{where}; fill Subject and Outcome, add same-subject:<sha> where you saw one")
    return added


# --------------------------------------------------------------------------- videos
def probe(path):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                            "-of", "json", str(path)], capture_output=True, text=True, timeout=60)
        d = json.loads(r.stdout or "{}")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return {}
    st = d.get("streams", [])
    v = next((x for x in st if x.get("codec_type") == "video"), {})
    try:  # streamed/phone webm and mkv report "N/A"
        dur = float((d.get("format") or {}).get("duration") or 0)
    except ValueError:
        dur = 0.0
    return {"duration_s": dur, "width": v.get("width"),
            "height": v.get("height"), "audio": any(x.get("codec_type") == "audio" for x in st)}


def scene_times(path, threshold):
    try:
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-vf", f"select='gt(scene,{threshold})',showinfo",
                            "-an", "-f", "null", "-"], capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [float(t) for t in re.findall(r"pts_time:([0-9.]+)", r.stderr)]


def frames(video, out_dir=None, max_frames=40, scene=0.3, out=print):
    """Timestamped frames for Claude to look at: evenly spaced frames plus scene changes (cuts, menus opening,
    rewards popping), written OUTSIDE the repo (default: the local intake's _state/frames/<sha>/) with a
    coverage.json that states exactly what was and wasn't inspected. Audio is detected, never transcribed here."""
    video = Path(video)
    if not mi.ffmpeg_ok():
        raise SystemExit("ffmpeg is not installed: only metadata can be inspected (say so: analysis 'metadata')")
    info = probe(video)
    dur = info.get("duration_s") or 0
    if dur <= 0:
        raise SystemExit(f"ffprobe could not read a duration from {video.name}")
    sha = ri.sha256(video)
    dest = Path(out_dir) if out_dir else mi.state_dir() / "frames" / sha[:16]
    dest = dest.resolve()
    if dest == ri.ROOT.resolve() or ri.ROOT.resolve() in dest.parents:
        raise SystemExit("refused: frames go to a scratch folder outside the repo (the repo is public)")
    dest.mkdir(parents=True, exist_ok=True)
    even_n = max(4, min(max_frames // 2, int(dur // 3) + 1))
    even = [round(dur * (i + 0.5) / even_n, 2) for i in range(even_n)]
    cuts = []
    for t in scene_times(video, scene):  # the first frame after each cut, one per 0.5 s burst
        t = round(min(t + 0.1, dur - 0.05), 2)
        if (not cuts or t - cuts[-1] > 0.5) and all(abs(t - e) > 0.25 for e in even):
            cuts.append(t)
    cuts = cuts[: max(0, max_frames - even_n)]
    shots = sorted([(t, "even") for t in even] + [(t, "scene change") for t in cuts])
    done = []
    for t, why in shots:
        f = dest / f"t{t:08.2f}s.jpg"
        if not f.exists():
            try:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                                "-vf", "scale='min(960,iw)':-2", "-q:v", "4", str(f)], capture_output=True, timeout=120)
            except (OSError, subprocess.TimeoutExpired):
                pass  # that frame is missing from coverage.json, which is what gets reported
        if f.exists():
            done.append({"t": t, "file": f.name, "why": why})
    cov = {"video_sha256": sha, "duration_s": round(dur, 2), "size": [info.get("width"), info.get("height")],
           "frames": done, "even_every_s": round(dur / even_n, 2), "scene_threshold": scene,
           "audio": "present, not transcribed (no speech-to-text here)" if info.get("audio") else "none",
           "completeness": f"frames:{len(done)} ({len(even)} even every {dur / even_n:.1f}s + {len(done) - len(even)} "
                           f"scene changes over {dur:.0f}s); motion between frames and audio not inspected"}
    (dest / "coverage.json").write_text(json.dumps(cov, indent=1) + "\n", encoding="utf-8")
    out(f"{len(done)} frame(s) in {dest}")
    out(f"analysis label for the note: frames:{len(done)}  ({cov['completeness']})")
    return cov, dest


# --------------------------------------------------------------------------- chat attachments (hook)
QUOTED = re.compile(r'@"([^"\n]+)"')
AT_PATH = re.compile(r'(?:^|\s)@((?:[A-Za-z]:)?[\\/][^\s"]+|[^\s"@]+[\\/][^\s"]+)')
BARE = re.compile(r'(?:^|[\s(])((?:[A-Za-z]:\\|/)[^\s"<>|]+\.(?:' + "|".join(sorted(e[1:] for e in MEDIA)) + r'))(?=$|[\s),.;])', re.I)
PASTED = re.compile(r"\[Image #(\d+)\]")
FAILED = re.compile(r"\[(?:\d+ (?:of \d+ )?)?attachments? did not arrive\]|\[attachment not saved[^\]]*\]|"
                    r"\[A file could not be saved[^\]]*\]|\[a message takes at most \d+ attachments\]")


UPLOAD_DIR = re.compile(r"/(uploads?|attachments?|image-cache)/", re.I)  # where sessions save uploaded files
PRESCAN_BYTES = 400 * 1024 * 1024  # the prompt hook times out at 30 s (15 s in the plugin): hash at most this much


def attachments(prompt, session_id=None, cwd=None):
    """What a user prompt attached, from its text: cloud and app sessions prefix each saved upload as @"<path>";
    the CLI shows a pasted image as [Image #N] (no path in the prompt); dragged files arrive as plain paths."""
    marked = [m.group(1) for m in QUOTED.finditer(prompt)] + [m.group(1) for m in AT_PATH.finditer(prompt)]
    bare = [m.group(1) for m in BARE.finditer(prompt)]
    repo = Path(cwd).resolve() if cwd else None
    media, other, missing, seen = [], [], [], set()
    for p in marked + bare:
        if p in seen:
            continue
        seen.add(p)
        q = Path(p) if Path(p).is_absolute() or not cwd else Path(cwd) / p
        if q.suffix.lower() not in MEDIA:
            if q.is_file() and p in marked:
                other.append(str(q))
            continue
        inside = bool(repo) and (repo == q.resolve() or repo in q.resolve().parents)
        if p not in marked:  # a plain path in the text: only a real file outside the project counts (dragged in)
            if not q.is_file() or inside:
                continue
        elif inside and not UPLOAD_DIR.search(q.resolve().as_posix()):
            continue  # "@assets/ui/shop.png" is an ordinary mention of a project file, not an upload
        (media if q.is_file() else missing).append(str(q))
    pasted = sorted({int(n) for n in PASTED.findall(prompt)})
    cached = []
    if pasted and session_id:
        cache = Path.home() / ".claude" / "image-cache" / str(session_id)
        if cache.is_dir():
            cached = sorted(str(f) for f in cache.iterdir() if f.suffix.lower() in mi.IMAGE and f.stem in {str(n) for n in pasted})
    return {"media": media, "missing": missing, "other": other, "pasted": pasted, "pasted_files": cached,
            "failed": FAILED.findall(prompt)}


def attachment_context(event, budget_s=8.0):
    """Hook text for a prompt that carries media, or '' when it carries none. Pre-scans images (and the SHA-256
    of videos up to 300 MB) so duplicates are known before Claude looks; never writes anything."""
    import time
    att = attachments(str(event.get("prompt", "")), event.get("session_id"), event.get("cwd"))
    if not (att["media"] or att["missing"] or att["pasted"] or att["failed"]):
        return ""
    files = [Path(p) for p in att["media"] + [f for f in att["pasted_files"] if f not in att["media"]]]
    start, lines = time.monotonic(), []
    # pre-scan file by file while the time and byte budgets last; the rest is listed as not pre-scanned, so the
    # hook always answers before its timeout (a killed hook would leave Claude with no media instructions at all)
    scannable, res, used = [], [], 0
    for f in files:
        size = f.stat().st_size
        if (is_video(f) and size > 300 * 1024 * 1024) or used + size > PRESCAN_BYTES or \
                time.monotonic() - start > budget_s:
            continue
        try:
            res += classify([f], fast=True)
            scannable.append(f)
            used += size
        except Exception as e:  # never break the prompt
            lines.append(f"(pre-scan failed for {f.name}: {e}; run `upload_batch.py scan` yourself)")
    nv = sum(is_video(f) for f in files)
    head = (f"Media attached: {len(files) - nv} image(s), {nv} video(s)"
            + (f", {len(att['pasted'])} pasted image(s)" + ("" if att["pasted_files"] else " with no file path") if att["pasted"] else "")
            + (f", {len(att['failed'])} attachment(s) that did not arrive" if att["failed"] else "")
            + (f", {len(att['missing'])} path(s) not found" if att["missing"] else "") + ".")
    lines.insert(0, head + " Studio rule (CLAUDE.md, skill game-research section D): if it is Roblox-related research "
                 "material, run the media research workflow now without being asked; if it is a bug report, an error, "
                 "personal or unrelated, just do what the developer asked (personal media: no row, no fingerprint).")
    for r, f in zip(res, scannable):
        lines.append(f"- {f} -> {r['kind']} {r['class']}" + (f" {r['match']}" if r["match"] else ""))
    for f in files:
        if f not in scannable:
            lines.append(f"- {f} -> not pre-scanned (big file or hook time budget): run `upload_batch.py scan`")
    if any(r["kind"] == "video" for r in res):
        lines.append("Videos were matched by SHA-256 only here; `upload_batch.py scan` adds the video fingerprint, "
                     "`upload_batch.py frames <video>` extracts timestamped frames. Report how much you inspected.")
    if att["pasted"] and not att["pasted_files"]:
        lines.append("Pasted images have no file path here: analyse what you see, but say the duplicate check could "
                     "not run (fingerprint pending), and ask for the file (drag it in) only if it matters.")
    if att["failed"]:
        lines.append("Some attachments did not arrive: say which, and ask the developer to resend them.")
    lines.append("Tool: python \"research/Roblox Game Research/_tools/upload_batch.py\" (scan, frames, scaffold "
                 "--contributor; notes are PRIVATE studio-intel by default, --public only for a general public-safe technique, then " "`intel sync`). Reply in the short 6-line format "
                 "(Research processed / Game / New discoveries / Duplicates / Knowledge / Shared status) and "
                 "claim only what actually succeeded.")
    if time.monotonic() - start > budget_s:
        lines.append("(pre-scan was slow; rerun `scan` for full results)")
    return "\n".join(lines)


# --------------------------------------------------------------------------- interrupted analysis, audit, recent
def incomplete(out=print):
    """Rows that scaffold added but nobody filled: an interrupted analysis. Resume them instead of re-adding."""
    rows = []
    for path in note_files():
        for line in path.read_text(encoding="utf-8").splitlines():
            if FP.search(line) and any(ph in line for ph in PLACEHOLDERS):
                rows.append((path.stem, is_private_note(path), FP.search(line).group(1)[:12]))
    for note, priv, sha in rows:
        out(f"unfinished  [[{note}]]{' (private)' if priv else ''}  sha256:{sha}")
    out(f"{len(rows)} unfinished row(s)")
    return rows


def audit(out=print):
    """Public notes: each fingerprint has at most one researched row. Two developers researching the same image on
    two branches both pass review; the merge then shows two rows, and this check (CI) catches it. Fix: keep the
    fuller row, and turn the other into a cross-reference (Relation `exact:<sha prefix>`) or merge its findings."""
    first, problems = {}, []
    for path in note_files(private=False):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.lstrip().startswith("|") or not is_primary(line):
                continue
            for sha in {s for s, *_ in FP.findall(line)}:
                if sha in first:  # keyed on the full path: same-note duplicates and same-named notes both count
                    where = "twice in" if first[sha] == path else "in"
                    problems.append(f"sha256:{sha[:12]} has researched rows {where} [[{Path(first[sha]).stem}]]"
                                    + ("" if first[sha] == path else f" and [[{path.stem}]]")
                                    + ": keep one, make the other Relation `exact:<sha prefix>`")
                first.setdefault(sha, path)
    for p in problems:
        out(p)
    out(f"audit: {len(first)} fingerprint(s), {len(problems)} duplicate researched row(s)")
    return problems


def recent(days=7, out=print, private=True):
    """Provenance rows from the last `days` days: who added research where. The session hook shows this so each
    developer's Claude knows what the other one contributed."""
    since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    rows = []
    for path in note_files(private):
        lines = path.read_text(encoding="utf-8").splitlines()
        hdr = next((i for i, line in enumerate(lines) if line.strip() == PROV_HEADER), None)
        if hdr is None:
            continue
        for line in lines[hdr + 2:]:
            if not line.startswith("|"):
                break
            c = row_cells(line)
            if len(c) >= 6 and c[0] >= since:
                rows.append({"date": c[0], "contributor": c[1], "note": path.stem, "items": c[3], "class": c[4],
                             "analysis": c[5], "private": is_private_note(path)})
    rows.sort(key=lambda r: r["date"], reverse=True)
    for r in rows:
        out(f"{r['date']}  {r['contributor']:14s} [[{r['note']}]]{' (private)' if r['private'] else ''}  "
            f"{r['items']} item(s), {r['analysis']}")
    if not rows:
        out(f"no research added since {since}")
    return rows


# --------------------------------------------------------------------------- private studio intelligence
INTEL_README = """# studio-intel (private)

Private studio intelligence for Life-is-Roblox33: competitor research with media analysis, reusable unreleased
mechanics, economy and monetization learnings. **Never public.** Remote: the private repository
`Life-is-Roblox33/studio-intel` (created 2026-12-02); `intel init` clones it when you have access.

- Notes only: original media stay in each developer's local media intake, never here.
- Same note formats as v2 `research/` (`upload_batch.py scaffold --private ...`).
- Without a remote this folder exists on one PC only and is **not shared** with the other developer.
"""
INTEL_URL = os.environ.get("STUDIO_INTEL_URL", "https://github.com/Life-is-Roblox33/studio-intel.git")
INTEL_GITIGNORE = "".join(f"*{e}\n" for e in sorted(MEDIA)) + ".obsidian/workspace*.json\n.trash/\n"


def git_out(cwd, *args):
    env = dict(os.environ)
    if Path(cwd).resolve() == intel_root():  # never let git walk up into an enclosing repository
        env["GIT_CEILING_DIRECTORIES"] = str(intel_root().parent)
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=30, env=env)
        return r.returncode, (r.stdout if r.returncode == 0 else r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""


def intel(cmd, out=print):
    root = intel_root()
    if ri.ROOT.resolve() == root or ri.ROOT.resolve() in root.parents:
        raise SystemExit(f"refused: {root} is inside the public repo; set STUDIO_INTEL to a folder outside it")
    if cmd == "init" and not root.exists():
        code, msg = git_out(root.parent if root.parent.exists() else Path.home(), "clone", INTEL_URL, str(root))
        out(f"cloned {INTEL_URL} -> {root}" if code == 0 else
            f"could not clone {INTEL_URL} (no access yet? ask the owner): creating a local-only folder instead")
    elif cmd == "init" and not own_repo(root):
        # the folder exists (e.g. an early `scaffold --private`) but is not a clone: turn it into one in place.
        # Local notes stay; a checkout that would overwrite one stops and is reported, nothing is lost.
        git_out(root, "init", "-b", "main")
        git_out(root, "remote", "add", "origin", INTEL_URL)
        if git_out(root, "fetch", "--quiet", "origin")[0] == 0:
            code, msg = git_out(root, "checkout", "-t", "origin/main")
            out(f"attached {root} to {INTEL_URL}" if code == 0 else
                f"fetched {INTEL_URL}, but local files conflict with it ({msg[:200]}); move them aside and rerun init")
        else:
            git_out(root, "remote", "remove", "origin")
            out(f"could not reach {INTEL_URL} (no access yet? ask the owner): keeping a local-only folder")
    if cmd == "init" and git_out(root, "remote", "get-url", "origin")[0] != 0:  # a clone brings its own layout
        for d in ("research/TikTok Notes", "research/Games"):
            (root / d).mkdir(parents=True, exist_ok=True)
        for name, body in (("README.md", INTEL_README), (".gitignore", INTEL_GITIGNORE),
                           ("research/Studio Intel.md", "# Studio Intel\n\nPrivate research hub. Public hub: the v2 "
                            "repo's `research/Roblox Game Research/Roblox Game Research.md`.\n")):
            if not (root / name).exists():
                (root / name).write_text(body, encoding="utf-8", newline="\n")
        if not (root / ".git").exists():
            git_out(root, "init", "-b", "main")
        code, _ = git_out(root, "remote", "get-url", "origin")
        out(f"studio-intel ready at {root}" + ("" if code == 0 else " (local git, no remote)."))
    if cmd in ("init", "status"):
        if not root.exists():
            out(f"studio-intel: not set up ({root}); `upload_batch.py intel init` creates it locally")
            return {"exists": False}
        notes = sum(1 for _ in (root / "research").rglob("*.md")) if (root / "research").exists() else 0
        code, remote = git_out(root, "remote", "get-url", "origin")
        _, dirty = git_out(root, "status", "--porcelain")
        st = {"exists": True, "notes": notes, "remote": remote if code == 0 else "", "uncommitted": len(dirty.splitlines())}
        if not st["remote"]:
            out(f"studio-intel: {notes} note(s), {st['uncommitted']} uncommitted change(s). NOT synchronized: no remote. "
                f"Run `intel init` in a fresh folder to clone {INTEL_URL} (needs access from the owner); until then "
                "private findings stay on this PC.")
        else:
            git_out(root, "fetch", "--quiet", "origin")
            _, ab = git_out(root, "rev-list", "--left-right", "--count", "HEAD...@{u}")
            out(f"studio-intel: {notes} note(s), {st['uncommitted']} uncommitted; remote {remote}; ahead/behind {ab or '?'}")
        return st
    if cmd in ("pull", "sync"):
        st = _intel_pull_or_sync(root, cmd, out)
        log_intel(cmd, st)
        return st
    if cmd == "link":
        link = ri.ROOT / "studio-intel"
        if not root.exists():
            raise SystemExit("run `intel init` first")
        if link.exists() or link.is_symlink():
            out(f"{link} already exists" + (" (link)" if link.is_symlink() or link.resolve() == root else " (NOT a link: left alone)"))
            return link
        if os.name == "nt":
            subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(root)], check=True, capture_output=True)
        else:
            link.symlink_to(root, target_is_directory=True)
        out(f"linked {link} -> {root} (git-ignored: Obsidian shows it in the same graph, git never commits it)")
        return link
    raise SystemExit("usage: intel init|status|pull|sync|link")


OK_STATES = ("up to date", "synchronized")


def intel_log_path():
    """git-ignored log read by the session-start hook (STUDIO_INTEL_LOG overrides it, e.g. in tests)."""
    return Path(os.environ.get("STUDIO_INTEL_LOG") or (ri.ROOT / ".studio-local" / "intel-sync.log"))


def log_intel(cmd, st):
    """One line per pull/sync, whoever ran it (session start/end hook, hourly task, a person): failures are never
    silent, and the next session start reports them until a later run succeeds."""
    try:
        log = intel_log_path()
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, "a", encoding="utf-8", newline="\n") as f:
            f.write(f"{mi.now()} {os.environ.get('STUDIO_INTEL_TRIGGER', 'manual')} {cmd} {st}\n")
    except OSError:
        pass


def last_intel_failure():
    """The latest logged pull/sync if it failed (and nothing succeeded after it), else None."""
    try:
        lines = intel_log_path().read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    if not lines:
        return None
    last = lines[-1]
    return None if any(last.endswith(" " + s) for s in OK_STATES) else last


def _intel_pull_or_sync(root, cmd, out):
    if cmd == "pull":  # session start: fast-forward only, never merges, never touches local edits
        code, _ = git_out(root, "remote", "get-url", "origin")
        if not root.exists() or code != 0:
            return "no remote"
        _, dirty = git_out(root, "status", "--porcelain", "--untracked-files=no")
        if dirty:
            return "local changes: not pulled (run `intel sync`)"
        code, msg = git_out(root, "pull", "--ff-only", "--quiet")
        return "up to date" if code == 0 else "pull needs `intel sync` (diverged or offline)"
    return intel_sync(root, out)


def intel_sync(root, out=print):
    """Commit this developer's private notes and exchange them with the private repo: guard, commit with explicit
    paths, merge origin/main (never rebase, never force), push. Stops and reports on any conflict."""
    code, remote = git_out(root, "remote", "get-url", "origin")
    if code != 0:
        out("studio-intel: no remote; nothing synchronized (private notes stay on this PC)")
        return "no remote"
    _, dirty = git_out(root, "status", "--porcelain", "--", "research")
    if dirty:
        git_out(root, "add", "--", "research")
        guard = root / "tools" / "guard.py"
        if guard.exists():
            r = subprocess.run([sys.executable, str(guard), "--staged"], cwd=root, capture_output=True, text=True)
            if r.returncode != 0:
                git_out(root, "reset", "-q", "--", "research")
                out("studio-intel: guard refused the change, nothing committed:\n" + r.stdout.strip())
                return "guard failed"
        code, msg = git_out(root, "commit", "-q", "-m", f"research: {mi.now()[:10]} {developer()}")
        if code != 0:
            out(f"studio-intel: commit failed: {msg}")
            return "commit failed"
    _, branch = git_out(root, "rev-parse", "--abbrev-ref", "HEAD")
    branch = branch or "main"
    if git_out(root, "fetch", "--quiet", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")[0] != 0:
        if git_out(root, "ls-remote", "--exit-code", "origin")[0] not in (0, 2):
            out("studio-intel: offline; committed locally, not pushed")
            return "offline"
    if git_out(root, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{branch}")[0] == 0:
        code, msg = git_out(root, "merge", "--no-edit", "--quiet", f"origin/{branch}")
        if code != 0:
            _, unmerged = git_out(root, "diff", "--name-only", "--diff-filter=U")
            git_out(root, "merge", "--abort")
            out("studio-intel: " + (f"merge conflict in {unmerged.replace(chr(10), ', ')}" if unmerged else f"merge failed ({msg})")
                + "; nothing pushed. Resolve by hand.")
            return "conflict" if unmerged else "merge failed"
    code, msg = git_out(root, "push", "--quiet", "-u", "origin", f"HEAD:refs/heads/{branch}")
    out("studio-intel: synchronized" if code == 0 else f"studio-intel: push failed ({msg or 'no detail'})")
    return "synchronized" if code == 0 else "push failed"


def subjects(creator=None, out=print):
    """Earlier rows (subject, note), optionally one creator's: compare what you see against these."""
    rows = []
    for e in prior().values():
        cells = [c.strip() for c in e["row"].strip("|").split("|")]
        if len(cells) >= 3 and (not creator or cells[1].lower() == creator.lower()):
            rows.append((cells[1], cells[2], e["note"], e["sha256"][:12]))
    for c, s, n, h in sorted(rows):
        out(f"{c:20s} {s:45s} [[{n}]] {h}")
    return rows


def pending(out=print):
    """On the PC: screenshots cited in notes whose originals are not in the local intake yet."""
    reg_path = mi.state_dir() / "registry.json"
    reg = mi.load_json(reg_path, {}) if reg_path.exists() else {}
    have = {k[7:] for k in reg if k.startswith("sha256:")}
    missing = [e for e in prior().values() if e["sha256"] not in have and not e.get("private")]
    for e in missing:
        out(f"missing  [[{e['note']}]]  sha256:{e['sha256'][:16]}  {e['row'][:80]}")
    cited = {e["sha256"] for e in prior().values() if not e.get("incomplete")}
    unmarked = [k for k in reg if k[7:] in cited and reg[k].get("analysis") != "full"]
    for k in unmarked:
        out(f"mark     python media_intake.py mark {k[:23]} --relevance roblox --analysis full")
    out(f"{len(missing)} cited screenshot(s) not in {mi.intake_root()}; {len(unmarked)} to mark analysed")
    return missing, unmarked


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    opts = {}
    for flag in ("--note", "--creator", "--contributor", "--source", "--class", "--analysis", "--out", "--max",
                 "--scene", "--days", "--trigger"):
        if flag in rest:
            i = rest.index(flag)
            if i + 1 >= len(rest):
                raise SystemExit(f"{flag} needs a value; see --help")
            opts[flag] = rest[i + 1]
            del rest[i:i + 2]
    flags = {a for a in rest if a in ("--json", "--private", "--public")}
    rest = [a for a in rest if a not in flags]
    if cmd == "scan":
        scan(rest, "--json" in flags)
    elif cmd == "scaffold":
        if "--note" not in opts or "--creator" not in opts:
            raise SystemExit("usage: scaffold --note <note.md> --creator @name [--contributor x] [--public] <file>...")
        # Owner decision 2026-12-01: competitive research is PRIVATE studio intelligence by default (studio-intel).
        # --public is the explicit opt-in for a general, public-safe technique, and goes to v2 through a reviewed PR.
        public = "--public" in flags
        if public and "--private" in flags:
            raise SystemExit("refused: choose --public or --private, not both")
        if public and opts.get("--class", "public-safe") != "public-safe":
            raise SystemExit("refused: --public only takes --class public-safe")
        note = opts["--note"]
        if not public and not Path(note).is_absolute():
            note = str(intel_root() / note)
        scaffold(note, opts["--creator"], rest, contributor=opts.get("--contributor"),
                 source=opts.get("--source", "chat upload"), cls=opts.get("--class", "public-safe" if public else "private"),
                 analysis=opts.get("--analysis", "full"), private=not public)
    elif cmd == "subjects":
        subjects(opts.get("--creator"))
    elif cmd == "pending":
        pending()
    elif cmd == "frames":
        if not rest:
            raise SystemExit("usage: frames <video> [--out DIR] [--max 40] [--scene 0.3]")
        frames(rest[0], opts.get("--out"), int(opts.get("--max", 40)), float(opts.get("--scene", 0.3)))
    elif cmd == "attachments":
        event = json.load(sys.stdin)
        if "--json" in flags:
            print(json.dumps(attachments(str(event.get("prompt", "")), event.get("session_id"), event.get("cwd")), indent=1))
        else:
            print(attachment_context(event) or "no media attached")
    elif cmd == "incomplete":
        incomplete()
    elif cmd == "audit":
        return 1 if audit() else 0
    elif cmd == "recent":
        recent(int(opts.get("--days", 7)))
    elif cmd == "intel":
        if opts.get("--trigger"):  # who ran it, for the sync log (hourly task, hooks)
            os.environ["STUDIO_INTEL_TRIGGER"] = opts["--trigger"]
        res = intel(rest[0] if rest else "status")
        if isinstance(res, str):  # pull / sync report a status: print it, and fail on anything but success
            print(f"studio-intel {rest[0]}: {res}")
            return 0 if res in ("synchronized", "up to date") else 2
    else:
        raise SystemExit(f"unknown command {cmd}; see --help")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
