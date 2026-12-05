---
title: Character modeling guidelines (Grumpy Sardine benchmark)
tags: [studio, voxel, modeling, art-direction, workflow, benchmark]
---

# Character modeling guidelines

**Read this in full before you create, change or review any character model.** `CLAUDE.md` requires it.

The approved **Grumpy Sardine** (Can game, Cannery biome, Rare; approved by djacheta on 2026-12-04) is the permanent **quality and art-style benchmark** for every character in the game. Every future model must reach the same craft while staying faithful to its **own** concept art. Take the craft from the benchmark (block construction, depth, polish, review discipline), never its anatomy or proportions.

Status: **Verified on one character.** Every rule below comes from the Grumpy Sardine sessions: djacheta's briefs and corrections, the build scripts, and the renders. Labels: *[Verified]* = measured or approved on the benchmark, *[Rule]* = djacheta's standing instruction, *[Open]* = not settled yet. Update this file when the next character teaches something new (through a PR, like any studio doc).

## Where things are

| What | Where |
|---|---|
| Voxel Animal Pipeline (builder, renderer, sheets, work folders; not a git repo) | `$env:USERPROFILE\Roblox Tools\Voxel Animal Pipeline\` on djacheta's PC |
| **Benchmark reference (read-only)**: final spec, the four stage scripts, renderer, approved renders | `assets\animals\GrumpySardine\BENCHMARK\` in the pipeline |
| Stage backups (every version, approved ones marked `_APPROVED`) | `assets\animals\GrumpySardine\backups\` |
| Reusable helpers (extracted from the benchmark) and their proof | `tools\voxel\voxel_kit.py`, `tools\voxel\test_voxel_kit.py` |
| Concept sheets | `assets\sheets\<biome>\<Character>.png` |
| Pipeline's own rules (grid, bones, budgets, neon/glass) | `03 Voxel Model\Model conventions.md` in the pipeline |

The benchmark source and renders stay **out of this repo** on purpose: `Life-is-Roblox33/v2` is public, and game source and designs belong in a private repo ([PRIVATE_REPO_ARCHITECTURE](PRIVATE_REPO_ARCHITECTURE.md)). Move them to the game's private repo when it exists.

## 1. Art direction

- **Chunky, polished voxel art.** It reads as a crafted toy, not a pile of cubes. *[Rule]*
- **Rounded silhouettes from stepped rectangular geometry.** Curves come from staggered steps (crown dome, round body cross-section, stepped jaw corners), never from leaving the box shape. *[Verified]*
- **Expressive, recognizable character with a distinct personality.** The benchmark's personality sits in a few strong features: angry two-section brows, narrowed eyes (pupil larger than the white), an underbite jaw with two teeth, a forehead ridge. Find the character's 2–4 signature features on its sheet and make them the strongest shapes. *[Verified]*
- **Clean geometry with intentional depth and layering.** Features stand out from or sit into the surface by whole voxels: the brows are 1 voxel proud, the ridge 1–2, the jaw 3 voxels in front of the face, the eyes recessed into the face plane. *[Verified]*
- **Consistent detail level across characters.** For example, the benchmark's eyes are a 3×3 pupil plus a 2×3 white, and the brows are 2 rows tall. Keep similar feature sizes relative to head size. *[Rule]*
- **No generic cube characters.** A head that is a box with decorations failed review (face versions before v9). *[Verified]*
- One style owner: djacheta approves every stage, which keeps a roster coherent (see `LihFolk Vault V2/60 High-Craft Game Teardowns/What Craft Looks Like on Roblox - Lessons from Top Studios.md` §5, "One owner of style").

## 2. Geometry construction

- **Large rectangular blocks, staggered, instead of many single cubes.** Rules from the benchmark: *[Verified]*
  - Body back built from 3-long × 2-row blocks; neighbouring layers shift by one voxel so block edges stagger.
  - Side bands 2–3 rows tall with different depths (fullest at eye level).
  - Fins and tails are stepped bands: each row further out starts one voxel further back.
- **Organic curves from staggered steps:**
  - Side-view profiles (top, bottom, half-width along z) drive the body, with a superellipse cross-section (exponent 2.0 on top, 2.2 underneath) that gives stepped round sides instead of tall flat walls.
  - A rounded volume cuts the crown, so its steps fall at different depths on the front, side and back.
- **No unnecessary seams, repetitive strips or big flat rectangles:**
  - Colour boundaries step ±1 row per 3-voxel segment in fixed patterns (never per-column offsets, which made speckle).
  - The middle colour band is always at least 2 rows.
  - The crown's top layer is at least 4 wide (no thin ridge).
- **Real three-dimensional facial features**, built into the head volume, not stuck onto a flat face:
  - Recessed eyes.
  - Brows that join the forehead with no gap behind them, filled with forehead colour.
  - A lifted brow tip backed by forehead voxels so it doesn't read as a horn.
  - Cheeks that wrap round the side of the face.
  - Teeth half sunk into the jaw.
- **Every component integrated:**
  - The body continues straight out of the head (no neck notch). Right behind the face it keeps the face's width and steps in one voxel per slice for 3 slices.
  - The tail stem steps one voxel in on every side from the rear joint.
  - Fins hug the body surface: layers follow `side_at` per row, so the lower rows tuck in where the belly curves.
  - The dorsal base sits only on the flat part of the back.
- **No holes, no floating voxels:** fill gaps inside every row and column of a part, drop voxels without a face neighbour, and assert connectivity (`voxel_kit.fill_holes`, `drop_floating`, `check_connected`).
- **Thickness:** appendages are 2 voxels thick (dorsal, tail fin), and pectoral fins 2–3 layers, thinnest at the outer lip. Add area in the side profile, not in thickness. *[Verified]*

## 3. Reference accuracy

- **The concept sheet is the source of truth:** turnaround, 3/4 hero, components, palette, assembly key, poses.
- **Analyze front, side, rear and 3/4 before modelling.** Write down each part's size relative to the body (for example "tail fin 60–65% of body height without the dorsal"), the silhouette, and the signature features.
- **Proportions and silhouette first, details after.** The body was approved as a shape (v4) before any fin existed.
- **Match the reference; don't improvise.**
  - Removed improvisations: a side cheek swell that read as small fins (face v11); a medium-blue tail root that broke the all-blue tail (tail v5).
  - When a sketch or brief from djacheta and the sheet disagree, follow djacheta's newer instruction and say so.
- **Exact sheet palette only.** Quote the hex line above the palette in the script. No new colours or shading variants. *[Rule]*
- Size: the sheet gives a size in studs. Agree the grid and real size with djacheta before import (see §7, Scale).

## 4. Modeling workflow (stages and approvals)

| Stage | What | Benchmark example |
|---|---|---|
| 1. Analyze the concept art | Read every panel of the sheet; list parts, proportions, palette, hierarchy, signature features; agree size and grid | Sheet `cannery/GrumpySardine.png` |
| 2. Face | Head + jaw + eyes, brows, ridge, cheeks, teeth | `head_proto.py`, approved as v13 |
| 3. Main body | Side-view profiles, cross-section, colour bands, blend into the head | `body_proto.py`, approved as v4 |
| 4. Appendages | Limbs, fins, wings, tails: each its own animatable part | `fins_proto.py` v2, `tail_proto.py` v5 |
| 5. Unique details | Character-specific extras not covered above (accessories, markings, props) | (the sardine's details were part of stages 2–4) |
| 6. Complete review | All five views of the whole model against the sheet; final approval; benchmark-level backup | `backups/model_v1_APPROVED` |
| 7. Rigging and animation prep | Merge into `<Character>/spec.json`, bones and pivots checked, joint overlap, scale, then clips | next step for the sardine |

**Rules** *[Rule]*:
- **djacheta approves every stage before the next one starts.** Never start a stage early, even a "quick look".
- **Back up before every edit:** `backups/<stage>_vN/` holds the script, spec and renders.
- **Save every approved stage** as `backups/<stage>_APPROVED/` with an `APPROVED.txt` (what is locked, parts, pivots, size).
- **Never modify approved geometry without djacheta's explicit permission.** Technically, each stage is its own script that reads the previous approved spec unchanged and only adds parts (`voxel_kit.add_parts`), and asserts no overlap with approved voxels (`check_no_overlap`). An approved stage can't change by accident.
- When djacheta says a stage is finished, drop any pending tweaks and back it up as approved.

### Each review round

1. Back up.
2. Change **only what was asked, by a small amount**.
3. Rebuild the stage, then run the gate: `uv run python tools/voxel/build.py assets/animals/<Id>/spec.json`. It must report no issues.
4. Render all five views (§6) and **look at them yourself first.** Fix what reads badly (thin strips, branches, slats, speckle, gaps) before showing anything. Say which tries you threw out and why.
5. Show djacheta one stitched strip (front, side, rear, top, 3/4) and reply to the brief point by point. Include an ASCII side-profile grid of the changed part (rows = y, columns = z) so the shape can be checked exactly.
6. Wait for approval or the next brief.

### Reading briefs

- djacheta writes numbered briefs with % targets and sometimes target sketches. Answer every point.
- **Sizes change in whole voxels.** When a % can't be hit, say so plainly and take the nearest option. Examples: 15–20% of a 3-voxel protrusion means 3 or 2 (−33%); two mirrored 2-wide teeth can only have an even gap.
- A target sketch beats wording: map it cell by cell.

## 5. Mistakes to avoid (all made and corrected on the benchmark)

| Mistake | What happened | Fix that got approved |
|---|---|---|
| Cubic, robotic face | Early faces were a box with features on the front | Rounded crown cut from a volume, staggered side bands, recessed eyes, wrapped cheeks (face v9–v13) |
| Flat features without depth | Brows and ridge on one plane read as stickers | Brows 1 voxel proud with a filled gap behind; ridge stepping 1–2 voxels out; jaw 3 voxels in front of the face |
| Too many single-voxel subdivisions | Thin brow tip, 1-voxel cheek column, per-column colour offsets made speckle | Two broad brow sections; 3×2 cheek block; colour steps per 3-voxel segment |
| Disconnected or floating parts | A brow tip read as a horn; a notch behind the jaw | Forehead voxels behind the lifted tip; head-to-body blend stepping in one voxel per slice |
| Unnatural proportions | Fins too long and sticking out too far (fins v1); tail too big or too small | Measure against the body: pectorals reach 2 voxels past the flank; tail fin 65% of body height |
| Thin, repetitive layers | Back with many thin steps (body v2); tail lobes as thin diagonal branches (tail v1, v3); vertical slats in the render | 3-long × 2-row back blocks; lobes as continuous stepped bands (tail v5); `--row-parts` preview |
| Boxy or bracket-shaped appendages | Square tail tips (tail v4); bracket shape (tail v2) | Stepped front corner on the tips; each row one voxel further back |
| Overcorrecting | Changing more than the brief asked | Change only the named items, by the smallest whole-voxel step |
| Undoing approved work | Risk whenever a stage rebuilds earlier geometry | Stage scripts never write approved voxels; assert no overlap; approved backups |
| Relative paths in Blender | Renders landed in `C:\assets\...` | Absolute paths for spec and output |

## 6. Quality control

- **Five views at 1600 px every round**, all with the same renderer, camera and light, so rounds can be compared:
  `blender -b --factory-startup -P <stage folder>/studio_render.py -- <absolute spec> <absolute out dir> 0.05 --merge --rear --top --res 1600`
  - Add `--row-parts Tail1,Tail2` (or the character's stepped parts) so stepped parts preview as horizontal steps instead of tall vertical slats. Preview only: the game mesh doesn't change.
  - Use absolute paths: Blender resolves relative ones against `C:\`.
- **Compare every view with the matching panel of the concept sheet** and check, out loud:
  - silhouette (front, side, top outlines);
  - proportions (part sizes against the body);
  - colour accuracy (palette names and placement);
  - geometry quality (strips, speckle, gaps, floating bits, flat walls);
  - personality (do the signature features read at thumbnail size?).
- **Gate numbers on every version:** tris within the rarity limit (Rare 5,000; the benchmark is 1,578), parts ≤ 12, one atlas page, no issues.
- **Script asserts on every build:** no overlap with approved geometry, left/right mirror (`x → -x-1`), up/down mirror where the design is symmetric, connectivity, palette, size targets (`voxel_kit.check_*`).
- Before launch, also check in Studio with default lighting, next to a character, in phone view (`research/Visual Playbook.md` → Art style and asset production).

## 7. Technical standards (from the benchmark code)

**Space and scale** *[Verified]*
- Cells: x = right, y = up, z = back; the character faces −Z. A cell `(x, y, z)` spans one cube. The centre plane is x = 0, and the mirror is `x → -x-1`.
- The benchmark uses `grid` 0.25 studs per cell: 18 × 21 × 29 cells = 4.5 × 5.25 × 7.25 studs.
- *[Open]* The pipeline convention is 0.1 studs per cell with the largest dimension 5–8 studs, and the installer scales to the size in `animals.json`. The sheet says 3 studs; the sardine is about 4.25 studs tall without the dorsal. Decide grid and size with djacheta at Stage 1 of every character, and settle the sardine's at Stage 7.

**Spec format** (same as `tools/voxel/voxlib.py`)
- Keys: `id`, `grid`, `pixelsPerCell` 12, `maxAtlas` 1024, `padding` 2, `sheet`, `palette` (name → RGB), `mutationKeep` (eyes, teeth, gums: colours mutations never recolour), `limits` (tris by rarity, parts 12), and `parts` (name, parent, pivot, shapes).
- Stage scripts write one 1×1×1 box per voxel. The builder greedy-meshes them and bakes the look into a texture atlas: `shading` `ao [1.0, 0.95, 0.9, 0.85]`, `cellEdge 0.04`, `jitter 0.015`, `topLight 0.1`. Materials are the atlas only, with closest filtering, so the whole look lives in palette plus baked shading.

**Construction methods per stage** (see the BENCHMARK scripts)
- **Face:** a row table `y → (half-width, front z, back z, corner rounding)`; the crown is cut from an ellipsoid-like volume; features are placed with `put` (mirrored); the jaw is its own part with stepped corners; the head is lifted so the lowest voxel is at y ≥ 0.
- **Body:** a `PROFILE` of `(z, top, bottom, half-width)` keyframes, interpolated (`voxel_kit.lerp_profile`), with a superellipse cross-section (`superellipse_halfwidth`). The upper half uses 3-long slices with 2-row layers and the lower half 2-long slices offset by one. Colour comes from height within the slice, plus fixed segment patterns. Then the blend, hole fill and floating clean-up passes.
- **Appendages:**
  - Dorsal: sits on `top_at` along the centreline, rises toward the rear in 2-long steps, with a 4-wide base row on the flat crown.
  - Pectoral fins: `surface_layers` rows `(u, y, z range)`, with the mirror via `mirror_part`.
  - Tail: `stepped_band` rows mirrored about the centre row.

**Hierarchy and pivots (benchmark)**
- Root > Body `[0, 9, 12]`.
- Body > Head `[0, 5, 4]` > Jaw `[0, 5, 4]`.
- Body > Dorsal `[0, 17, 9]`.
- Body > FinR `[6, 6.5, 5.5]` and FinL `[-6, 6.5, 5.5]`.
- Body > Tail1 `[0, 8.5, 19]` > Tail2 `[0, 8.5, 21]`.
- Rule: each movable piece is its own part, with its pivot on the attachment face (for chains, the child's pivot is the parent's back face). Part names follow the sheet's assembly key and the clip templates' bone names.

**Joints** *[Open]*
- The pipeline convention says limbs should overlap the body by 1–2 cells with the pivot inside the overlap, otherwise gaps open when they turn. The benchmark's fins and tail only touch the body.
- At Stage 7, check posed renders. If gaps show, add overlap voxels **inside** the body to the appendage part. They're invisible at rest, but djacheta still approves them because they change an approved part's data.

**Reusable helpers**
- `tools/voxel/voxel_kit.py` holds: spec reading (`load_spec`, `part_cells`, `taken_cells`), surface probes (`top_at`, `side_at`), placement (`put`, `fill`, `surface_layers`, `stepped_band`, `mirror_part`), body profiles, clean-up passes, the `check_*` asserts, and writing (`add_parts`, `write_spec`, `dims`).
- `tools/voxel/test_voxel_kit.py` rebuilds the benchmark's fins and tail with them and checks every approved part. Run it after changing the kit.

**Roblox optimisation without losing quality**
- Greedy meshing plus a single 1024 atlas page.
- Rigid parts joined by Motor6Ds (no skinning, which bends cubes).
- Stay well under the tris limit; the benchmark uses 32% of the Rare budget.
- Spend detail where the camera looks (face first).

## References used

- The Grumpy Sardine sessions: briefs, renders and approvals (handoffs `studio/handoffs/2026-12-04-djacheta-grumpy-sardine-*.md`).
- `LihFolk Vault V2/60 High-Craft Game Teardowns/What Craft Looks Like on Roblox - Lessons from Top Studios.md` §5 (one owner of style; one base shape, one trait each; spend detail where the camera looks).
- `research/Visual Playbook.md` → Art style and asset production (check every asset in Studio).
- The pipeline's `03 Voxel Model/Model conventions.md` (axes, grid, bones, joint overlap, budgets).
- The private studio-intel note on the Voxel Animals pack: a style reference only. Never copy its assets.
