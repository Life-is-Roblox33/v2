# 13 · Research Backlog (what still needs research)

## Videos still to watch (Gemini was overloaded during the first pass)
Watch these and turn each one's notes from [U]/[K] to [W] in `02`, and add the lessons to the right section file.

**Priority order**
1. The Retention Playbook | RDC 2025 (`YgyfcMfxQcI`), the full panel; Onett's part is done (`14`)
2. UI/UX Essentials (`lOOvOIJoMi4`)

3. How Server Authority works on Roblox (`hb14MxhZiOU`)
4. Using Roblox Tools to Improve Performance | RDC 2024 (`cWDNVvOh4o0`)
5. Re-watch the [K] classics to confirm the notes: Juice it or lose it, The art of screenshake.
6. **Sardoinky video, minutes 60 onward** (`Y4pWtFFGdiQ`): the endgame of the can-opening reference game. Hourly retries are running.

*Done 2026-12-04 (see `14`): Analytics and Experimentation, The Power of Social, Onett's Fireside Chat, Onboarding Essentials, GMTK Keep Players Engaged, Mastering Monetization (`08`).*

How: `watch` skill with the Gemini engine; ask for numbered lessons with timestamps and data separated from opinion. If Gemini returns 503 errors, try `WATCH_GEMINI_MODEL=gemini-3.8-flash` or retry later.

## Gaps in the knowledge
- **Measured retention and monetization benchmarks** (typical D1/D7/D30, payer conversion by genre on Roblox). The vault notes describe methods, not benchmark numbers. Roblox publishes some in Creator Hub and RDC talks; get them from primary sources only.
- **A case-opening and clicker teardown** for the planned can-opening game. The closest notes are *Tap Simulator REBORN* and *Sol's RNG*.
- **Server Authority (2026 feature):** two official videos exist. Check whether the vault's *[[Server Authority and Validation]]* covers the new engine feature, and update it if not.
- **Roblox Plus, the shopping bag, Game Pass Free Trials and "Items Picked For You"** (from RDC 2026) need checking against the current docs, and probably a vault note.
- **Code review of the top repos:** the first pass measured code signals and read READMEs. A deeper read of ProfileStore, Blink, jecs and Fusion's source would firm up the "techniques" notes.
- **YouTube channels without verified recent uploads:** the first pass didn't confirm whether BrawlDev, Suphi Kaner, GnomeCode and Crusherfire are still uploading in 2026.

## Process for adding a resource (keeps quality high)
1. Verify the link (GitHub search for repos; YouTube oEmbed for videos).
2. Check it's recent and maintained (last commit, video age) and whether the API it uses is deprecated.
3. Extract the techniques into the right section file, citing the source.
4. Label it: [W]/[K]/[U] for videos; Docs/Vault/Repo/Opinion for claims.
5. Score it (six criteria) and place it in the ranked list. Remove weaker entries rather than growing the list past about 50.
