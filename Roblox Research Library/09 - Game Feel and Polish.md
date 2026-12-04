# 09 · Game Feel and Polish: 20 techniques that make games fun, satisfying and replayable

**Rule zero:** fix response before adding effects. Input latency and feedback timing come first; particles come last (*[[What Craft Looks Like on Roblox - Lessons from Top Studios]]*).

## Feedback ("juice")
1. **Same-frame feedback on the client** for every input, while the server decides the outcome. *[[What Craft Looks Like on Roblox…]]*.
2. **Layer the response:** sound, motion (squash, stretch, scale pop), particles, camera, number pop. Each layer adds weight. *Juice it or lose it* [K]; *[[Squash Stretch and Anticipation in UI and Characters]]*.
3. **Scale feedback with importance.** Save the strongest effects (dimming the world, hiding the HUD, slow motion) for the rarest moments. *[[Reward Moments and Celebrations]]* ("Big drops do not feel big: lower tiers already use the strongest channels").
4. **Hit-stop and screen shake, tuned by numbers,** with comfort toggles to turn them down. *[[Hit-Stop and Screen Shake Tuning by Numbers]]*; *The art of screenshake* [K]; Repo: RbxUtil `shake`.
5. **Sync sound to the visual peak.** Measure each sound's onset; sounds with 30–80 ms of silence at the start feel floaty unless trimmed or scheduled early. Preload and pool them. *[[Feedback Timing - Sound Visual and Haptic Sync]]*.
6. **Permanence:** leave traces (shells, lids, coins on the floor, a pile of fish) so the world remembers what you did. *The art of screenshake* [K].
7. **Springs, not linear tweens,** for anything physical-feeling. Repo: [spr](https://github.com/fraktality/spr).
8. **Haptics on mobile and gamepad** for big moments only. *[[Feedback Timing - Sound Visual and Haptic Sync]]*.

## Forgiveness (feels good because players don't feel cheated)
9. **Coyote time, input buffering and generous hitboxes.** *[[Input Responsiveness Buffering and Coyote Time]]*; *[[Aim Assist and Generous Hitboxes]]*; video *Why Does Celeste Feel So Good to Play?* [K].
10. **Quick respawn and spawn protection.** *[[Quick Respawn and Spawn Protection]]*; *Teardown - Arsenal*.
11. **Cooldowns that feel fair:** show them clearly and buffer the next press. *[[Making Numbers Feel Good - Cooldowns Buffering and Coyote Time]]*.

## Rewards that feel big but honest
12. **Suspense built honestly:** the server decides the result *before* the animation; reels only show items you could actually get; "tells" come from the real result. *[[Reward Moments and Celebrations]]* (players accuse games of rigging otherwise).
13. **Keep reveal time under about 10% of playtime,** with a compact auto mode and skipping after the first viewing. *[[Reward Moments and Celebrations]]*.
14. **Numbers that feel good:** income shown as a rate, big-number formatting that never rounds up into a lie ("1.00M" for 999,999). *Case Study - Steal a Brainrot*; *[[Rebirth and Prestige System End to End]]*.

## Chaos, sharing and replay
15. **Shared public moments:** server-wide announcements, a beam over the lucky player, a visible shop everyone races for. *Case Study - Steal a Brainrot* ("main shop visible to every player at once"); *[[Social Design and Multiplayer Play]]*.
16. **Physics comedy, kept under control:** ragdolls and flinging are funny, but debris must be capped and cleaned up. *Teardown - Fling Things and People*; *Teardown - Natural Disaster Survival* ("unbounded physics debris").
17. **Fixed anchors with randomised filler** make runs replayable without losing the designed moments. *Case Study - Doors*.
18. **Randomness plus a skill layer:** a timing minigame on top of a luck roll gives "I earned that" moments. *Case Study - Fisch*.
19. **Personality:** characters that react (a boss who notices your big pull, an NPC who screams at a jumpscare). This is what the Sardoinky video showed, and it's what clips get made of. *(reasoning, from the Sardoinky video notes in this session)*
20. **Polish on a budget:** label each effect "info" (gameplay-relevant) or "decor"; low tiers drop decor first; a single governor enforces particle budgets. *[[Juice on a Budget - Mobile and Low-End]]*.

## When NOT to (reasoning)
- Don't juice everything equally; that's noise. Weight follows importance (technique 3).
- Horror and tension games need restraint; silence and anticipation are the juice there (*[[Genre Playbook - Horror and Story]]*).
- Accessibility: always provide toggles for shake, flashes and hit-stop (*[[Comfort Toggles - Flashes Damage Numbers and Hit-Stop]]*).
