#!/usr/bin/env python3
"""Screenshot batches uploaded straight into a Claude chat (phone or PC), checked against earlier research.

Built on media_intake.py (same SHA-256, same dHash, same local registry): this is not a second intake. The
images never enter the repo (it is public). Only their fingerprints and Claude's written findings do.

    python upload_batch.py scan <image or folder>...        # classify every image against earlier research
    python upload_batch.py scaffold --note <research note> --creator @x <image>...   # add rows for new images only
    python upload_batch.py subjects [--creator @x]           # earlier rows to compare subjects against
    python upload_batch.py pending                           # PC: cited screenshots missing from the local intake

Four classes (scan):
  exact     same SHA-256 as a screenshot cited in a note, a filed repo media file, or the local intake
  similar   dHash within 6 of 64 bits (re-saves, resizes, crops, recolours, other screenshot of the same frame)
  new       neither; may still show the same subject from another view: hashes cannot see that (measured on
            the 2026-12-01 batch: same-scene pairs scored dHash 27, unrelated pairs median 28). Claude compares
            its description with `subjects` and records `same-subject:<sha256 prefix>` in the row by hand.
  in-batch  the same checks between the images of this upload

Fingerprints live in research notes as `sha256:<64 hex> dhash:<16 hex>`, which is how a later upload, the other
developer and their Claude find them. A personal screenshot (own profile, messages, location) gets no row: leave
it out of `scaffold` and keep it only in the local intake.
"""
import json
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import media_intake as mi  # noqa: E402
import research_index as ri  # noqa: E402

NOTE_DIRS = [ri.ROOT / "research" / "TikTok Notes", ri.SECTION / "Games", ri.SECTION]
FP = re.compile(r"sha256:([0-9a-f]{64})(?:\s+dhash:([0-9a-f]{16}))?")
NEAR = mi.NEAR_IMAGE
COLUMNS = "| # | Creator | Subject | Fingerprint | Relation | Outcome |"
TEMPLATE = ri.SECTION / "_templates" / "Screenshot Batch.md"


def note_files():
    for d in NOTE_DIRS:
        if d.exists():
            yield from sorted(p for p in d.glob("*.md") if p.name not in {"TikTok Research Index.md", "Research Index.md"})


def prior():
    """Every fingerprint cited in research notes: sha256 -> {dhash, note, row}."""
    out = {}
    for path in note_files():
        for line in path.read_text(encoding="utf-8").splitlines():
            for sha, dh in FP.findall(line):
                e = out.setdefault(sha, {"sha256": sha, "dhash": dh, "note": path.stem, "row": line.strip()})
                e["dhash"] = e["dhash"] or dh
    return out


def known_files():
    """Repo media registry and (on the PC) the local intake registry: sha256 -> where."""
    out = {v["sha256"]: f"repo media {k}" for k, v in mi.load_json(ri.REGISTRY, {}).items()}
    reg_path = mi.state_dir() / "registry.json"
    if reg_path.exists():
        for k, e in mi.load_json(reg_path, {}).items():
            if k.startswith("sha256:"):
                out.setdefault(k[7:], "local intake")
    return out


def images(args):
    files = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.suffix.lower() in mi.IMAGE)
        elif p.is_file():
            files.append(p)
        else:
            raise SystemExit(f"not found: {a}")
    return files


def fingerprint(path):
    dh = mi.dhash(path)
    return {"sha256": ri.sha256(path), "dhash": dh[0] if dh else "", "dhashes": dh or []}


def classify(files):
    """One result per file, in order. Never reads or writes anything but the given files and the notes."""
    old, have = prior(), known_files()
    seen, results = [], []
    for i, f in enumerate(files, 1):
        fp = fingerprint(f)
        r = {"label": f"{i:02d}", "file": f.name, **fp, "class": "new", "match": ""}
        same = next((s for s in seen if s["sha256"] == fp["sha256"]), None)
        if fp["sha256"] in old:
            r["class"], r["match"] = "exact", f"[[{old[fp['sha256']]['note']}]]"
        elif fp["sha256"] in have:
            r["class"], r["match"] = "exact", have[fp["sha256"]]
        elif same:
            r["class"], r["match"] = "in-batch exact", same["label"]
        else:
            near = sorted(((mi.image_distance(fp["dhashes"], [e["dhash"]]), e) for e in old.values() if e["dhash"]),
                          key=lambda t: t[0])
            batch = sorted(((mi.image_distance(fp["dhashes"], s["dhashes"]), s) for s in seen), key=lambda t: t[0])
            if near and near[0][0] <= NEAR:
                r["class"], r["match"] = "similar", f"[[{near[0][1]['note']}]] ({near[0][0]} bits)"
                r["similar_to"] = near[0][1]["sha256"]
            elif batch and batch[0][0] <= NEAR:
                r["class"], r["match"] = "in-batch similar", f"{batch[0][1]['label']} ({batch[0][0]} bits)"
        seen.append(r)
        results.append(r)
    return results


