#!/usr/bin/env python3
"""Download one GitHub release asset and verify it against the SHA-256 digest GitHub publishes for it.
Standard library only. Used by CI so new tool downloads are verified, not just fetched.

    python dev/studio/fetch_release.py <owner/repo> <tag> <asset-name-or-*suffix> <out-dir> [--unzip]

Exit 0 = downloaded and verified (prints the file path); 1 = not found, no digest, or mismatch (file deleted).
Set GITHUB_TOKEN to avoid API rate limits.
"""
import hashlib
import json
import os
import sys
import urllib.request
import zipfile
from pathlib import Path


def get(url, accept="application/vnd.github+json"):
    headers = {"User-Agent": "v2-studio-ci", "Accept": accept}
    if os.environ.get("GITHUB_TOKEN") and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120)


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    repo, tag, want, out = argv[:4]
    rel = None
    for t in (tag, f"v{tag}") if not tag.startswith("v") else (tag,):
        try:
            rel = json.load(get(f"https://api.github.com/repos/{repo}/releases/tags/{t}"))
            break
        except Exception:
            rel = None
    if not rel:
        print(f"release {tag} not found in {repo}", file=sys.stderr)
        return 1
    asset = next((a for a in rel["assets"] if a["name"] == want or (want.startswith("*") and a["name"].endswith(want[1:]))), None)
    if not asset:
        print(f"no asset '{want}' in {repo} {tag}: {[a['name'] for a in rel['assets']]}", file=sys.stderr)
        return 1
    digest = (asset.get("digest") or "").removeprefix("sha256:").lower()
    if not digest:
        print(f"GitHub publishes no digest for {asset['name']}: refusing an unverified download", file=sys.stderr)
        return 1
    Path(out).mkdir(parents=True, exist_ok=True)
    path = Path(out) / asset["name"]
    h = hashlib.sha256()
    with get(asset["browser_download_url"], "application/octet-stream") as r, open(path, "wb") as f:
        for chunk in iter(lambda: r.read(1 << 20), b""):
            h.update(chunk)
            f.write(chunk)
    if h.hexdigest() != digest:
        path.unlink()
        print(f"SHA-256 mismatch for {asset['name']}: expected {digest}, got {h.hexdigest()} (deleted)", file=sys.stderr)
        return 1
    print(f"verified {asset['name']} sha256 {digest}", file=sys.stderr)
    if "--unzip" in argv:
        with zipfile.ZipFile(path) as z:
            z.extractall(out)
        path.unlink()
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
