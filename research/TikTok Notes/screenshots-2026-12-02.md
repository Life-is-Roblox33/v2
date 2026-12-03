---
title: "screenshots-2026-12-02"
saved: 2026-12-02
verified:
tags: [tiktok, batch, screenshots]
---

# screenshots-2026-12-02

Back to [[TikTok Notes]] · Workflow: [[Roblox Game Research]] (*Screenshots uploaded in a Claude chat*)

Screenshots uploaded in a Claude chat on 2026-12-02. **The images are not in this repo** (it is public). They stay in the chat, on the phone, and in the local media intake once saved there (`upload_batch.py pending`). Only fingerprints and findings live here. Personal screenshots (own profile, messages, location, notifications) get no row.

**Duplicate check** (`upload_batch.py scan`): exact = same SHA-256; similar = dHash ≤ 6 bits; same subject from another view is judged by looking, and recorded as `same-subject:<sha256 prefix>` in *Relation*.

## Provenance
| Date | Contributor | Source | Items | Class | Analysis |
|---|---|---|---|---|---|
| 2026-12-02 | username34577 | Claude chat upload: phone screenshots of a public slideshow (creator not visible) | 4 images (2 new, 2 in-batch similar) | public-safe (third-party public post; phone UI not described) | full: 4/4 viewed |

## Files
| # | Creator | Subject | Fingerprint | Relation | Outcome |
|---|---|---|---|---|---|
| 01 | unknown | Ground-spike ability, frame 1: before the cast (empty plaza, cursor on target) | sha256:32a8ad7a65e9f40ced15f7be630db236d0af4d02aac6e1663a2c0aedb36593c7 dhash:600c4e1c92736c2d | | Visual Playbook (VFX) |
| 02 | unknown | Frame 2: tall cone spike erupts at the cursor, cracked slab ring at its base | sha256:57110f5f2b5f36d3cf00cb0f266dac4f3fa818800174657cd5a12c204561ac01 dhash:600c4e0c92716c09 | | Visual Playbook (VFX) |
| 03 | unknown | Frame 3: radial white shards and dark debris specks burst from the base | sha256:84cb646ac2b296a5f7d9ca223140eff757c9c84a5fb705cfd813530c2f29d2a0 dhash:600c6e4c91726d2d | | Visual Playbook (VFX) |
| 04 | unknown | Frame 2 again with the viewer UI hidden; the strip shows slide 4 of 11 | sha256:dedbea675e83f99d57390b4499d796afdfb96b55ca98637a8d923b9a9acb30f2 dhash:600c4e8c71916464 | same-subject:57110f5f2b5f | Visual Playbook (VFX) |

## Findings
**Source:** phone screenshots of a slideshow (slide 4 of 11) of a Roblox ability showcase; the creator and post were not visible, and no game can be identified. The thumbnail strip shows the rest of the set: three spiky icons (a horned spiky creature head, a spiky orb, a white starburst), more spike shots (one with two spikes) and a white swirl ring around the character. **Observed** only; frames are stills, so timings are unknown.

**What makes it work** (Observed):
- **Targeted at the cursor's ground point, at range.** The spike rises where the player clicks, metres from the character. This is a placed AoE, not a melee hit.
- **Layered impact,** matching the vault ladder ([[VFX Design Playbook]]): a cracked, tilted slab ring (crater) anchors the spike to the floor; a tall white cone with small secondary spikes at its base is the body; a radial burst of white shard cards plus dark specks is the secondary; the spike then stays as residue (frames 2 and 4).
- **One colour and one shape language:** white or ice with jagged points in the effect and in all three icons. The ability icon previews the effect.
- **Readable on a flat grey plaza:** a single bright, tall silhouette with high value contrast; the dark specks keep the white burst from washing out.

**Against the vault:** the impact ladder, debris and crater are already covered ([[VFX Design Playbook]], [[Destruction and Fracture]]). New here: the cursor-targeted placement, and the icon matching the effect's shape. Player-cast spikes showed no ground telegraph; enemy versions should have one ([[AoE Telegraphs - Readable Ground Warnings]]).

## Actionable knowledge
| Finding | Status | Where it went | Skill change? |
|---|---|---|---|
| Ground spike: crater ring + cone body with base spikes + radial shards and dark specks + lingering spike | Observed; matches vault guidance | [[Visual Playbook]] | No |
| Ability icon repeats the effect's shape and colour | Observed | [[Visual Playbook]] | No |
| Enemy ground spikes need a telegraph first | Vault guidance | Linked | None |
<!-- Each technique also goes into [[Visual Playbook]] (one row per technique; add evidence to an existing row). -->
<!-- Only Verified findings may be proposed for a production skill, through a PR the owner approves. -->

## Open questions
- Slides 1–3 and 5–11, the creator, and the timing (a video would show the rise speed and how long the spike lingers).
