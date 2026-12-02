#!/usr/bin/env python3
"""Local media intake for Roblox research: discover, fingerprint, deduplicate and stage media OUTSIDE the
public repo. Standard library; Pillow optional (perceptual image hashes); ffmpeg optional (video fingerprints).

    python media_intake.py init                     # create the intake folders (idempotent)
    python media_intake.py scan [--budget 300]      # incremental discovery + hashing of all sources (resumable)
    python media_intake.py storage                  # free space, largest relevant consumers
    python media_intake.py report                   # write local dashboards to <intake>/_reports/
    python media_intake.py status [--json]          # short summary (cheap: reads the registry only)
    python media_intake.py phone [--list | --import] [--since 2026-11-01] [--match roblox]
                                                    # Android over USB (MTP): screenshot/recording folders only,
                                                    # Roblox-named files only by default, known files skipped first
    python media_intake.py mark <id|path> [--relevance roblox|unrelated|unknown] [--game G]
                           [--class public-safe|private|confidential|sensitive] [--analysis none|partial|full] [--note T]
    python media_intake.py promote <id|path> --game G   # copy ONE public-safe image into the repo _inbox/
    python media_intake.py sources [--add DIR [--filter all|roblox]] [--remove DIR]

Where things live (all outside git):
  ROBLOX_MEDIA_INTAKE (default: ~/Roblox Media Intake)
    <category folders>/   files you drop or import; they are the intake's own copies
    _state/registry.json  one entry per distinct content (id = sha256 or quick fingerprint), with every path seen
    _state/scan-cache.json path -> size, mtime, id (so unchanged files are never re-read)
    _state/sources.json   folders to scan, each with a filter
    _reports/             dashboards (contain private paths: never copy them into the public repo)

Safety rules (studio/SECURITY.md, ASSET_POLICY.md):
  - Nothing is ever deleted. Files outside the intake folder are only read, never moved or renamed.
  - Exact duplicates INSIDE the intake folder move to "Duplicate Candidates/" (same rule as research _inbox).
  - Everything is classified "private" until a person marks it otherwise; promote refuses anything else.
  - The intake folder may not be inside a git work tree (the shared repo is public).
  - Similarity is evidence, never a reason to delete: reports propose, people decide.
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import research_index as ri  # noqa: E402  (shared game matching, inbox, registry)

HOME = Path.home()
CATEGORIES = ["Android Screenshots", "Android Recordings", "PC Screenshots", "PC Recordings", "TikTok References",
              "Development Resources", "Pending Analysis", "Processed", "Duplicate Candidates", "Private"]
IMAGE = ri.IMAGE
VIDEO = ri.VIDEO
DOC = {".md", ".txt", ".json", ".csv", ".html", ".pdf"}
CODE = {".lua", ".luau", ".py", ".js", ".ts", ".toml"}
MODEL = {".rbxm", ".rbxmx", ".rbxl", ".rbxlx", ".fbx", ".obj", ".glb", ".gltf", ".blend"}
AUDIO = {".wav", ".mp3", ".ogg", ".flac"}
ARCHIVE = {".zip", ".7z", ".rar"}
ALL_EXT = IMAGE | VIDEO | DOC | CODE | MODEL | AUDIO | ARCHIVE
CLASSES = ["public-safe", "private", "confidential", "sensitive"]
RELEVANCE = ["roblox", "unrelated", "unknown"]
ANALYSIS = ["none", "partial", "full"]
QUICK_LIMIT = 64 * 1024 * 1024  # bigger files get a quick fingerprint first
CHUNK = 4 * 1024 * 1024
NEAR_IMAGE = 6  # dHash Hamming distance (of 64 bits) that counts as a near duplicate
NEAR_TEXT = 0.85  # word-shingle Jaccard similarity for documents and code
ROBLOX_WORDS = re.compile(r"roblox|rbx|luau|rojo|studio|obby|tycoon|simulator|brainrot|grow ?a|steal ?a", re.I)
SKIP_DIRS = {".git", "node_modules", "__pycache__", "_frames", "_state", "_reports", ".obsidian", ".trash"}
LOCK_STALE_S = 2 * 3600


# --------------------------------------------------------------------------- paths and state
def intake_root():
    return Path(os.environ.get("ROBLOX_MEDIA_INTAKE") or (HOME / "Roblox Media Intake")).expanduser().resolve()


def state_dir():
    return intake_root() / "_state"


def inside_git_worktree(p):
    for d in [p] + list(p.parents):
        if (d / ".git").exists():
            return d
    return None


def check_root():
    root = intake_root()
    repo = inside_git_worktree(root)
    if repo:
        raise SystemExit(f"refused: intake folder {root} is inside the git work tree {repo} (the shared repo is public). "
                         "Set ROBLOX_MEDIA_INTAKE to a folder outside any repository.")
    return root


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def load_json(path, default):
    """Load JSON; on corruption fall back to the .prev copy written by save_json (registry recovery)."""
    for cand in (path, path.with_name(path.name + ".prev")):
        if cand.exists():
            try:
                return json.loads(cand.read_text(encoding="utf-8"))
            except ValueError:
                print(f"warning   {cand.name} is corrupt; trying the previous copy", file=sys.stderr)
    return default


def save_json(path, data):
    """Atomic write; keeps the previous good copy as <name>.prev."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    if path.exists():
        try:
            json.loads(path.read_text(encoding="utf-8"))
            shutil.copyfile(path, path.with_name(path.name + ".prev"))
        except ValueError:
            pass  # never overwrite a good .prev with a corrupt file
    os.replace(tmp, path)


class Lock:
    """One intake run at a time (a manual scan and a hook must not write the registry together)."""

    def __init__(self):
        self.path = state_dir() / ".lock"

    def __enter__(self):
        check_root()  # never create _state inside a git work tree
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists() and time.time() - self.path.stat().st_mtime >= LOCK_STALE_S:
            self.path.unlink()  # stale: its run died hours ago
        try:  # atomic: two runs starting together cannot both get it
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise SystemExit(f"busy: another intake run holds {self.path} (delete it if no run is active)")
        with os.fdopen(fd, "w") as f:
            f.write(f"{os.getpid()} {now()}\n")
        return self

    def __exit__(self, *exc):
        try:
            self.path.unlink()
        except OSError:
            pass


