# 07 · UI and UX: the 15 most important principles

1. **Design for phones first.** Most of the Roblox audience plays on phones. The vault's genre-teardown method tells you to test on a phone first (*[[Simulator and RNG Genre Teardown]]*). Enforce minimums: **12 px text, 44 px tap targets, 8 px gaps, 0 overlaps**, tested at five viewports plus a notched phone. *[[Responsive UI for Phone Tablet Console and PC]]*.
2. **Separate layout from input type.** `TouchEnabled` doesn't mean "this is a phone"; build a device profile instead. *[[Responsive UI for Phone Tablet Console and PC]]*.
3. **Respect safe areas** (notches, Roblox's top bar). *[[Safe Areas and Insets]]*; Repo: [TopbarPlus](https://github.com/1ForeverHD/TopbarPlus) for buttons that match Roblox's own top bar.
4. **Plan HUD zones before building.** Agree a zone map (top-left currency, bottom-right actions…) and put stackable elements in slot rows. Never position things by hand feature by feature. *[[HUD Design]]*; video *The Power of Video Game HUDs* [K].
5. **One goal on screen at a time** during onboarding, and reveal the HUD as systems unlock. *[[First-Time User Experience and Onboarding]]*.
6. **All automatic pop-ups go through one queue with rules** (no celebration on top of a death screen, at most one automatic pop-up per join). *[[Notification Queues and Limits]]*; *[[Retention and Return Hooks]]*.
7. **One open panel at a time, a big close button top-right, and gamepad B closes it.** *[[Menu Archetypes - Shop Settings Codes Rewards]]*.
8. **Buttons show their states:** claim, claimed, locked and **pending**. Pending stops double requests. *[[Menu Archetypes - Shop Settings Codes Rewards]]*.
9. **A motion language: all UI tweens go through one module with named timings.** Exits are faster than entrances and use In easing without overshoot. Accept input from the first visible frame. *[[UI Motion Language and Timing]]*.
10. **Springs for things that should feel alive** (buttons, counters, popping in), tuned by damping and frequency. Repo: [spr](https://github.com/fraktality/spr).
11. **State-driven UI:** UI reads from state and never stores its own truth. Repo: [Fusion](https://github.com/dphfox/Fusion), [Vide](https://github.com/centau/vide); *[[Declarative UI - React-Lua and Fusion]]*.
12. **Long lists are virtualised** (only the visible rows exist). *[[Virtualized Lists and Large Inventories]]*; *Case Study - Dress to Impress* ("item browsing is virtualised and fast on phones").
13. **Confirm destructive and paid actions, and offer undo for building.** *[[Confirmation and Undo Patterns for Destructive and Paid Actions]]*; *Teardown - Welcome to Bloxburg*.
14. **Readability and access:** contrast at least 4.5:1 for text (this fork's `STYLE-SPEC.md`), colourblind-safe palettes, text size options, toggles to reduce effects. *[[Accessibility]]*; *[[Colourblind Palettes Text Size and Tooltips]]*; *[[Comfort Toggles - Flashes Damage Numbers and Hit-Stop]]*.
15. **Respect the brain's limits:** attention and memory are small. Group things, use consistent icons, and show only what matters right now. GDC *The Gamer's Brain* (Celia Hodent) [K]; video *Choice Paralysis* [K].

**Added from Roblox *UI/UX Essentials* [W] (`14`):** use conventions (E to interact, green accept, red cancel), visual hierarchy (bright key rewards, a bigger primary button, space around featured items), contextual buttons on phones, and bulk actions for repeated tasks.

**House style for this studio:** the `lihfolk-ui` skill and `LihFolk Vault V2/21 LihFolk UI Design System`. Read `research/Visual Playbook.md` before any UI pass (fork CLAUDE.md).
