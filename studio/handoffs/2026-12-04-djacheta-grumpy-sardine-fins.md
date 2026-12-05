---
date: 2026-12-04
developer: djacheta
task: Grumpy Sardine voxel model (face + body approved; dorsal and pectoral fins v1 built but NOT done, need a little more work)
branch: main (no repo source changed; the model lives outside the repo)
---

# Handoff 2026-12-04 · djacheta · Grumpy Sardine fins

Follows `2026-12-04-djacheta-grumpy-sardine-model.md` (read that for the face history and djacheta's rules).

## Task
Build the **Grumpy Sardine** (Rare, Cannery) as a voxel pet with the local Voxel Animal Pipeline, one part at a time, with djacheta approving each part before the next. Reference: `assets/sheets/cannery/GrumpySardine.png` in the pipeline folder.

Order: **Face ✅ → Main body ✅ → Dorsal + pectoral fins (v1 built, needs a little more work) → Tail → Rigging and animation.** Never start the next part before djacheta approves the current one, and never change an approved part.

## Where things are (all outside this repo)
Pipeline: `$env:USERPROFILE\Roblox Tools\Voxel Animal Pipeline\` (not a git repo). In `assets/animals/GrumpySardine/`:
- `head_proto.py` → `GrumpySardineHead/spec.json`: face v13. **Locked.**
- `body_proto.py` → `GrumpySardineBody/spec.json`: face + main body v4 (parts Body > Head > Jaw). **Locked.**
- `fins_proto.py` (new) → `GrumpySardineFins/spec.json`: reads the body spec unchanged and only adds three parts, each with its pivot at the attachment point, parent Body:
  - `Dorsal`: top centreline from z 5 to 13 (just behind the forehead crown), four 2-long steps rising to the rear, peak y 20 (4 voxels above the crown, about 25% of the 17-voxel body), 2 wide with a 4-wide foot row hugging the back, all `deep`. Pivot `[0, 17, 9]`.
  - `FinR` (+x) and `FinL` (mirror): stepped paddle on the lower-middle flank (y 4–7, z 6–10), sweeps back and droops (lower rows start further back; the outer lip starts one row lower). Root 2 layers thick that follow the body surface, plus a 1-thick lip. The inner layer is `mid` (subtle accent), the outer layers `deep`. Pivots `[±root_x, 6.5, 7]`.
  - Asserts: no fin voxel overlaps the face or body; FinL is the exact mirror of FinR.
- `studio_render.py`: Blender preview. New flags this session: `--top` (top view) and `--res N` (image size, default 900). `--merge --rear` as before.
- `spec_gen.py`: old full-fish generator; its tail code and Tail1/Tail2 pivots can still be borrowed.

Backups in `backups/`: `face_v13_APPROVED`, `body_v2`, `body_v3_pre`, `body_v3`, `body_v4`, **`body_v4_APPROVED`** (head + body scripts, both specs, renders, `APPROVED.txt`), **`fins_v1`** (current fins script, spec, renders). Renders: `renders/Body-v4-views.png`, `renders/fins_v1_{front,side,rear,top,threequarter}.png` (1600 px), `renders/Fins-v1-views.png` (strip).

Commands (Git Bash, from the pipeline folder; Blender is `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`):
```
python assets/animals/GrumpySardine/fins_proto.py
uv run python tools/voxel/build.py assets/animals/GrumpySardineFins/spec.json        # gate: tris, atlas, issues
blender -b --factory-startup -P assets/animals/GrumpySardine/studio_render.py -- assets/animals/GrumpySardineFins/spec.json <out dir> 0.05 --merge --rear --top --res 1600
```
Then stitch front, side, rear, top and 3/4 into one strip and show djacheta.

## Done this session
- **Body v3** (djacheta's 8-point brief): deeper belly lowest just behind the jaw, back held high through the front half then curving down, rear converging on a small centred joint, notch behind the jaw blended, back built from 3-long × 2-row staggered blocks, pale belly a row higher, mirror check.
- **Body v4** (6-point brief): rounder cross-section (stepped sides instead of tall walls), stepped crown (top layer at least 4 wide), belly colour following the curve, colour boundaries stepping ±1 row per 3-voxel segment in fixed patterns (mid band always ≥ 2 rows), head-to-body blend stepping in one voxel per slice over z 4–6. 14 × 17 × 22 voxels. **Approved by djacheta** and saved as `backups/body_v4_APPROVED`.
- **Fins v1** built: dorsal + both pectoral fins as separate parts, described above. With fins: 20 × 21 × 22 voxels (5 × 5.25 × 5.5 studs at 0.25).

## Verified
- Pipeline gate on every version, no issues: body v4 = 1,306 tris; fins v1 = 1,496 tris, 6 parts, 1 atlas page.
- Mirror symmetry asserted by the scripts; no fin/body overlap asserted.
- Renders checked by eye after every change.
- Not run: rbxtest or Studio import (nothing in Studio yet).

## Not done / next
1. **Fins are NOT done.** djacheta saw fins v1 and said they still need a little work; the exact changes weren't given yet. Start the next chat by asking djacheta what to change on the dorsal and pectoral fins, then refine `fins_proto.py` (back up first: `backups/fins_v2` …), re-render all five views at `--res 1600`, and get approval. Don't start the tail until the fins are approved. Change only what is asked, by a small amount.
2. After approval: **tail** (sheet: Tail1 + forked Tail2, Body > Tail1 > Tail2), attached to the 4 × 4 rear joint at z 18, centred near y 9. Its own approval round.
3. Then merge into `assets/animals/GrumpySardine/spec.json`, mutations, rig and animate (a fish needs a new swim template), import into Studio.
4. **Scale decision for djacheta, still open:** the sheet says 3 studs; the fish is now about 4.25 studs tall without the dorsal fin (5.25 with it) at 0.25-stud cubes. Setting `grid` to about 0.1875 shrinks it without changing the model.

## Watch out
- djacheta's rules: head, face and body are locked; exact palette only; small changes, only what's asked; broad staggered blocks, no thin strips or single-cube speckle; back up before every edit; render all five views every time; free tools only.
- Per-column colour offsets made single-cube speckle on the stepped flanks in v4's first try; per-segment patterns along z read better.
- The Voxel Animals / Catch a Pet models, Sardoinky and Fish Can are style references only; never copy their assets.
- **This repo:** still on `main`. Not committed: this handoff and the earlier `2026-12-04-djacheta-grumpy-sardine-model.md`, plus unrelated changes (`studio/SKILLS.md` whitespace, grow-a-monster test reports). Commit the handoffs on a task branch (`/studio-end`), not `main`. `studio.py start` warns that the git remote points to `djacheta/v22` instead of `Life-is-Roblox33/v2`.
- Private studio-intel is still unpushed until username34577 re-invites djacheta to Life-is-Roblox33.
- Start the new chat with "read the latest handoff in studio/handoffs/ and continue".