def scan(args, as_json=False, out=print):
    res = classify(images(args))
    if as_json:
        out(json.dumps([{k: v for k, v in r.items() if k != "dhashes"} for r in res], indent=1))
        return res
    for r in res:
        out(f"{r['label']}  {r['class']:16s} sha256:{r['sha256'][:16]}  {r['match']}")
    counts = {c: sum(r["class"] == c for r in res) for c in ("new", "similar", "exact", "in-batch exact", "in-batch similar")}
    out("summary  " + ", ".join(f"{v} {k}" for k, v in counts.items()))
    out("next     view every 'new' and 'similar' image; compare subjects with `subjects --creator`; then `scaffold`")
    return res


def check_note_path(note):
    note = Path(note).resolve()
    research = (ri.ROOT / "research").resolve()
    if note.suffix != ".md" or research not in note.parents:
        raise SystemExit(f"refused: {note} must be a .md note under research/ (images and other files never go in the repo)")
    return note


def scaffold(note, creator, args, out=print):
    """Add one row per image whose fingerprint is not in the note yet. Idempotent: a second run adds nothing."""
    note = check_note_path(note)
    if not note.exists():
        text = TEMPLATE.read_text(encoding="utf-8").replace("{{date}}", mi.now()[:10]).replace("{{title}}", note.stem)
        note.write_text(text, encoding="utf-8")
    text = note.read_text(encoding="utf-8")
    present = {sha for sha, _ in FP.findall(text)}
    labels = [int(m) for m in re.findall(r"^\|\s*(\d+)\s*\|", text, re.M)]
    nxt = max(labels, default=0) + 1
    rows, added = [], 0
    for r in classify(images(args)):
        if r["sha256"] in present or r["class"] in ("exact", "in-batch exact"):
            out(f"skip  {r['label']} {r['class'] if r['sha256'] not in present else 'already in this note'}")
            continue
        rel = f"similar:{r['similar_to'][:12]}" if r.get("similar_to") else ""
        rows.append(f"| {nxt:02d} | {creator} | (subject) | sha256:{r['sha256']} dhash:{r['dhash']} | {rel} | (outcome) |")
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
        note.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out(f"{added} row(s) added to {note.name}; fill Subject and Outcome, add same-subject:<sha> where you saw one")
    return added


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
    missing = [e for e in prior().values() if e["sha256"] not in have]
    for e in missing:
        out(f"missing  [[{e['note']}]]  sha256:{e['sha256'][:16]}  {e['row'][:80]}")
    unmarked = [k for k in reg if k[7:] in {e["sha256"] for e in prior().values()} and reg[k].get("analysis") != "full"]
    for k in unmarked:
        out(f"mark     python media_intake.py mark {k[:23]} --relevance roblox --analysis full")
    out(f"{len(missing)} cited screenshot(s) not in {mi.intake_root()}; {len(unmarked)} to mark analysed")
    return missing, unmarked


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "scan":
        as_json = "--json" in rest
        scan([a for a in rest if a != "--json"], as_json)
    elif cmd == "scaffold":
        if "--note" not in rest or "--creator" not in rest:
            raise SystemExit("usage: scaffold --note <note.md> --creator @name <image>...")
        i, j = rest.index("--note"), rest.index("--creator")
        note, creator = rest[i + 1], rest[j + 1]
        files = [a for k, a in enumerate(rest) if k not in (i, i + 1, j, j + 1)]
        scaffold(note, creator, files)
    elif cmd == "subjects":
        subjects(rest[rest.index("--creator") + 1] if "--creator" in rest else None)
    elif cmd == "pending":
        pending()
    else:
        raise SystemExit(f"unknown command {cmd}; see --help")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
