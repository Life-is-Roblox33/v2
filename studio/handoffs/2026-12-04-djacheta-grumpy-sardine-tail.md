---
date: 2026-12-04
developer: djacheta
task: Grumpy Sardine voxel model: fins v2 and tail approved, whole geometry approved; process written down
branch: task/voxel-pet-process
---

# Handoff 2026-12-04 · djacheta · Grumpy Sardine tail (geometry approved)

Follows `2026-12-04-djacheta-grumpy-sardine-fins.md`. The whole process is now the studio standard: `studio/MODELING_GUIDELINES.md`.

## Task
Finish the Grumpy Sardine geometry (fins, then tail) part by part with djacheta's approval, and write the process down for the next pets.

## Done
- **Fins v2 approved:** pectorals one voxel further forward, 5 tall × 4 long, hanging down and back. They reach 2 voxels past the widest flank (v1: 3; 15–20% isn't possible on the grid, so the nearest step down). Medium blue only on the middle root rows; pivots `[±6, 6.5, 5.5]`. The dorsal base row now covers only the flat crown (z 7–11). Backup `backups/fins_v2_APPROVED`.
- **Tail approved (v5)** through `tail_proto.py` (reads the fins spec unchanged):
  - Tail1 stem: 4 wide × 3 tall × 2 long, dark blue, pivot `[0, 8.5, 19]`, parent Body.
  - Tail2 fork: 2 wide, 11 tall (65% of the body), 5 long; each lobe a stepped band (rows 4, 4, 3, 2); 2-deep V notch; all dark blue; pivot `[0, 8.5, 21]`, parent Tail1.
  - v1–v4 were rejected along the way (thin branches, bracket shape, boxy tips); each is in `backups/tail_vN`.
- **Whole geometry approved:** `backups/model_v1_APPROVED` (all four scripts, the renderer, the final spec, five renders and a strip, `APPROVED.txt`). 18 × 21 × 29 voxels, 1,578 tris, gate passes with no issues.
- `studio_render.py` (pipeline, preview only) gained `--row-parts Tail1,Tail2`: those parts merge as horizontal rows instead of vertical slats. Other parts render as before.
- **Grumpy Sardine is the permanent quality benchmark** (djacheta, 2026-12-04):
  - `studio/MODELING_GUIDELINES.md` added (art direction, construction, reference accuracy, 7 stages with approvals, mistakes, QC, technical standards), linked from `studio/README.md` and required by `CLAUDE.md`.
  - Pipeline: read-only `assets/animals/GrumpySardine/BENCHMARK/` (final spec, four stage scripts, renderer, renders, README).
  - `tools/voxel/voxel_kit.py` holds the extracted helpers; `test_voxel_kit.py` rebuilds the approved fins and tail with them and passes.
  - The pipeline's `AGENTS.md` points to the guidelines.
  - Source and renders stay out of this public repo.

## Verified
- Pipeline gate after every version; script asserts for symmetry, no overlap, notch depth, tail height and colour.
- Renders checked by eye at 1600 px. Not run: rbxtest or Studio import (nothing in Studio yet).

## Not done / next
1. Merge into `assets/animals/GrumpySardine/spec.json`, add mutations, rig, build a fish swim template, import into Studio.
2. **Scale decision for djacheta:** the sheet says 3 studs; the model is about 4.25 studs tall without the dorsal at 0.25-stud cubes (`grid` ≈ 0.1875 for 3 studs).
3. Next characters: follow `studio/MODELING_GUIDELINES.md`.
4. Stage 7 open items: joint overlap (the pipeline convention says 1–2 cells; the sardine's fins and tail only touch the body) and grid (pipeline convention 0.1, sardine 0.25).

## Watch out
- Clean up `C:\assets\` on djacheta's PC: stray renders from a run with relative paths (a safety check blocked deleting it).
- Still uncommitted and not part of this work: `studio/SKILLS.md` (whitespace) and the grow-a-monster test reports.
- `git remote` still points to `djacheta/v22`; studio-intel is still unpushed until the re-invite to Life-is-Roblox33.
