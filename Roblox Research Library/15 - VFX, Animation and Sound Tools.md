# 15 · VFX, Animation and Sound Tools

Which tools to use for effects, animation and sound in our Roblox games, how they connect to Claude, and how they fit together, from making an asset to playing it in game. Researched 2026-12-04 by djacheta with Claude.

**Goal (djacheta):** effects, animation and sound that feel immersive, polished, satisfying and professional, and that work *together* so every action lands. This is the best *combination* for a two-person team, not a list of the most popular apps. The original request was cut off after "…without making"; this note assumes "without making the workflow too expensive or complicated".

**Labels:** **[Docs]** Roblox documentation · **[Vault]** LihFolk note (cited by title) · **[Here]** checked in this session on djacheta's PC · **[Web]** a vendor page or third-party article found on 2026-12-04 (prices and features change; check before buying) · **[Opinion]** our reasoning.

---

## 1. The short answer: our stack

| Job | Core tool (start here) | Add later if needed | Cost to start |
|---|---|---|---|
| **VFX: build** | Roblox Studio's own VFX instances, authored with Claude's **roblox-vfx** skill | **VFX Forge** or **Sine VFX** (an in-Studio editor you operate yourself) | Free |
| **VFX: timing** | **Arc** (free timeline plugin for VFX) | Moon Animator 2 (also does cutscenes) | Free |
| **VFX: textures and meshes** | **Blender** (meshes) + **Krita** or **Photopea** (textures) + the skill's 2,000+ generated textures | **EmberGen** (simulated smoke, fire and explosion flipbooks) | Free |
| **Animation** | Studio **Animation Editor** + **Prompt to Animation** (AI, beta) + **Blender** for custom rigs like fish | **Moon Animator 2** (cutscenes, multi-character); **Cascadeur** (physics-assisted combat posing) | Free |
| **Sound: sources** | **Recording real cans yourself** + Roblox's **licensed audio library** + **Sonniss GDC bundle** | **ElevenLabs** SFX (paid plan) | Free |
| **Sound: editing** | **Audacity** (simple) or **Reaper** (pro; 60-day trial) + **ffmpeg** for batch processing (Claude runs it) | Reaper licence | Free → $60 |
| **Sound: in game** | Roblox **Audio API** (players, emitters, wires, effects) + the **lihfolk-sfx** module | | Free |
| **Music** | Roblox licensed library | **Suno** (paid plan, read the terms) or a commissioned composer | Free |
| **Glue** | **Animation markers** fire VFX and sound on the exact frame | | Free |

### Decision 2026-12-04: free tools only
djacheta chose to use **free tools only**. The stack below is what we use; the paid tools in sections 3 to 6 stay documented for later and are **not** in use.

| Job | Free tool |
|---|---|
| VFX | Studio VFX instances + **roblox-vfx** skill + **Arc** + Ros Particle Editor (optional) |
| VFX textures and meshes | **Blender**, **Krita** or **Photopea**, the skill's generated textures |
| Animation | Studio **Animation Editor** (IK, Animation Capture) + **Prompt to Animation** + **Blender** with the free Blender Animations Plugin; **Mixamo** for NPC motion (licence limits apply) |
| Sound effects | **Our own recordings** + Roblox licensed library + **Sonniss GDC** bundle + **ElevenLabs free plan** only with attribution in the credits |
| Sound editing | **Audacity** + **ffmpeg** (Claude). Reaper's 60-day trial is not a free tool, so it's not used |
| Music | Roblox licensed library only (Suno's free plan is personal use only, so it can't go in our game) |
| AI | Roblox's built-in generators (Prompt to Animation, generate_mesh, texture, material), Animation Capture, text-to-speech |

Paid tools replaced: VFX Forge or Sine VFX → the skill + Arc; Moon Animator 2 → Studio editor + Blender (cutscene cameras get scripted); Cascadeur → Blender; EmberGen → painted and generated flipbooks; Reaper → Audacity + ffmpeg; Suno or a composer → the Roblox library.

**The one install that unlocks the most: Blender.** It isn't on djacheta's PC yet **[Here]**. With it, Claude can make VFX meshes, build fish rigs and animations, and drive Blender directly (Blender MCP or headless scripts). Install it with `setup\onboard.ps1 -Install -WithBlender`.