# --------------------------------------------------------------------------- sources
def default_sources():
    """Folders to scan. 'roblox' filter = only files whose name looks Roblox-related (folders that also hold
    personal files, e.g. Downloads); 'all' = every supported file (folders that are about capture)."""
    cands = [
        (HOME / "Videos" / "Captures", "all"),  # Xbox Game Bar
        (HOME / "Videos" / "Roblox", "all"),
        (HOME / "Pictures" / "Roblox", "all"),  # Roblox in-game screenshots
        (HOME / "OneDrive" / "Pictures" / "Roblox", "all"),
        (HOME / "Videos" / "NVIDIA", "all"),
        (HOME / "Videos", "roblox"),
        (HOME / "Downloads", "roblox"),
        (HOME / "Desktop", "roblox"),
        (HOME / "OneDrive" / "Desktop", "roblox"),
    ]
    shot = windows_screenshots_dir()
    if shot:
        cands.append((shot, "all"))
    out, seen = [], set()
    for p, f in cands:
        k = str(p).lower()
        if p.is_dir() and k not in seen:
            seen.add(k)
            out.append({"path": str(p), "filter": f})
    return out


def windows_screenshots_dir():
    if os.name != "nt":
        return None
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "(New-Object -ComObject Shell.Application).Namespace('shell:Screenshots').Self.Path"],
                           capture_output=True, text=True, timeout=30)
        p = Path(r.stdout.strip())
        return p if r.stdout.strip() and p.is_dir() else None
    except Exception:
        return None


def load_sources():
    path = state_dir() / "sources.json"
    src = load_json(path, None)
    if src is None:
        src = default_sources()
        save_json(path, src)
    return src


def iter_files(base, flt, max_depth=4):
    base = Path(base)
    if not base.is_dir():
        return
    for dirpath, dirnames, filenames in os.walk(base):
        depth = len(Path(dirpath).relative_to(base).parts)
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".") and depth < max_depth)
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if p.suffix.lower() not in ALL_EXT or name.startswith(".") or name.lower() == "desktop.ini":
                continue
            if flt == "roblox" and not ROBLOX_WORDS.search(str(p.relative_to(base))):
                continue
            yield p


# --------------------------------------------------------------------------- fingerprints
def kind_of(ext):
    for k, s in (("image", IMAGE), ("video", VIDEO), ("doc", DOC), ("code", CODE), ("model", MODEL),
                 ("audio", AUDIO), ("archive", ARCHIVE)):
        if ext in s:
            return k
    return "other"


def full_sha(path):
    return "sha256:" + ri.sha256(path)


