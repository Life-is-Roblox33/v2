---
date: 2026-12-04
developer: djacheta
task: Grumpy Sardine voxel model (face approved, main body in review)
branch: main (no repo source changed; the model lives outside the repo)
---

# Handoff 2026-12-04 · djacheta · Grumpy Sardine voxel model

## Task
Build the **Grumpy Sardine** (Rare, Cannery biome) as a Roblox voxel pet with the local **Voxel Animal Pipeline**, one part at a time, with djacheta approving each part before the next. Look: chunky "Catch a Pet" / Voxel Animals style, matching the sheet `assets/sheets/cannery/GrumpySardine.png` (in the pipeline folder).

Order agreed with djacheta: **Face ✅ → Main body (in review) → Dorsal fin → Side fins → Tail → Rigging and animations.** Never start the next part before djacheta approves the current one, and never change an approved part.

## Where things are (all outside this repo)
Pipeline: `$env:USERPROFILE\Roblox Tools\Voxel Animal Pipeline\` (not a git repo).
- `assets/animals/GrumpySardine/head_proto.py`: the face, hand-built voxel by voxel. Writes `assets/animals/GrumpySardineHead/spec.json`. **Locked: do not edit.**
- `assets/animals/GrumpySardine/body_proto.py`: the main body. Reads the approved head spec unchanged, adds a `Body` part (never writes over a head or jaw voxel), and writes `assets/animals/GrumpySardineBody/spec.json` (parts Body > Head > Jaw).
- `assets/animals/GrumpySardine/studio_render.py`: Blender preview render (Cycles, bevelled merged blocks). Flags: `--merge` (always use), `--rear` (adds a rear view).
- `assets/animals/GrumpySardine/spec_gen.py`: the older full-fish generator (design-cell approach). Superseded for the head and body; its dorsal, fin and tail code and its rig/pivot layout can still be borrowed.
- Backups in `assets/animals/GrumpySardine/backups/`: `face_v9` … `face_v12`, **`face_v13_APPROVED`** (script, spec, renders, `APPROVED.txt`), `body_v1`, `body_v2`. Latest renders are also in `GrumpySardine/renders/`.

Commands (Git Bash, from the pipeline folder; Blender is `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`):
```
python assets/animals/GrumpySardine/body_proto.py
uv run python tools/voxel/build.py assets/animals/GrumpySardineBody/spec.json        # gate: tris, atlas, issues
blender -b --factory-startup -P assets/animals/GrumpySardine/studio_render.py -- assets/animals/GrumpySardineBody/spec.json <out dir> 0.05 --merge --rear
```
Then stitch `studio_front/side/rear/threequarter.png` into one strip and show it to djacheta.

## Done
- **Face v13 approved** by djacheta (2026-12-04): 14 wide, 16 tall with the jaw, 0.25-stud cubes, exact sheet palette (#3F6690 deep, #7AA3CC mid, #C6DCEF belly, #2A3440 slate, #F4F3EC eye white and teeth, #14181E pupil, #E2A33A brow, #D9726A pink). It has two-section mustard brows (inner over the pupils, outer tip lifted), a dark-blue forehead ridge, 3×3 pupils with 2×3 whites, one thick pale jaw (4 rows, 3 cubes in front of the face) with a stepped chin, two 2×2 teeth sunk halfway into the jaw top, small pink cubes and rounded cheeks.
- **Main body v2** built and rendered (front, side, rear, 3/4). It's driven by side-view profiles in `body_proto.py` `PROFILE` (top, bottom and half-width along z): highest just behind the forehead, fullest belly in the middle, the rear narrowed to about 45% (6 wide × 7 tall tail joint at z 18). Colour bands are based on height within each slice, so they follow the curve. Fish is 14 × 16 × 22 voxels (3.5 × 4 × 5.5 studs), 1,388 tris, gate passes.

## Verified
- Pipeline gate (`build.py`) on every version: no issues; body v2 = 1,388 tris, 1 atlas page.
- Renders checked by eye after every change. Not run: rbxtest or Studio import (nothing in Studio yet).

## Not done / next
1. **Show djacheta body v2 and wait for approval or changes.** Known weak spot: the rear view shows many thin horizontal steps on the top of the back (`ROUND_TOP = 2.0` makes a round back but small steps). If djacheta asks for fewer steps, try `ROUND_TOP` 2.3–2.5 or 2-voxel y-slices on the back.
2. After approval: dorsal fin, then side fins, then tail, each as its own part and approval round (look at the sheet's turnaround and the 3/4 hero). Tail parts on the sheet: Tail1 and Tail2 (forked). Rig from the sheet: Root > Body > Head > Jaw; Body > FinL, FinR, Dorsal; Body > Tail1 > Tail2.
3. Then integrate into `assets/animals/GrumpySardine/spec.json`, add mutations, and rig and animate (a fish needs a new swim template). Import into Studio.
4. **Scale decision for djacheta:** the sheet says 3 studs, but the approved head alone is 4 studs tall at 0.25-stud cubes. Setting `grid` to about 0.1875 makes it 3 studs tall without changing the model.

## Watch out
- **djacheta's rules:**
  - Head and face are locked.
  - Keep the exact palette; no new colours or shading variants.
  - Don't exaggerate corrections: change only what's asked, and by a small amount.
  - Broad, staggered chunky blocks, not many small cubes or thin strips.
  - Back up before every edit.
  - Render all views every time.
  - Free tools only.
- **Grid limits** (explain them, don't fake them): sizes change in whole voxels. Two mirrored 2-wide teeth can only have an even gap (0 merges them into one bar, so 2 is the minimum). A 2-voxel tooth can't shrink by 10–15%.
- The Voxel Animals / Catch a Pet models, Sardoinky and Fish Can are style references only; never copy their assets.
- **This repo:**
  - **On `main`.** Uncommitted changes that aren't from this work: `studio/SKILLS.md` (whitespace reformat) and the grow-a-monster test reports. Decide what to do with them.
  - **This handoff isn't committed.** Commit it on a task branch, not `main`.
- **Private studio-intel** (`$env:USERPROFILE\GitHub\studio-intel`) is 9 commits ahead and not pushed: djacheta left the Life-is-Roblox33 org and needs username34577 to re-invite them, then run `upload_batch.py intel sync`.
- Start the new chat with `/studio-start`, or just "read the latest handoff in studio/handoffs/ and continue".
