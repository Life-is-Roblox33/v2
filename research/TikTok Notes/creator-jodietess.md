---
title: "Creator: @jodietess (3D asset showcases)"
creator: "@jodietess"
source: https://www.tiktok.com/@jodietess
saved: 2026-12-01
verified: 2026-12-01
tags: [tiktok, creator, showcase, 3d-modeling, weapons, ugc]
---

# Creator: @jodietess (3D asset showcases)

Back to [[TikTok Notes]] · Batch log: [[screenshots-2026-12-01]] · Vault: [[Stylised Weapons From a Concept]], [[Keeping a Mixed Asset Library Consistent]], [[Chibi Character Rules in Practice]], [[UGC Pricing Limiteds and Marketplace Rules]]

**Coverage: partial.** 13 distinct screenshots (17 files; 4 were exact duplicates), shared from phone on 2026-12-01. **No post URLs or video IDs**, so none of this is in the video table of [[TikTok Research Index]]. The screenshot hashes are listed in [[screenshots-2026-12-01]]. The profile was not browsed.

**What it is:** a 3D artist's portfolio. Every image is an asset pack in Blender or Roblox Studio with the TikTok watermark. No gameplay, prices, captions or methods are visible. **No specific game can be identified** from these images. The packs suit shooters, weapon simulators, police roleplay and pet collection games.

## What each screenshot shows
| # | Subject | What's on screen | Takeaway |
|---|---|---|---|
| 03 | Toon-outlined guns, 15 | Thick dark outlines, flat saturated colours, painted edge highlights; pistol, minigun, flamethrower, sniper, rocket launcher, shotgun, a dragon-head SMG, an ice-spike rifle, a heart blaster | A strong cartoon read at phone distance. The outline is the style; see *Toon outlines in Roblox* below |
| 04, 07 | Gun library in Blender (same scene, 2 views) | Viewport stats: **2,028 objects, 137,786 vertices, 266,792 triangles**; about 50 untextured, flat-colour guns (SMGs, pistols, revolver, shotguns, snipers, bows, launchers, minigun) | Arithmetic: about 5.3k triangles a gun, and about 40 objects a gun. Join each gun into one or a few meshes before import ([[Keeping a Mixed Asset Library Consistent]]) |
| 06 | 10 elemental swords | One shared guard, grip and pommel template. The element comes from the blade material, a wrapping ribbon (fire, void, blood), vine (nature) or lightning, the gem colour and the grip wrap colour. Sets: steel, ice, fire, void, nature, holy, water, blood, love, lightning | **Element-swap kit**: one template, a few swappable layers. Matches the vault's "many weapons, one pipeline" rule |
| 10, 14 | Yellow/purple cartoon AK; the same AK in Studio beside a voxel hyena (`AK Gun.rbxl`) | Chunky bevelled shapes, engraved stripes; in Studio under the default sky | The artist checks the asset in Studio, not only in Blender. Our [[Skill - Roblox Asset Import]] does the same |
| 12 | Pistol skin ladder, 13 skins on one base | **Tier 1** (6): recolours only (matte black, tan grip, silver, tan slide, blue accent, white with blue lines). **Tier 2** (5): surface trim and emblems (purple stripes, white-gold filigree, orange neon lines, gold winged crown, purple crystal cracks). **Tier 3** (2): silhouette-breaking spikes plus a dangling charm (ice, red demonic) | The clearest visual rarity ladder in the vault; see below |
| 13 | 23 themed hammers | Wood, ice crystal, lava, angel/gold wings, toxic slime, rainbow/candy, spiked stone, electric, mushroom log, shark, void, hazard stripes, crystal, lollipop, cyber, gold crown, skull, flowered log, cosmic ring | A reusable **theme vocabulary**; the same themes recur on the swords, guns and shells |
| 09 | 30+ cube characters, rigged | One cube body; identity from a topper or hat (strawberry, frog hood, mushroom cap, shark hood, sushi, boba, angel halo, cowboy hat, treasure chest), colour and one small prop. Bones visible under each | Pet-collection recipe: one rig and one body, many swappable toppers ([[Pet Hatching and Following End to End]]) |
| 18 | 9 shell models imported to Studio | Snail or hermit-crab style shells themed ice-wing, gold, lava, cosmic, bee, crystal. The 3D Importer queue lists a reference-shells asset whose Creator column shows a different account | Possibly commissioned work for another creator (**Unverified**; the account name is left out on purpose). Same theme vocabulary on a new item type |
| 11 | Police roleplay props, 14 | Taser, handcuffs, baton, pepper spray, flashlight, radio, report clipboard, field notebook, medical case, tablet, speed gun, traffic wand, battering ram, riot shield | Shows what a police RP kit includes, but the textures carry **real marks** (NYPD, TASER, SABRE). Avoid; see below |
| 05 | Hoodie and joggers on a rack | Black set with a pink, blue and yellow splat-star print and curved lettering | UGC/clothing work |
| 08 | 3 luxury handbags | Close replicas of a famous trademarked designer bag in croc and pebbled leather | UGC luxury replicas. **IP risk**; see below |

## What we learn (merged with existing notes)
1. **Rarity ladder on one base mesh** (screenshot 12). Colour only, then trim and emblems, then a broken silhouette. This is field evidence for the rule in [[Stylised Weapons From a Concept]] (reserve flames, spikes and glow for top tiers). It adds a concrete three-step recipe. Keeping the base mesh lets every skin reuse the same grip, attachments and animations; this is inference, not shown. Added there as a short field note.
2. **Element-swap kit** (screenshot 06). A set of 10 from one template plus swappable layers is the cheap way to fill a collection. It fits the parameterised-generator advice in the same note.
3. **Shared theme vocabulary** (screenshots 06, 09, 13, 18). The same ~15 themes (ice, lava, void/cosmic, nature, angel/gold, toxic, candy/love, electric, shark, skull) repeat across weapons, pets and shells. For a collection game, one theme list across categories makes sets readable and allows set bonuses. **Unverified** design inference.
4. **Toon outlines in Roblox** (screenshot 03). Roblox has no general outline shader for meshes. Our `roblox-asset-import` skill already rules out inverted-hull outline meshes in game ("Outline hulls double triangles; avoid them in game meshes"). That leaves outlines painted into the texture, or the `Highlight` instance, which is limited in how many show at once (check the engine docs). **Unverified** until tested on a phone; a still can't show which one the artist used.
5. **Budget check** (screenshots 04, 07). About 5.3k triangles a gun is fine for held weapons. About 40 loose objects a gun is not: join them before export. The flat-colour, untextured look matches [[Untextured Stylised Modelling Start Here]] and [[The Gradient Palette Texture Workflow]].
6. **Avoid real marks and brand replicas** (screenshots 08, 11). Police props with real agency and product names, and replicas of trademarked designer goods, are IP risks on Roblox. The marketplace rules in [[UGC Pricing Limiteds and Marketplace Rules]] and the platform rules in [[Roblox Policies Ratings and Compliance]] apply. For our games, use fictional insignia and original designs. **Partially verified**: Roblox's terms forbid infringing content; how it is enforced on any one item is not verified.

## Worth it?
**Medium, for art direction.** Good visual references for rarity ladders, set design and stylised weapons. There's no method, pricing or gameplay to learn. Contact or commission details were not captured, and no outreach is planned.

## Open questions
- Post URLs or IDs (add them here so [[TikTok Research Index]] lists them).
- Whether the toon outline is texture-painted or a mesh hull (needs the video, not a still).
- Which game the shells were made for (Unverified commission).