**Total to start: $0.** The paid upgrades, each only when a real need shows up: Reaper ($60), Moon Animator 2 (~$30), VFX Forge (~$17), ElevenLabs paid plan, EmberGen indie, Cascadeur Indie.

---

## 2. What Claude can connect to

| Tool | How Claude connects | What Claude can do | What you do |
|---|---|---|---|
| **Roblox Studio** | **Studio MCP**, connected and tested **[Here]** | Create and edit particles, beams, trails, lights and post-effects; search and insert Creator Store assets, including audio; run playtests; take screenshots and short videos; run test suites; **generate animations, meshes, textures and materials** (below) | Keep Studio open with MCP on. Judge the feel. Publish |
| **Roblox AI generators** (through Studio MCP) | `generate_animation`, `generate_mesh`, `generate_texture`, `generate_material` are available in this session **[Here; not run yet]** | Make an R15 animation from a text prompt (or upscale R6 to R15), a textured mesh from a prompt, a re-texture, a material variant | Decide whether the result is good enough; clean up or replace |
| **roblox-vfx skill** | Claude's own skill on this PC **[Here]** | Design effects as definitions, preview them frame by frame in a browser simulator of Roblox's VFX instances, generate original textures and meshes, run a polish pass, export a Studio kit | Watch the preview and say what feels wrong |
| **Blender** | **Blender MCP** (the official server, Blender 5.1+) or headless `blender -b` Python scripts **[Vault: Blender MCP]** | Build meshes (slash arcs, shockwaves, debris, cans, fish), rig and animate, batch export FBX/glTF | Install Blender. Review, and fine-tune by hand where it matters |
| **ffmpeg** | Shell, installed **[Here]** | Trim silence, fade, normalise loudness, convert to OGG/WAV, batch-rename, make contact sheets from videos | Nothing |
| **Open Cloud** (Roblox API) | `rbx-open-cloud-usage` skill, with an API key **you** create | Bulk-upload audio and images, then write the ids into a manifest | Create the API key and keep it secret; approve uploads |
| **Reaper** | Scripting (ReaScript in Lua or Python) **[Web]** | Write scripts that batch-render, name regions and level sounds | Edit, layer and listen. Claude can't hear |
| **ElevenLabs** | Its own web API, with your key **[Web]** | Generate many SFX variations from prompts | Pick the good ones; own the paid plan |
| **Moon Animator 2, Arc, VFX Forge, Sine VFX** | No direct connection; they're Studio plugins you operate | Read and edit what they produce (the instances and KeyframeSequences in Studio) through MCP | Animate and author in the plugin |
| **Cascadeur, EmberGen, Krita, Audacity, Suno** | No direct connection | Plan, give settings, check the exported files | Use the app |

**Limits to know:** Claude can't *hear* sound and only *sees* motion through frames. You're the final judge of feel, and Claude is the builder, checker and organiser. Claude never invents asset ids and never edits Rojo-managed scripts through MCP **[CLAUDE.md]**.

---

## 3. VFX

### Roblox Studio's VFX instances (core, free)
- **Best for:** everything that ships. Particles, beams, trails, attachments, lights, Highlight, post-processing (bloom, colour correction, blur), flipbook textures.
- **Why:** it's the only thing that actually runs in game. Every other tool produces these instances in the end.
- **Pros:** free, performant when budgeted, Claude edits it directly. **Cons:** authoring by hand in the Properties panel is slow. Particle features have limits (no true 3D volumes).
- **Connection:** direct (Studio MCP). **Read first:** *[[VFX Design Playbook]]*, *[[Particle Emitters In Depth]]*, *[[Beams and Trails]]*, *[[VFX Performance Budgets and Culling]]* **[Vault]**.

### roblox-vfx skill (core, free, Claude does the work)
- **Best for:** professional-looking abilities, impacts, slashes, auras, reveals, rare-pull bursts.
- **Why:** it's built for exactly this. Effects are definitions you judge frame by frame in a browser simulator of Roblox's own VFX instances, with 2,000+ generated textures, Blender meshes for the parts the effect *is* (a can lid, a shockwave ring), a polish pass and a check before recording. Then it exports a Studio kit. Everything it makes is original, so we own it.
- **Pros:** Claude does most of the work; repeatable; no licensing risk. **Cons:** first run needs Blender and Python libraries (numpy, scipy, Pillow), plus about 250 MB of generated textures. Taste still needs a human eye.
- **What you do:** watch the preview and give notes ("bigger", "slower fade", "too blue").