def quick_fp(path, size):
    """Size + first, middle and last 4 MB: reads 12 MB of a 3 GB recording instead of all of it."""
    h = hashlib.sha256(str(size).encode())
    with open(path, "rb") as f:
        for off in (0, max(0, size // 2 - CHUNK // 2), max(0, size - CHUNK)):
            f.seek(off)
            h.update(f.read(CHUNK))
    return "qfp:" + h.hexdigest()


def dhash(path):
    """64-bit difference hash of the full image and of its centre 80% (catches mild crops). None without Pillow."""
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        with Image.open(path) as im:
            im = im.convert("L")
            w, h = im.size
            out = []
            for box in ((0, 0, w, h), (w // 10, h // 10, w - w // 10, h - h // 10)):
                small = im.crop(box).resize((9, 8), Image.LANCZOS)
                px = list(small.tobytes())  # mode "L": one byte per pixel
                bits = 0
                for r in range(8):
                    for c in range(8):
                        bits = (bits << 1) | (px[r * 9 + c] > px[r * 9 + c + 1])
                out.append(f"{bits:016x}")
            return out
    except Exception:
        return None


def hamming(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def image_distance(a, b):
    if not a or not b:
        return 99
    return min(hamming(x, y) for x in a for y in b)


def text_shingles(path):
    try:
        raw = path.read_bytes()[:2_000_000]
    except OSError:
        return None, None
    text = raw.decode("utf-8", errors="ignore").lower()
    words = re.findall(r"[a-z0-9_]+", text)
    norm = hashlib.sha256(" ".join(words).encode()).hexdigest()
    sh = sorted({hashlib.md5(" ".join(words[i:i + 5]).encode()).hexdigest()[:8] for i in range(max(1, len(words) - 4))})
    return norm, sh[:4000]


def jaccard(a, b):
    if not a or not b:
        return 0.0
    a, b = set(a), set(b)
    return len(a & b) / len(a | b)


def ffmpeg_ok():
    return ri.ffmpeg_ok()


VIDEO_SAMPLES = 12  # frames per video fingerprint
NEAR_VIDEO = 8  # median per-frame dHash bits (of 64) that counts as the same footage


def video_fp(path, samples=VIDEO_SAMPLES):
    """Perceptual video fingerprint: a 64-bit dHash of `samples` frames spread from 3% to 97% of the duration,
    computed from ffmpeg's 9x8 grey output (no Pillow needed). Concatenated hex, 16 chars per frame, 'x' * 16 for a
    frame ffmpeg could not decode. Survives re-encoding, resizing, bitrate and container changes. A trimmed or
    re-cut clip shifts the sample positions: `video_overlap` catches some of those, not all. None without ffmpeg."""
    if not ffmpeg_ok():
        return None
    dur = ri.video_duration(path)
    if not dur:
        return None
    out = []
    for i in range(samples):
        t = dur * (0.03 + 0.94 * i / max(1, samples - 1))
        try:
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-vf",
                                "scale=9:8:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True, timeout=60)
            px = r.stdout
        except (OSError, subprocess.TimeoutExpired):
            px = b""
        if len(px) != 72:
            out.append("x" * 16)
            continue
        bits = 0
        for y in range(8):
            for x in range(8):
                bits = (bits << 1) | (px[y * 9 + x] > px[y * 9 + x + 1])
        out.append(f"{bits:016x}")
    if all(f == "x" * 16 for f in out):  # nothing decoded: report 'could not read', never store an all-x fingerprint
        return None
    return "".join(out)


def _frames(vfp):
    return [vfp[i:i + 16] for i in range(0, len(vfp or ""), 16)]


def video_distance(a, b):
    """Median per-frame Hamming distance of two aligned video fingerprints (re-encodes of the same footage score
    low). None when they can't be compared."""
    pairs = [(x, y) for x, y in zip(_frames(a), _frames(b)) if "x" not in x and "x" not in y]
    if not pairs or len(_frames(a)) != len(_frames(b)):
        return None
    d = sorted(hamming(x, y) for x, y in pairs)
    return d[len(d) // 2]


def video_overlap(a, b, near=NEAR_VIDEO):
    """Share of a's frames that have a near frame anywhere in b (trimmed clips, highlights cut from a longer
    recording). Evidence only: static menus and loading screens match too, so look before calling it a duplicate."""
    fa = [f for f in _frames(a) if "x" not in f]
    fb = [f for f in _frames(b) if "x" not in f]
    if not fa or not fb:
        return 0.0
    # near-uniform frames (black, loading screens) carry no information
    fa = [f for f in fa if f not in ("0" * 16, "f" * 16)]
    if not fa:
        return 0.0
    return sum(1 for x in fa if min(hamming(x, y) for y in fb) <= near) / len(fa)


# --------------------------------------------------------------------------- relevance
def game_names():
    try:
        return ri.load_games()
    except Exception:
        return {}


def guess_relevance(path, games, rel_to=None):
    """Filename/folder evidence only. 'unknown' means a person or a vision pass must look at it.
    Only the path below its source folder counts: the intake root itself is named "Roblox Media Intake"."""
    try:
        s = str(path.relative_to(rel_to)) if rel_to else path.name
    except ValueError:
        s = path.name
    for name, g in games.items():
        for cand in [name] + g["aliases"]:
            if len(ri.norm(cand)) >= 4 and ri.norm(cand) in ri.norm(path.name):
                return "roblox", name
    if ROBLOX_WORDS.search(s):
        return "roblox", None
    return "unknown", None


# --------------------------------------------------------------------------- scan
def scan(budget_s=300, max_files=None, sources=None, out=print):
    root = check_root()
    ensure_layout(root)
    reg = load_json(state_dir() / "registry.json", {})
    cache = load_json(state_dir() / "scan-cache.json", {})
    # the intake's own category folders (not its root: README, _state and _reports are the tool's files)
    srcs = sources if sources is not None else load_sources() + [
        {"path": str(root / c), "filter": "all", "intake": True} for c in CATEGORIES]
    games = game_names()
    repo_hashes = {v["sha256"]: k for k, v in load_json(ri.REGISTRY, {}).items()}
    start, done, new, seen, skipped = time.time(), 0, 0, set(), []
    complete = True
    for src in srcs:
        for p in iter_files(src["path"], src.get("filter", "all")):
            key = str(p)
            seen.add(key)
            try:
                st = p.stat()
            except OSError:
                continue
            c = cache.get(key)
            if c and c["size"] == st.st_size and c["mtime"] == int(st.st_mtime) and c["id"] in reg:
                e = reg[c["id"]]
                never_tried = e.get("video_fp") in (None, "pending: ffmpeg not installed")  # absent: scanned before video_fp
                if e.get("kind") == "video" and never_tried and ffmpeg_ok():  # ffmpeg arrived after the first scan
                    # 12 ffmpeg seeks per recording: counted against the same time/file budget and checkpointed
                    # like normal hashing, so a big backlog can't overrun the budget or be lost to Ctrl-C
                    if (time.time() - start > budget_s) or (max_files is not None and done >= max_files):
                        complete = False
                        break
                    e["video_fp"] = video_fp(p) or "pending: ffmpeg could not read it"  # tried once, not on every scan
                    done += 1
                    if done % 25 == 0:
                        save_json(state_dir() / "registry.json", reg)
                        save_json(state_dir() / "scan-cache.json", cache)
                continue  # otherwise unchanged since the last run
            if (time.time() - start > budget_s) or (max_files is not None and done >= max_files):
                complete = False
                break
            try:
                entry_id, extra = fingerprint(p, st.st_size, reg)
            except OSError as ex:  # locked (still recording), vanished: skip, retry next run
                skipped.append(f"{p} ({ex.__class__.__name__})")
                continue
            if c and c["id"] != entry_id and c["id"] in reg:  # same path, new content: an updated version
                old = reg[c["id"]]
                if key in old["paths"]:
                    old["paths"].remove(key)
                old["superseded_by"] = entry_id
            e = reg.get(entry_id)
            if not e:
                rel_guess, game = guess_relevance(p, games, None if src.get("intake") else Path(src["path"]))
                e = reg[entry_id] = {"kind": kind_of(p.suffix.lower()), "bytes": st.st_size, "first_seen": now(),
                                     "paths": [], "relevance": rel_guess, "relevance_from": "filename", "game": game,
                                     "class": "private", "analysis": "none", "notes": []}
                new += 1
            e.update({k: v for k, v in extra.items() if v is not None})
            if entry_id.startswith("sha256:") and entry_id[7:] in repo_hashes:
                e["in_repo"] = repo_hashes[entry_id[7:]]
            if key not in e["paths"]:
                e["paths"].append(key)
            if src.get("intake"):
                e["in_intake"] = True
            cache[key] = {"size": st.st_size, "mtime": int(st.st_mtime), "id": entry_id}
            done += 1
            if done % 25 == 0:  # checkpoint: an interrupted run resumes from here
                save_json(state_dir() / "registry.json", reg)
                save_json(state_dir() / "scan-cache.json", cache)
        if not complete:
            break
    if complete:  # forget paths that no longer exist (moved or renamed files keep their entry via the new path)
        for key in [k for k in cache if k not in seen]:
            cid = cache.pop(key)["id"]
            if cid in reg and key in reg[cid]["paths"]:
                reg[cid]["paths"].remove(key)
        for cid in [k for k, v in reg.items() if not v["paths"]]:
            reg[cid]["missing_since"] = reg[cid].get("missing_since") or now()
        for v in reg.values():
            if v["paths"]:
                v.pop("missing_since", None)
    resolve_quick_collisions(reg, cache, skipped)
    # duplicates are moved only after a complete scan: an unreached, edited file may still be listed under old content
    moved = move_intake_duplicates(root, reg, cache, skipped) if complete else []
    save_json(state_dir() / "registry.json", reg)
    save_json(state_dir() / "scan-cache.json", cache)
    save_json(state_dir() / "last-scan.json", {"at": now(), "hashed": done, "new": new, "complete": complete,
                                               "skipped": skipped, "seconds": round(time.time() - start, 1)})
    out(f"scan: {done} file(s) hashed, {new} new, {len(reg)} distinct item(s)"
        + ("" if complete else "  (stopped at the time/file budget: run scan again to resume)"))
    for m in moved:
        out(f"duplicate {m}")
    for s in skipped:
        out(f"skipped   {s}: retried next run")
    return {"hashed": done, "new": new, "complete": complete, "moved": moved, "skipped": skipped}


def fingerprint(p, size, reg):
    ext = p.suffix.lower()
    extra = {}
    if size > QUICK_LIMIT:
        fid = quick_fp(p, size)
        extra["fingerprint"] = "quick (size + 3 x 4 MB)"
    else:
        fid = full_sha(p)
    k = kind_of(ext)
    if k == "image":
        extra["dhash"] = dhash(p)
    elif k in ("doc", "code") and size <= 2_000_000 and ext != ".pdf":
        extra["text_norm"], extra["shingles"] = text_shingles(p)
    elif k == "video":
        extra["video_fp"] = (video_fp(p) or "pending: ffmpeg could not read it") if ffmpeg_ok() else "pending: ffmpeg not installed"
    return fid, extra


def resolve_quick_collisions(reg, cache, skipped):
    """A quick fingerprint shared by several paths is confirmed with a full SHA-256 of each path (once per
    path+size+mtime). Paths whose full hashes differ are split into their own entries: same samples is not
    proof of same content. A single-path quick entry is never fully read."""
    for i in [k for k, v in list(reg.items()) if k.startswith("qfp:") and len(v["paths"]) > 1]:
        e = reg[i]
        confirmed = e.setdefault("path_sha256", {})
        for p in e["paths"]:
            c = cache.get(p, {})
            stamp = f"{c.get('size')}:{c.get('mtime')}"
            if confirmed.get(p, {}).get("stamp") == stamp:
                continue
            try:
                confirmed[p] = {"sha256": full_sha(Path(p)), "stamp": stamp}
            except OSError as ex:
                skipped.append(f"{p} (full hash: {ex.__class__.__name__})")
        groups = {}
        for p in e["paths"]:
            if p in confirmed:
                groups.setdefault(confirmed[p]["sha256"], []).append(p)
        if len(groups) <= 1:
            continue
        keep = max(groups.values(), key=len)
        for sha, paths in groups.items():
            if paths is keep:
                continue
            new_e = {k: v for k, v in e.items() if k not in ("paths", "path_sha256", "notes")}
            new_e.update({"paths": paths, "notes": [f"{now()[:10]} split from {i[:20]}: same quick fingerprint, "
                                                     "different full hash"], "path_sha256": {p: confirmed[p] for p in paths}})
            reg[sha] = new_e
            for p in paths:
                e["paths"].remove(p)
                confirmed.pop(p, None)
                if p in cache:
                    cache[p]["id"] = sha


def unchanged_since_scan(p, cache):
    c = cache.get(p)
    try:
        st = Path(p).stat()
    except OSError:
        return False
    return bool(c) and c["size"] == st.st_size and c["mtime"] == int(st.st_mtime)


def move_intake_duplicates(root, reg, cache, skipped):
    """A second copy of the same content inside the intake folder goes to Duplicate Candidates/ (never deleted).
    Copies outside the intake folder are left where they are and only reported. A quick-fingerprint group moves
    only after its full hashes were confirmed; any file changed since it was hashed is left alone."""
    moved = []
    dup_dir = root / "Duplicate Candidates"
    for k, e in reg.items():
        inside = [p for p in e["paths"] if unchanged_since_scan(p, cache) and is_under(Path(p), root)
                  and not is_under(Path(p), dup_dir)]
        if k.startswith("qfp:"):
            inside = [p for p in inside if p in e.get("path_sha256", {})]
        for p in inside[1:]:  # keep the first copy; an external original (e.g. Videos\Captures) is never touched
            dest = ri.unique_path(dup_dir / Path(p).name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.move(p, dest)
            except OSError as ex:  # open in a viewer: leave it, report it
                skipped.append(f"{p} (move: {ex.__class__.__name__})")
                continue
            e["paths"][e["paths"].index(p)] = str(dest)
            c = cache.pop(p, None)
            if c:
                cache[str(dest)] = c
            moved.append(f"{p} -> {dest}")
    return moved


def is_under(p, base):
    try:
        p.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


# --------------------------------------------------------------------------- relations
def relations(reg):
    """Exact (several paths, one content), near (perceptual / text similarity) and updated-version
    (same file name, different content) groups. Evidence only."""
    exact = [{"id": k, "paths": v["paths"], "bytes": v["bytes"]} for k, v in reg.items() if len(v["paths"]) > 1]
    near = []
    imgs = [(k, v) for k, v in reg.items() if v.get("dhash")]
    for i in range(len(imgs)):
        for j in range(i + 1, len(imgs)):
            d = image_distance(imgs[i][1]["dhash"], imgs[j][1]["dhash"])
            if d <= NEAR_IMAGE:
                near.append({"a": imgs[i][0], "b": imgs[j][0], "kind": "image", "distance": d})
    vids = [(k, v) for k, v in reg.items() if (v.get("video_fp") or "")[:1] not in ("", "p")]
    for i in range(len(vids)):
        for j in range(i + 1, len(vids)):
            d = video_distance(vids[i][1]["video_fp"], vids[j][1]["video_fp"])
            if d is not None and d <= NEAR_VIDEO:
                near.append({"a": vids[i][0], "b": vids[j][0], "kind": "video", "distance": d})
    texts = [(k, v) for k, v in reg.items() if v.get("shingles")]
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            a, b = texts[i][1], texts[j][1]
            if a.get("text_norm") and a.get("text_norm") == b.get("text_norm"):
                near.append({"a": texts[i][0], "b": texts[j][0], "kind": "text", "similarity": 1.0, "note": "same words, different bytes"})
                continue
            s = jaccard(a["shingles"], b["shingles"])
            if s >= NEAR_TEXT:
                near.append({"a": texts[i][0], "b": texts[j][0], "kind": "text", "similarity": round(s, 3)})
    by_name = {}
    for k, v in reg.items():
        for p in v["paths"]:
            by_name.setdefault(Path(p).name.lower(), set()).add(k)
    updated = [{"name": n, "ids": sorted(ids)} for n, ids in by_name.items() if len(ids) > 1]
    return {"exact": exact, "near": near, "updated": updated}


# --------------------------------------------------------------------------- storage
def free_bytes(path):
    fake = os.environ.get("MEDIA_INTAKE_FAKE_FREE_BYTES")  # tests only
    return int(fake) if fake else shutil.disk_usage(path).free


def min_free_bytes(path):
    total = shutil.disk_usage(path).total
    gb = float(os.environ.get("MEDIA_INTAKE_MIN_FREE_GB", "0") or 0)
    return int(gb * (1 << 30)) if gb else max(10 << 30, total // 20)  # 10 GB or 5%, whichever is larger


def ensure_space(path, needed):
    free, floor = free_bytes(path), min_free_bytes(path)
    if free - needed < floor:
        raise SystemExit(f"refused: importing {needed / (1 << 30):.2f} GB would leave {(free - needed) / (1 << 30):.1f} GB "
                         f"free (floor {floor / (1 << 30):.1f} GB). Free space first; see `storage`.")


def dir_size(p, max_files=200000):
    total, n = 0, 0
    for dp, dn, fn in os.walk(p):
        for f in fn:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
            n += 1
            if n > max_files:
                return total
    return total


def storage(out=print):
    root = intake_root()
    du = shutil.disk_usage(root if root.exists() else HOME)
    out(f"drive: {du.free / (1 << 30):.1f} GB free of {du.total / (1 << 30):.1f} GB "
        f"(import floor {min_free_bytes(root if root.exists() else HOME) / (1 << 30):.1f} GB)")
    local = Path(os.environ.get("LOCALAPPDATA", HOME / "AppData" / "Local"))
    places = [("Game Bar captures", HOME / "Videos" / "Captures"), ("Screenshots", windows_screenshots_dir()),
              ("Downloads", HOME / "Downloads"), ("Roblox cache (rbx-storage)", local / "Roblox" / "rbx-storage"),
              ("Roblox old versions", local / "Roblox" / "Versions"), ("Roblox downloads", local / "Roblox" / "Downloads"),
              ("Intake folder", root)]
    rows = []
    for name, p in places:
        if p and Path(p).is_dir():
            rows.append((name, str(p), dir_size(p)))
    for name, p, b in sorted(rows, key=lambda r: -r[2]):
        out(f"  {b / (1 << 30):7.2f} GB  {name}  ({p})")
    return {"free": du.free, "total": du.total, "places": rows}


# --------------------------------------------------------------------------- phone (Android over USB, MTP)
PHONE_PS = r"""
$sh = New-Object -ComObject Shell.Application
$pc = $sh.Namespace(17)
$out = @()
foreach ($dev in $pc.Items()) {
  if ($dev.IsFileSystem) { continue }               # drives are file system items; MTP devices are not
  foreach ($store in $dev.GetFolder.Items()) {
    $wanted = @()
    foreach ($top in $store.GetFolder.Items()) {
      if (-not $top.IsFolder) { continue }
      $n = $top.Name
      if ($n -in @('DCIM','Pictures','Movies','Download')) {
        foreach ($sub in $top.GetFolder.Items()) {
          if ($sub.IsFolder -and $sub.Name -match 'Screenshot|Screen ?record|ScreenRecorder|Roblox') { $wanted += "$n/$($sub.Name)" }
        }
        if ($n -eq 'Download') { $wanted += 'Download' }
      }
    }
    $out += [pscustomobject]@{ device = $dev.Name; storage = $store.Name; folders = $wanted }
  }
}
$out | ConvertTo-Json -Depth 4 -Compress
"""


def phone_detect():
    if os.name != "nt":
        return {"status": "unsupported", "detail": "MTP detection needs Windows"}
    if os.environ.get("MEDIA_INTAKE_FAKE_PHONE") == "none":  # tests
        return {"status": "not connected", "devices": []}
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", PHONE_PS], capture_output=True, text=True, timeout=120)
    except Exception as e:
        return {"status": "error", "detail": str(e)}
    txt = r.stdout.strip()
    if not txt:
        return {"status": "not connected", "devices": []}
    try:
        devs = json.loads(txt)
    except ValueError:
        return {"status": "error", "detail": txt[:300]}
    devs = devs if isinstance(devs, list) else [devs]
    return {"status": "connected" if devs else "not connected", "devices": devs}


MANUAL_PHONE = """No phone found over USB. To connect: plug in the phone, unlock it, pull down the notification
shade, tap the USB notification and choose "File transfer" (MTP). No USB debugging or root is needed.
Manual alternative: in File Explorer open This PC > <phone> > Internal storage > DCIM/Screenshots,
Pictures/Screenshots or Movies, select ONLY Roblox screenshots/recordings and copy them into
  {root}\\Android Screenshots   or   {root}\\Android Recordings
then run `media_intake.py scan`. Nothing else on the phone is read."""


def known_name_sizes():
    """name|size pairs already registered: phone files matching one are skipped BEFORE copying (MTP gives no hash)."""
    reg = load_json(state_dir() / "registry.json", {})
    return {f"{Path(p).name.lower()}|{v['bytes']}" for v in reg.values() for p in v["paths"]}


def phone(do_import=False, since=None, match="roblox", list_only=False, out=print):
    root = check_root()
    ensure_layout(root)
    info = phone_detect()
    if info["status"] != "connected":
        out(f"phone: {info['status']}" + (f" ({info.get('detail')})" if info.get("detail") else ""))
        out(MANUAL_PHONE.format(root=root))
        return info
    for d in info["devices"]:
        out(f"phone: {d['device']} / {d['storage']}: screenshot/recording folders {d['folders'] or 'none found'}")
    since_ps = since or (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
    if not do_import or list_only:
        rows = phone_walk(info, root, since_ps, match, copy=False)
        lines = [f"- {r['folder']}/{r['name']}  {r['bytes'] / (1 << 20):.1f} MB  {r['state']}" for r in rows]
        (root / "_reports" / "Phone Candidates.md").write_text(
            f"# Phone candidates ({now()}, since {since_ps}, name filter /{match}/)\n\n" + "\n".join(lines or ["- none"]) + "\n",
            encoding="utf-8")
        out(f"phone: {sum(r['state'] == 'new' for r in rows)} new candidate(s), "
            f"{sum(r['state'] == 'already registered' for r in rows)} already registered (list: _reports/Phone Candidates.md). "
            f"Import with: media_intake.py phone --import [--since YYYY-MM-DD] [--match REGEX]")
        return info
    cands = [r for r in phone_walk(info, root, since_ps, match, copy=False) if r["state"] == "new"]
    # a file the phone reports as 0 bytes has an unknown size: assume a long recording (2 GB) for the space check
    est = sum(r["bytes"] if r["bytes"] > 0 else 2 << 30 for r in cands)
    ensure_space(root, est)
    rows = phone_walk(info, root, since_ps, match, copy=True)
    imported = sum(r["state"] == "copied" for r in rows)
    out(f"phone: copied {imported} file(s) ({est / (1 << 20):.0f} MB), skipped "
        f"{sum(r['state'] == 'already registered' for r in rows)} already registered; run scan next")
    info["imported"] = imported
    return info


def phone_walk(info, root, since, match, copy):
    """List (and optionally copy) media from the phone's screenshot/recording folders (never the camera).
    Only names matching `match` (default 'roblox': Android adds the app name to screenshot names on many phones);
    name+size already in the registry or the target folder are skipped before any copy."""
    known_file = state_dir() / "phone-known.txt"  # passed by file: the command line has a length limit
    known_file.write_text("\n".join(sorted(known_name_sizes())) + "\n", encoding="utf-8")
    rows = []
    for d in info["devices"]:
        for folder in d["folders"]:
            target = root / ("Android Recordings" if re.search(r"record|movies", folder, re.I) else "Android Screenshots")
            target.mkdir(parents=True, exist_ok=True)
            ps = phone_script(d["device"], d["storage"], folder, target, since, copy, known_file, match)
            try:
                r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True,
                                   timeout=6 * 3600)
                stdout, problem = r.stdout, (f"exit {r.returncode}: {r.stderr.strip()[:300]}" if r.returncode else "")
            except subprocess.TimeoutExpired as ex:  # keep what was reported before the cut
                stdout = ex.stdout.decode(errors="ignore") if isinstance(ex.stdout, bytes) else (ex.stdout or "")
                problem = "timed out after 6 h; rerun to continue (finished files are skipped)"
            if problem:
                rows.append({"folder": folder, "name": "(folder walk)", "bytes": 0, "state": f"error: {problem}"})
            for line in stdout.splitlines():
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                row["folder"] = folder
                rows.append(row)
    return rows


def phone_script(device, storage, folder, target, since, copy, known_file, match):
    """PowerShell (Shell.Application over MTP) that prints one JSON line per candidate and copies when asked.
    Every value is embedded as a single-quoted PowerShell string."""
    q = lambda s: "'" + str(s).replace("'", "''") + "'"  # noqa: E731
    return (
        "$sh=New-Object -ComObject Shell.Application; $pc=$sh.Namespace(17);"
        f"$dev=$pc.Items()|?{{$_.Name -eq {q(device)}}}|select -First 1;"
        f"$st=$dev.GetFolder.Items()|?{{$_.Name -eq {q(storage)}}}|select -First 1; $f=$st.GetFolder;"
        f"foreach($part in {q(folder)}.Split('/')){{ $f=($f.Items()|?{{$_.Name -eq $part}}|select -First 1).GetFolder }};"
        f"$dst=$sh.Namespace({q(target)}); $cut=[datetime]{q(since)}; $copy=${'true' if copy else 'false'};"
        f"$skip=@(Get-Content -LiteralPath {q(known_file)});"
        "foreach($i in $f.Items()){ if($i.IsFolder){continue}; if($i.ModifyDate -lt $cut){continue};"
        r"if($i.Name -notmatch '\.(png|jpe?g|webp|heic|mp4|mkv|webm|mov)$'){continue};"
        f"if($i.Name -notmatch {q(match)}){{continue}}; $sz=[int64]$i.ExtendedProperty('System.Size'); $state='new';"
        f"if(($skip -contains ($i.Name.ToLower()+'|'+$sz)) -or (Test-Path -LiteralPath (Join-Path {q(target)} $i.Name))){{$state='already registered'}}"
        # CopyHere is asynchronous: wait (max ~30 min) until the copy has the phone's size, or report it unfinished
        # size 0 = the phone did not report one: then wait until the copy stops growing (3 equal checks)
        f"elseif($copy){{ $dst.CopyHere($i,16+1024); $d=Join-Path {q(target)} $i.Name; $w=0; $last=-1; $same=0;"
        "while($w -lt 3600){ Start-Sleep -Milliseconds 500; $w++; $len= if(Test-Path -LiteralPath $d){(Get-Item -LiteralPath $d).Length}else{-1};"
        "if($sz -gt 0 -and $len -eq $sz){break}; if($sz -le 0 -and $len -gt 0 -and $len -eq $last){$same++; if($same -ge 6){break}}else{$same=0}; $last=$len };"
        "$len= if(Test-Path -LiteralPath $d){(Get-Item -LiteralPath $d).Length}else{-1};"
        "$state= if(($sz -gt 0 -and $len -eq $sz) -or ($sz -le 0 -and $len -gt 0 -and $same -ge 6)){'copied'}else{'copy unfinished'} };"
        "[pscustomobject]@{name=$i.Name;bytes=$sz;state=$state} | ConvertTo-Json -Compress }"
    )


# --------------------------------------------------------------------------- mark / promote
def find_entry(reg, ref):
    if ref in reg:
        return ref
    hits = [k for k in reg if k.split(":", 1)[-1].startswith(ref)] if len(ref) >= 8 else []
    if len(hits) == 1:
        return hits[0]
    p = str(Path(ref).resolve()) if Path(ref).exists() else ref
    hits = [k for k, v in reg.items() if p in v["paths"] or any(Path(x).name == ref for x in v["paths"])]
    if len(hits) == 1:
        return hits[0]
    raise SystemExit(f"no single registry entry matches {ref!r} ({len(hits)} matches)")


def mark(ref, relevance=None, game=None, cls=None, analysis=None, note=None, out=print):
    check_root()
    with Lock():
        reg = load_json(state_dir() / "registry.json", {})
        k = find_entry(reg, ref)
        e = reg[k]
        for val, ok_vals, name in ((relevance, RELEVANCE, "relevance"), (analysis, ANALYSIS, "analysis")):
            if val and val not in ok_vals:
                raise SystemExit(f"{name} must be one of {ok_vals}")
        if relevance:
            e["relevance"], e["relevance_from"] = relevance, "person or vision review"
        if game:
            e["game"] = game
        if cls:
            if cls not in CLASSES:
                raise SystemExit(f"class must be one of {CLASSES}")
            e["class"] = cls
        if analysis:
            e["analysis"] = analysis
        if note:
            e.setdefault("notes", []).append(f"{now()[:10]} {note}")
        save_json(state_dir() / "registry.json", reg)
    out(f"marked {k[:23]}: relevance={e['relevance']} game={e.get('game')} class={e['class']} analysis={e['analysis']}")
    return e


def promote(ref, game, out=print):
    """Copy one image that a person marked public-safe into the repo research _inbox/ (as "Game - name").
    The existing research_index.py then files it. Anything not public-safe is refused."""
    check_root()
    reg = load_json(state_dir() / "registry.json", {})
    k = find_entry(reg, ref)
    e = reg[k]
    if e.get("class") != "public-safe":
        raise SystemExit(f"refused: {k[:23]} is classified {e.get('class')!r}. The shared repo is PUBLIC: only items a "
                         "person marked public-safe (mark --class public-safe) can be promoted.")
    if e["kind"] != "image":
        raise SystemExit("refused: only images are promoted; recordings stay local (write findings into notes instead)")
    if e["bytes"] > 20 * (1 << 20):
        raise SystemExit("refused: over 20 MB (studio/ASSET_POLICY.md)")
    src = next((Path(p) for p in e["paths"] if Path(p).exists()), None)
    if not src:
        raise SystemExit("refused: no copy of this file exists any more")
    ri.INBOX.mkdir(parents=True, exist_ok=True)
    dest = ri.unique_path(ri.INBOX / f"{ri.safe_name(game)} - {ri.safe_name(src.stem)}{src.suffix.lower()}")
    shutil.copy2(src, dest)
    out(f"promoted {src.name} -> {ri.rel(dest)} (copy; the original stays where it is). Review the diff before committing.")
    return dest


# --------------------------------------------------------------------------- layout, sources, status, report
README = """# Roblox Media Intake (local, private)

Managed by `research/Roblox Game Research/_tools/media_intake.py` in the v2 repo. This folder is outside git on
purpose: the shared repo is public. Drop Roblox screenshots/recordings into the matching folder and run
`python media_intake.py scan`. Nothing here is deleted by the tool; exact copies move to Duplicate Candidates/.

- Android Screenshots / Android Recordings: from the phone (`media_intake.py phone`)
- PC Screenshots / PC Recordings: copies you choose to keep (recordings in Videos\\Captures are referenced, not copied)
- TikTok References, Development Resources: saved references, packs, scripts (never executed by the tool)
- Pending Analysis / Processed: optional manual triage
- Private: anything that must never leave this PC
- _state/: registry and caches (do not edit by hand); _reports/: dashboards
"""


def ensure_layout(root):
    root.mkdir(parents=True, exist_ok=True)
    for c in CATEGORIES:
        (root / c).mkdir(exist_ok=True)
    (root / "_state").mkdir(exist_ok=True)
    (root / "_reports").mkdir(exist_ok=True)
    if not (root / "README.md").exists():
        (root / "README.md").write_text(README, encoding="utf-8")


def summary(reg):
    s = {"items": len(reg), "bytes": sum(v["bytes"] for v in reg.values())}
    for key in ("kind", "relevance", "class", "analysis"):
        d = {}
        for v in reg.values():
            d[v.get(key)] = d.get(v.get(key), 0) + 1
        s[key] = d
    s["missing"] = sum(1 for v in reg.values() if not v["paths"])
    s["needs_review"] = sum(1 for v in reg.values() if v["relevance"] == "unknown")
    s["roblox_unanalyzed"] = sum(1 for v in reg.values() if v["relevance"] == "roblox" and v["analysis"] != "full")
    return s


def status(as_json=False, out=print):
    root = intake_root()
    if not (root / "_state" / "registry.json").exists():
        out("media intake: not set up (python media_intake.py init)") if not as_json else out(json.dumps({"setup": False}))
        return None
    reg = load_json(root / "_state" / "registry.json", {})
    s = summary(reg)
    s["last_scan"] = load_json(root / "_state" / "last-scan.json", {})
    if as_json:
        out(json.dumps(s, indent=1))
    else:
        out(f"media intake: {s['items']} item(s), {s['bytes'] / (1 << 30):.2f} GB referenced; "
            f"{s['needs_review']} need a relevance check, {s['roblox_unanalyzed']} Roblox item(s) not fully analyzed; "
            f"last scan {s['last_scan'].get('at', 'never')}")
    return s


def report(out=print):
    root = check_root()
    reg = load_json(state_dir() / "registry.json", {})
    rel_ = relations(reg)
    s = summary(reg)
    gb = lambda b: f"{b / (1 << 30):.2f} GB" if b >= 1 << 30 else f"{b / (1 << 20):.1f} MB"  # noqa: E731
    first = lambda v: v["paths"][0] if v["paths"] else "(missing)"  # noqa: E731
    L = [f"# Media Intake Dashboard (local, private)", "", f"Generated {now()} by media_intake.py. Contains local paths: "
         "never copy into the public repo.", "",
         f"**Items:** {s['items']} · **Referenced size:** {gb(s['bytes'])} · **Need relevance check:** {s['needs_review']} · "
         f"**Roblox items not fully analyzed:** {s['roblox_unanalyzed']} · **Missing:** {s['missing']}", "",
         "| Kind | Count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(s["kind"].items(), key=str)]
    L += ["", "| Relevance | Count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(s["relevance"].items(), key=str)]
    L += ["", "| Class | Count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(s["class"].items(), key=str)]
    L += ["", "| Analysis | Count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(s["analysis"].items(), key=str)]
    L += ["", "## Items", "", "| Id | Kind | Size | Relevance | Game | Class | Analysis | Path |", "|---|---|---|---|---|---|---|---|"]
    for k, v in sorted(reg.items(), key=lambda kv: -kv[1]["bytes"]):
        L.append(f"| `{k[:15]}` | {v['kind']} | {gb(v['bytes'])} | {v['relevance']} | {v.get('game') or '-'} | {v['class']} | "
                 f"{v['analysis']} | `{first(v)}` |")
    (root / "_reports" / "Media Dashboard.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    D = ["# Duplicate Audit (local, private)", "", f"Generated {now()}. Evidence only: nothing was deleted.", "",
         "## Exact duplicates (same content, several paths)", ""]
    recover = 0
    for g in rel_["exact"]:
        extra = g["bytes"] * (len([p for p in g["paths"] if Path(p).exists()]) - 1)
        recover += max(0, extra)
        D.append(f"- `{g['id'][:15]}` {gb(g['bytes'])} x{len(g['paths'])}: " + "; ".join(f"`{p}`" for p in g["paths"]))
    D += ["- none"] if not rel_["exact"] else []
    D += ["", "## Near duplicates (perceptual image hash / text similarity)", ""]
    for n in rel_["near"]:
        a, b = reg.get(n["a"]), reg.get(n["b"])
        meas = f"distance {n['distance']}/64" if n["kind"] == "image" else f"similarity {n['similarity']}"
        D.append(f"- {n['kind']} {meas}: `{first(a)}` ~ `{first(b)}`" + (f" ({n['note']})" if n.get("note") else ""))
    D += ["- none"] if not rel_["near"] else []
    D += ["", "## Same name, different content (possible updated versions)", ""]
    for u in rel_["updated"]:
        D.append(f"- `{u['name']}`: " + ", ".join(f"`{i[:15]}`" for i in u["ids"]))
    D += ["- none"] if not rel_["updated"] else []
    (root / "_reports" / "Duplicate Audit.md").write_text("\n".join(D) + "\n", encoding="utf-8")

    st = storage(out=lambda *_: None)
    R = ["# Storage and Recovery Proposal (local, private)", "", f"Generated {now()}. **Proposal only: nothing is deleted "
         "or moved without the owner's approval.**", "", f"Drive: {gb(st['free'])} free of {gb(st['total'])}.", "",
         "| Place | Size | Path |", "|---|---|---|"]
    R += [f"| {n} | {gb(b)} | `{p}` |" for n, p, b in sorted(st["places"], key=lambda r: -r[2])]
    R += ["", "## Recoverable by removing exact duplicate copies", "", f"Estimated: **{gb(recover)}** (keeps one copy of each).", ""]
    big = sorted([v for v in reg.values() if v["kind"] == "video" and v["paths"]], key=lambda v: -v["bytes"])
    if big:
        R += ["## Largest recordings (candidates to trim or move to external/cloud storage after analysis)", ""]
        R += [f"- {gb(v['bytes'])} `{first(v)}` (analysis: {v['analysis']})" for v in big[:15]]
    (root / "_reports" / "Storage.md").write_text("\n".join(R) + "\n", encoding="utf-8")
    out(f"report: wrote Media Dashboard.md, Duplicate Audit.md, Storage.md to {root / '_reports'} "
        f"({len(rel_['exact'])} exact group(s), {len(rel_['near'])} near pair(s), est. recoverable {gb(recover)})")
    return {"summary": s, "relations": rel_, "recoverable": recover}


def sources_cmd(add=None, flt="all", remove=None, out=print):
    check_root()
    src = load_sources()
    if add:
        p = str(Path(add).expanduser().resolve())
        if not any(s["path"].lower() == p.lower() for s in src):
            src.append({"path": p, "filter": flt})
    if remove:
        p = str(Path(remove).expanduser().resolve()).lower()
        src = [s for s in src if s["path"].lower() != p]
    save_json(state_dir() / "sources.json", src)
    for s in src:
        out(f"{s['filter']:7} {s['path']}")
    return src


# --------------------------------------------------------------------------- main
def opt(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "init":
        root = check_root()
        ensure_layout(root)
        load_sources()
        print(f"intake folder ready: {root}")
        return 0
    if cmd == "scan":
        with Lock():
            mf = opt(argv, "--max-files")
            r = scan(budget_s=float(opt(argv, "--budget", 300)), max_files=int(mf) if mf else None)
        return 0 if r["complete"] else 3
    if cmd == "storage":
        storage()
        return 0
    if cmd == "report":
        report()
        return 0
    if cmd == "status":
        status(as_json="--json" in argv)
        return 0
    if cmd == "phone":
        with Lock():
            info = phone(do_import="--import" in argv, since=opt(argv, "--since"), match=opt(argv, "--match", "roblox"),
                         list_only="--list" in argv)
        return 0 if info.get("status") == "connected" else 2
    if cmd == "mark" and len(argv) > 1:
        mark(argv[1], opt(argv, "--relevance"), opt(argv, "--game"), opt(argv, "--class"), opt(argv, "--analysis"), opt(argv, "--note"))
        return 0
    if cmd == "promote" and len(argv) > 1:
        if not opt(argv, "--game"):
            raise SystemExit("promote needs --game <Game>")
        promote(argv[1], opt(argv, "--game"))
        return 0
    if cmd == "sources":
        with Lock():
            sources_cmd(opt(argv, "--add"), opt(argv, "--filter", "all"), opt(argv, "--remove"))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
