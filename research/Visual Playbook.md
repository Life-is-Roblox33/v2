---
title: Visual Playbook
tags: [research, visual, playbook, game-research]
updated: 2026-12-02
---

# Visual Playbook

What our screenshot and reference research has taught us, as techniques to apply when we design and build games. **Read this before a style spec, UI, item, VFX or asset pass.** `research_index.py --consult` also searches it, so the design-decision hook brings it up.

Each technique has one row, merged when new evidence arrives (add the source to *Evidence*; don't add a second row). Status: **Verified** (official docs, or tested in our own game), **Observed** (seen in references, not tested by us), **Unverified** (a creator's claim). Only Verified techniques go into production skills, through a PR the owner approves. References are inspiration: take the principle, never the asset, logo, character or exact design.

Maintained by the `game-research` skill (section D) from every uploaded batch. Back to [[Roblox Game Research]] · [[TikTok Notes]]

## Items, skins and rarity
| Technique | How to apply | Status | Evidence |
|---|---|---|---|
| Rarity ladder on one base mesh: recolour → surface trim and emblems → silhouette-breaking spikes, charms, glow | Common tiers change colour only, so the top tier stays special; keeping one base reuses grip, attachments and animations | Observed | [[creator-jodietess]] (pistol ladder); vault [[Stylised Weapons From a Concept]] |
| Element-swap kit: one hilt or base template plus swappable layers (blade material, wrap, gem colour) | Build a set as data (one generator, a table of elements), not as bespoke models | Observed | [[creator-jodietess]] (10 swords) |
| One shared theme vocabulary across item types (ice, lava, void, nature, angel, toxic, candy, electric, shark, skull…) | Lets players read sets across weapons, pets and cosmetics; enables set bonuses | Unverified (inference) | [[creator-jodietess]] (swords, hammers, shells, pets) |
| Collectible characters: one body and rig, identity from a topper, colour and one prop | Cheap variety for pet or collection games; silhouettes still differ through the topper | Observed | [[creator-jodietess]] (cube characters); [[Pet Hatching and Following End to End]] |

## Abilities and VFX
| Technique | How to apply | Status | Evidence |
|---|---|---|---|
| Ground-eruption ability built in layers: cracked slab ring (crater) → tall cone with small base spikes → radial shard cards plus dark specks → spike lingers as residue | Spawn at the cursor's ground hit for a ranged placed AoE; keep it one colour family with a dark accent so it reads on bright floors; follow the vault impact ladder | Observed | [[screenshots-2026-12-02]]; vault [[VFX Design Playbook]] |
| Ability icon repeats the effect's silhouette and colour (spiky white icon → white spike) | Design icon and effect together; the icon teaches what the move looks like | Observed | [[screenshots-2026-12-02]] |
| Enemy ground attacks get a telegraph; player-cast ones can be instant | A ground circle that fills, the same language every time | Vault guidance | [[AoE Telegraphs - Readable Ground Warnings]] |

## Art style and asset production
| Technique | How to apply | Status | Evidence |
|---|---|---|---|
| Chunky toon look: flat saturated colours plus dark outlines reads at phone distance | Outline painted into the texture, or `Highlight` (limited count); **no** inverted-hull meshes in game (doubles triangles) | Observed; outline limits per `roblox-asset-import` | [[creator-jodietess]] (toon guns) |
| Flat-colour untextured weapon library at about 5k triangles per gun, joined per asset | Join loose parts before export; well under the 20k per-mesh limit | Verified (limits, `roblox-asset-import`); Observed (style) | [[creator-jodietess]] (Blender library) |
| Check every asset in Studio, not only in the modelling tool | Default lighting, scale beside a character, phone view | Verified practice (`roblox-asset-import`) | [[creator-jodietess]] (Studio shots) |

## Shop and monetization UI
| Technique | How to apply | Status | Evidence |
|---|---|---|---|
| One-scroll shop: hero boost (server luck) → bundles → limited items → passes → currency ladder with "Popular!" and "Best Deal!" | Matches the vault store structure; bonus labels computed from real amounts | Verified (vault); Observed (template) | [[screenshots-2026-12-01]] (01); [[Pricing and Store Design]] |
| Paid wheel or spin packs show every outcome with odds summing to 100%, live during boosts | Required for paid random items | Verified (Roblox policy) | [[Paid Random Items and Odds Disclosure in Practice]] |
| Struck-through "was" prices only when the item really sold at that price | Otherwise drop the anchor | Verified (vault guidance) | [[Robux Price Points and Offer Design]] |
| Repeatable stackable multiplier whose price rises with each purchase | Chain of developer products, additive, capped, next price shown | Partially verified (mechanics); Unverified (revenue claim) | [[screenshots-2026-12-01]] (02); [[Pricing and Store Design]] |

## Originality and IP
| Rule | Status | Evidence |
|---|---|---|
| No real logos, agency names, product brands or replicas of trademarked designs in our assets; use fictional insignia | Partially verified (Roblox terms) | [[creator-jodietess]] (police props, designer bags) |
| Learn the principle (ladder, layout, readability), never copy a reference's exact model, character, UI art or name | Studio rule | All batches |