### Arc (free Studio plugin, recommended)
- **Best for:** *timing*: keyframing particles, beams, lights, screen effects and camera shake on a timeline, like animating a character.
- **Why:** polish is mostly timing, and Arc makes timing visual. **[Web]** Free ("will always be free", per its author). It covers particles, beams, trails, meshes, lighting, screen effects, debris, lightning and camera shake, and it imports VFX Forge projects.
- **Cons:** new and in beta (late 2026), so expect bugs. Third-party.
- **Connection:** none. Claude reads its output in Studio. Source: [Arc DevForum post](https://devforum.roblox.com/t/arc-a-vfx-animation-plugin/4903133).

### VFX Forge or Sine VFX (paid, optional)
- **Best for:** djacheta authoring effects by hand inside Studio, with previews and curve editors.
- **[Web]** VFX Forge: an advanced no-code VFX system; itch.io lists $16.67 minimum, v2.1.0, "in development" ([itch](https://zilibobi.itch.io/vfx-forge), [DevForum](https://devforum.roblox.com/t/plugin-vfx-forge-an-advanced-custom-vfx-system/3867553)). Sine VFX: $7.99 on the Creator Store with an emit window, graph and gradient editors, trail preview, a runtime module and a large asset library ([site](https://sinevfx.xyz/), [DevForum](https://devforum.roblox.com/t/plugin-sine-vfx-a-vfx-plugin-for-roblox-studio-and-library-with-14k-assets/4803771)).
- **Pick one only if you want to author by hand.** Otherwise the skill + Arc covers it. **Security:** buy only from the official listing. Plugins get broad access to your place **[Vault: Plugin Security and Permissions]**.

### Blender (free, the most important install)
- **Best for:** VFX meshes (slash crescents, rings, debris, the can lid that flies off), stylised models, rigging and animation.
- **Pros:** free, industry-standard, scriptable, so Claude can run it. **Cons:** steep learning curve for you, but Claude can do most of the scripted work.
- **Connection:** Blender MCP or headless scripts **[Vault]**. Roblox also publishes a Blender add-on that uploads to Roblox via Open Cloud; Roblox calls it sample code, not an official product **[Docs/Web]** ([Roblox Blender plugin](https://create.roblox.com/docs/art/modeling/roblox-blender-plugin)).

### Texture painting: Krita (free) or Photopea (free, in a browser); Figma for flat shapes
- **Best for:** hand-painted flipbooks, glows, sparkles, can labels, UI-matched effect textures. Our vault has a Figma workflow for flat VFX textures: *[[Designing VFX Textures and Flipbooks in Figma]]* **[Vault]**.
- **Connection:** none. Claude can generate textures with Python (the skill does) and check sizes and alpha.

### EmberGen (paid, later)
- **Best for:** realistic simulated smoke, fire and explosions rendered into **flipbooks** for particles.
- **[Web]** Indie (under $1M revenue): $199.99 licence or $19.99 a month, per an 80.lv report. JangaFX's own page lists other bundles. Check before buying ([80.lv](https://80.lv/articles/jangafx-reduces-the-price-of-embergen-for-indie-users)).
- **Why later:** our can game is cartoony; hand-made and generated textures fit better. Buy it only if a game needs real fire and smoke.

---

## 4. Animation

### Roblox Animation Editor (core, free)
- **Best for:** R15 gameplay clips, quick blocking, IK posing, **Animation Capture** (video to R15 body motion, under 15 s; and face capture from a webcam; beta) **[Vault: AI Animation and Motion from Video]**.
- **Recent:** the Animation Clip Editor now imports FBX and glTF, including several clips per file (Studio beta), and editor and engine interpolation now match ([DevForum beta post](https://devforum.roblox.com/t/studio-beta-animation-clip-editor-improved-importing-and-gltf-support/4260501)) **[Web]**.
- **Cons:** weaker than dedicated tools for per-limb control, mirroring and cameras. Community users ask for more features ([DevForum thread](https://devforum.roblox.com/t/update-on-the-default-animation-editor/4165825)).

### Prompt to Animation (Roblox AI, free beta)
- **Best for:** first drafts of emotes, idles, reactions and NPC motion ("tired worker stretches").
- **[Here]** Claude has a `generate_animation` tool in this session: an R15 animation from text, 1 to 30 s, or R6 upscaled to R15. **[Web]** Third-party guides say it reached Studio beta around 5 Nov 2026 ([guide](https://promptblox.ai/roblox-ai)); not confirmed in Roblox's own announcement.
- **Cons:** drafts, not finished work. Combat needs designed contact frames *[[Combat Animation Craft]]*, and R15 only.

### Moon Animator 2 (paid, ~$30 one-time)
- **Best for:** **cutscenes, trailers, camera moves, several characters and props on one timeline**; mirroring, time-stretch, easing per key **[Vault: Moon Animator and Third-Party Tools]**.
- **[Web]** Reported $29.99 one-time on the Creator Store; check the listing ([source](https://thetoolstrunk.com/how-much-is-moon-animator/)). Avoid "free Moon Animator" builds: they're a security risk **[Vault]**.
- **Cons:** camera and CFrame tracks don't export as animation assets (they need scripts); exported clips can be dense **[Vault]**.
- **When:** the first time we make a trailer, intro or boss cutscene.

### Blender + the Blender Animations Plugin (free)
- **Best for:** **custom rigs** (fish that flop, the boss character, creature followers), complex motion, anything with many bones.
- The open-source plugin (GPL-3.0) **live-syncs** animation between Blender and Studio and transfers easing **[Vault]**. Roblox gotchas (root pose, bone roll, GLB rotated 180°) are in *[[Animation Data from Blender to Roblox]]* and *[[Exporting FBX vs GLB]]* **[Vault]**.
- **Connection:** Claude can script rigs and simple cycles through Blender; you polish the hero moments.

### Cascadeur (paid for export, optional)
- **Best for:** physics-assisted posing, so jumps, hits and falls feel weighty, with AI-assisted in-betweens.
- **[Web]** The free tier exports only Cascadeur's own format, non-commercial. **Indie** (revenue under $100k) adds FBX export, about $8 to $19 a month depending on billing; Pro is $33 to $49 a month ([plans](https://cascadeur.com/plans)).
- **When:** only if we make a combat-heavy game. Not needed for the can game.

### Mixamo (free, with licence limits)
- **Best for:** NPC walk cycles and placeholder emotes. Royalty-free in games, but **never redistribute the raw files** (no free-model packs, no selling the motion) **[Vault: Free Mocap and Mixamo Licensing for Roblox]**.

---

## 5. Sound

### Recording our own sounds (free, highest value for the can game)
- **Best for:** the sounds that *are* our game: can pop, seal crack, lid peel, fish flop, coins. A phone in a quiet room plus real cans, tuna lids, wet sponges and keys. **[Opinion]** Signature sounds nobody else has, with no licensing questions at all.
- **What you do:** record. **What Claude does:** trim, level and name them with ffmpeg, then build pitch and volume variations and the playback module.

### Roblox licensed audio library (free)
- **Best for:** UI clicks, ambience, music beds. Free to use in experiences ([Roblox docs](https://create.roblox.com/docs/audio/assets)) **[Vault: Music Licensing and Audio Upload Rules for 2026]**.
- **Connection:** Claude searches and inserts it directly (`search_asset` with type Audio) **[Here]**. Note: library licences may not cover YouTube trailers **[Vault]**.

### Sonniss GDC bundle (free)
- **Best for:** a big library of professional SFX to layer: impacts, whooshes, water, metal.
- **[Web]** 2026 bundle: 347+ WAV files, 7.47 GB, from 17 vendors, royalty-free; past bundles can't be used to train AI ([Bedroom Producers Blog](https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/), [Rekkerd](https://rekkerd.org/sonniss-releases-gdc-2026-game-audio-bundle/)). Read the included licence.
- **Rule:** raw library files never go into the repo; only edited, uploaded results with a manifest line **[lihfolk-sfx]**.

### Audacity (free) or Reaper (pro)
- **Audacity:** simple and free; fine for trimming and fades. **Reaper:** the game-audio favourite for layering, regions, batch rendering and loudness. **[Web]** $60 discounted licence or $225 commercial, one-time; free updates through version 8.99; 60-day evaluation ([reaper.fm](https://www.reaper.fm/purchase.php)).
- **Pick:** start in Audacity; move to Reaper once sounds need several layers.

### ffmpeg (free, Claude runs it)
- Batch trim, normalise (one loudness standard for every sound), convert, and check sample rates. The vault's audio pipeline requires a loudness table so no sound is suddenly louder than the rest **[Vault: Audio Pipeline]**.

### ElevenLabs Sound Effects (AI, paid plan recommended)
- **Best for:** fast variations ("small tin can lid pops off, cartoony") and placeholder sounds.
- **[Web]** Royalty-free for commercial projects; the free plan requires attribution, paid plans don't ([ElevenLabs](https://elevenlabs.io/sound-effects/gaming)). Check the terms of the plan you generate on, and save a copy **[Vault: AI Audio - Voice Music and SFX]**.

### Music: the library, Suno, or a composer
- **Suno [Web]:** paid plans grant commercial use, but not full ownership. September 2026 terms reportedly tie commercial rights to downloads on Pro or Premier. Free-plan songs stay personal use ([Suno help](https://help.suno.com/en/articles/9601665)). **[Opinion]** Fine for prototypes; for a signature theme, commission a composer with a written grant that covers trailers and streams **[Vault]**.

### Roblox Audio API and the lihfolk-sfx module (core, free)
- **In game:** `AudioPlayer` → `Wire` → effects (EQ, reverb, compressor) → `AudioEmitter` / `AudioDeviceOutput` **[Vault: The Audio API - Players Emitters Wires and Effects]**. Cosmetic sounds play on the client; the lihfolk-sfx module pools and layers sounds and adds pitch variation so repeats don't get tiring **[lihfolk-sfx skill]**.
- **Roblox text-to-speech** (`AudioTextToSpeech`, 10 preset voices) could voice the boss's quick lines; always add subtitles **[Vault]**.

---

## 6. AI tools, ranked by usefulness for us

| Tool | Makes | Use it for | Don't use it for | Connection |
|---|---|---|---|---|
| **Prompt to Animation** (Roblox) | R15 animation | Emote and idle drafts | Final combat moves | Claude, direct **[Here]** |
| **generate_mesh / texture / material** (Roblox Cube) | Meshes, textures, materials | Props, placeholder art, material variants | Hero characters | Claude, direct **[Here]** |
| **roblox-vfx skill** | Effects, textures, meshes | Finished VFX | — | Claude, direct **[Here]** |
| **ElevenLabs SFX** | Sound effects | Variations, placeholders | Signature sounds (record those) | API, with your key |
| **Animation Capture** (Roblox) | R15 motion from video | Emotes and dances you act out | Precise combat | You, in Studio |
| **Rokoko Vision / Move AI / DeepMotion** | Mocap from video | Longer or multi-camera captures | — | You; Claude cleans up in Blender **[Vault]** |
| **Suno** | Music | Prototype music | A signature theme | You |
| **Image generators** | Concept art | Style exploration, thumbnail ideas | Shipping art without review | You **[Vault: AI Image Generation for Icons Thumbnails and Concepts]** |

Rules for all AI output: check Roblox's AI content policy, keep the terms of the plan used at generation time, never ask an AI for asset ids, and score results before shipping **[Vault: Roblox Policies on AI-Generated Content; AI Audio]**.

---

## 7. Workflow: from idea to in game

Every polished action is **one event that fires three things on the same frame**: animation, VFX and sound. The craft notes call it "layer the answer: a sound, a flash, a pause, a shake and a reaction, timed together", scaled with weight *[[What Craft Looks Like on Roblox - Lessons from Top Studios]] §1* **[Vault]**.

```
 Idea / reference (research notes, Visual Playbook)
        │
        ▼
 Spec: what happens on which frame (tap → crack → peel → reveal → toss)
        │
   ┌────┼──────────────────┬────────────────────────┐
   ▼    ▼                  ▼                        ▼
 ANIMATION              VFX                       SOUND
 Studio editor /        roblox-vfx sim →          record / Sonniss / library →
 Prompt to Animation /  textures (Krita, gen) →   Audacity or Reaper (layer) →
 Blender rig            meshes (Blender) →        ffmpeg (trim, loudness) →
 → publish to group     Arc (timing)              upload (Studio / Open Cloud)
 → markers on contacts  → Studio kit              → manifest (id, source, licence)
   └────────────┬───────────┴────────────┬────────────┘
                ▼                        ▼
   Code (Rojo): one "moment" module listens to animation markers
   and plays VFX + sound together (client-side, server validates)
                │
                ▼
   Playtest in Studio (Claude: rbxtest + screenshots/video) → your notes on feel
   → tune → budgets (particle count, sound voices) → ship
```

### Worked example: the can game's "seal cracked" moment
1. **Spec:** tap 6 of 6 → the tab turns gold, a small crack burst, a tin "tink", a slight camera punch.
2. **Sound (you):** record a real can pull-tab clicking. **(Claude):** trim it, make 3 pitch variants, level them to the table, write the manifest line.
3. **VFX (Claude):** a crack burst of metal glints and a gold flash in the roblox-vfx sim, then export the kit. **(You):** watch the preview, give notes.
4. **Animation:** the can's squash and the lid wobble as a short clip (Studio editor or Blender), with a marker named `SealCrack`.
5. **Glue (Claude):** a client module plays the VFX and sound when the marker fires; the server has already decided the roll.
6. **Test (Claude):** a playtest capture frame by frame; check that sound, flash and squash land on the same frame. **(You):** say whether it *feels* right.

---

## 8. What to do next
1. **Install Blender** (free): unlocks the VFX skill's meshes, fish rigs and Blender MCP.
2. **Install the free Studio plugins:** Arc (VFX timing). Optional: Ros Particle Editor.
3. **Download the Sonniss GDC 2026 bundle** and keep it outside the repo.
4. **Record 10 can sounds** on your phone (pull-tab, pop, peel, tap, flop, coins).
5. **First test of the stack:** build the can opening's "seal cracked" moment (section 7) when we start version 1.

## Sources (web, checked 2026-12-04)
[DevForum: VFX Forge](https://devforum.roblox.com/t/plugin-vfx-forge-an-advanced-custom-vfx-system/3867553) · [VFX Forge on itch](https://zilibobi.itch.io/vfx-forge) · [Sine VFX](https://sinevfx.xyz/) · [DevForum: Arc](https://devforum.roblox.com/t/arc-a-vfx-animation-plugin/4903133) · [DevForum: best particle editor (Ros)](https://devforum.roblox.com/t/the-worlds-best-particle-editor-plugin-99-sure/1668424) · [80.lv: EmberGen indie price](https://80.lv/articles/jangafx-reduces-the-price-of-embergen-for-indie-users) · [Roblox IK docs](https://create.roblox.com/docs/en-us/animation/inverse-kinematics) · [Animation Clip Editor glTF beta](https://devforum.roblox.com/t/studio-beta-animation-clip-editor-improved-importing-and-gltf-support/4260501) · [Animation Editor feedback thread](https://devforum.roblox.com/t/update-on-the-default-animation-editor/4165825) · [Roblox AI tools guide (Prompt to Animation)](https://promptblox.ai/roblox-ai) · [NPCMotion: Roblox AI tools](https://www.npcmotion.com/blog/roblox-ai-tools) · [Roblox Blender plugin](https://create.roblox.com/docs/art/modeling/roblox-blender-plugin) · [Moon Animator price](https://thetoolstrunk.com/how-much-is-moon-animator/) · [Cascadeur plans](https://cascadeur.com/plans) · [Reaper purchase](https://www.reaper.fm/purchase.php) · [Sonniss GDC 2026](https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/) · [Rekkerd: Sonniss 2026](https://rekkerd.org/sonniss-releases-gdc-2026-game-audio-bundle/) · [ElevenLabs game SFX](https://elevenlabs.io/sound-effects/gaming) · [Suno: paid plan rights](https://help.suno.com/en/articles/9601665) · [Roblox audio assets](https://create.roblox.com/docs/audio/assets)
