#!/usr/bin/env python3
"""Rebuild the permanent TikTok Research Index from the notes in research/TikTok Notes.

Standard library only. Run after every TikTok batch:
    python "research/TikTok Notes/_tools/tiktok_index.py"
Check a video before researching it (exit code 0 = already researched, 1 = new):
    python "research/TikTok Notes/_tools/tiktok_index.py" --has 7708469682512170253
Check a screenshot that has no URL (exact SHA-256, or near match by dHash when Pillow is installed):
    python "research/TikTok Notes/_tools/tiktok_index.py" --has "phone shot.png"
Notes list screenshot fingerprints as `sha256:<64 hex>` and optional `dhash:<16 hex>` on the same line.
"""
import json
import re
import sys
from pathlib import Path

NOTES = Path(__file__).resolve().parent.parent
OUT_MD = NOTES / "TikTok Research Index.md"
OUT_JSON = NOTES / "tiktok-research-index.json"
SKIP_FILES = {OUT_MD.name}
URL = re.compile(r"https://www\.tiktok\.com/@([\w.]+)/(video|photo)/(\d{15,20})")
CAPTURE = re.compile(r"sha256:([0-9a-f]{64})(?:\s+dhash:([0-9a-f]{16}))?")
NEAR = 6  # dHash bits, same threshold as media_intake.py
ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*@([\w.]+)\s*\|\s*\[link\]\((https://www\.tiktok\.com/[^)]+)\)\s*\|\s*([^|]+)\|\s*(.*)\|\s*$")


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip()
    return out


def build_captures():
    """Screenshot fingerprints cited in notes: sha256 -> {dhash, notes}."""
    caps = {}
    for path in sorted(NOTES.glob("*.md")):
        if path.name in SKIP_FILES:
            continue
        for sha, dh in CAPTURE.findall(path.read_text(encoding="utf-8")):
            c = caps.setdefault(sha, {"sha256": sha, "dhash": dh, "notes": []})
            c["dhash"] = c["dhash"] or dh
            if path.stem not in c["notes"]:
                c["notes"].append(path.stem)
    return caps


def dhash(path):
    """Same 64-bit dHash as media_intake.py (full image only). None without Pillow."""
    try:
        from PIL import Image
        with Image.open(path) as im:
            px = list(im.convert("L").resize((9, 8), Image.LANCZOS).tobytes())
    except Exception:
        return None
    bits = 0
    for r in range(8):
        for c in range(8):
            bits = (bits << 1) | (px[r * 9 + c] > px[r * 9 + c + 1])
    return f"{bits:016x}"


def check_capture(arg):
    """--has for a file or sha256: exact match, else nearest dHash within NEAR bits."""
    import hashlib
    caps = build_captures()
    f = Path(arg)
    sha = hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else arg.lower().removeprefix("sha256:")
    if sha in caps:
        return {"match": "exact", **caps[sha]}
    dh = dhash(f) if f.is_file() else None
    near = sorted(((bin(int(dh, 16) ^ int(c["dhash"], 16)).count("1"), c) for c in caps.values() if c["dhash"]),
                  key=lambda t: t[0]) if dh else []
    if near and near[0][0] <= NEAR:
        return {"match": f"near ({near[0][0]} bits)", **near[0][1]}
    return None


def build():
    items = {}
    batch_status = {}
    for path in sorted(NOTES.glob("*.md")):
        if path.name in SKIP_FILES:
            continue
        text = path.read_text(encoding="utf-8")
        fm = frontmatter(text)
        saved = fm.get("saved", "")
        checked = fm.get("verified", "")
        for line in text.splitlines():
            r = ROW.match(line)
            if r:
                vid = URL.search(r.group(3))
                if vid:
                    batch_status[vid.group(3)] = r.group(4).strip()
        for creator, kind, vid in URL.findall(text):
            it = items.setdefault(vid, {"id": vid, "creator": "@" + creator, "type": kind,
                                        "url": f"https://www.tiktok.com/@{creator}/{kind}/{vid}",
                                        "first_researched": saved, "notes": [], "checked": ""})
            if path.stem not in it["notes"]:
                it["notes"].append(path.stem)
            if saved and (not it["first_researched"] or saved < it["first_researched"]):
                it["first_researched"] = saved
            if checked and checked > it["checked"]:
                it["checked"] = checked
    for vid, it in items.items():
        st = batch_status.get(vid, "")
        if st.startswith("skip"):
            it["outcome"] = "skipped (off-topic)"
        elif st.startswith("partial"):
            it["outcome"] = "partly reviewed"
        else:
            it["outcome"] = "noted"
        topical = [n for n in it["notes"] if not n.startswith("favorites-") and n != "TikTok Notes"]
        it["notes"] = topical or it["notes"]
    return dict(sorted(items.items(), key=lambda kv: (kv[1]["creator"].lower(), kv[0])))


def write(items):
    captures = build_captures()
    OUT_JSON.write_text(json.dumps({"count": len(items), "videos": list(items.values()),
                                    "screenshots": list(captures.values())}, indent=1) + "\n",
                        encoding="utf-8")
    creators = {}
    for it in items.values():
        creators.setdefault(it["creator"], []).append(it)
    lines = [
        "---", "title: TikTok Research Index", "tags: [tiktok, index]", "---", "",
        "# TikTok Research Index", "",
        "Every TikTok video already researched for this vault, generated from the notes by "
        "`_tools/tiktok_index.py`. **Do not edit by hand; rerun the script.** Machine-readable copy: "
        "`tiktok-research-index.json`. Back to [[TikTok Notes]].", "",
        "## Before researching a new batch",
        "1. For each video ID, run `python \"research/TikTok Notes/_tools/tiktok_index.py\" --has <id>` "
        "(or search this page for the ID). Skip anything already listed unless it needs re-checking.",
        "2. Check **Creator coverage** below: some creators were covered as a whole profile up to a date.",
        "3. Write new notes with the TikTok link, `@creator`, `saved:` and (after checking claims) `verified:` "
        "in the frontmatter, then rerun the script.", "",
        "**Verification labels used in notes:** **Verified** = confirmed by official docs or a primary source. "
        "**Partially Verified** = part confirmed, or only a secondary source. **Unverified** = no independent "
        "source, or the creator's own numbers. Notes with an empty *Checked* column are summaries from before "
        "claims were checked; treat their technical claims as Unverified.", "",
        "## Creator coverage (whole profiles)",
        "| Creator | Covered | Note |", "|---|---|---|",
        "| @momentumcash | Whole profile, 115 videos through 2026-11-19 (only the IDs cited in notes are listed below) | [[creator-momentumcash]] |",
        "| @rxz_dev | Whole profile, 3 videos through 2026-11-19 | [[creator-rxz-dev]] |",
        "| @bbstudios4 | Whole profile, 26 videos through 2026-11-18, frame by frame | [[creator-bbstudios4]] |",
        "| @palm_dev | **Incomplete**: profile blocked; only favourited videos | [[creator-palm-dev]] |",
        "| Favorites (@blank_387) | 80 newest favourites as of 2026-11-20 | [[favorites-2026-11-20]] |", "",
        "## Screenshots without a URL",
        f"{len(captures)} screenshot fingerprints are cited in notes (images stay in the local media intake, never "
        "in this repo). Check a file with `--has <image>`. Batches: "
        + ", ".join(sorted({f"[[{n}]]" for c in captures.values() for n in c["notes"]})) + ".", "",
        f"## Videos ({len(items)})",
        "| Creator | Video | Researched | Checked | Outcome | Notes |", "|---|---|---|---|---|---|",
    ]
    for creator in sorted(creators, key=str.lower):
        for it in creators[creator]:
            notes = ", ".join(f"[[{n}]]" for n in it["notes"])
            lines.append(f"| {creator} | [{it['type']} {it['id']}]({it['url']}) | {it['first_researched']} | "
                         f"{it['checked']} | {it['outcome']} | {notes} |")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    items = build()
    if len(sys.argv) == 3 and sys.argv[1] == "--has":
        arg = sys.argv[2]
        it = items.get(arg) if arg.isdigit() else check_capture(arg)
        print(json.dumps(it, indent=1) if it else "not researched yet")
        sys.exit(0 if it else 1)
    write(items)
    print(f"{len(items)} videos indexed -> {OUT_MD.name}, {OUT_JSON.name}")


if __name__ == "__main__":
    main()
