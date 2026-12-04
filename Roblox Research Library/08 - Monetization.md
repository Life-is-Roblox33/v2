# 08 · Monetization: the 15 most important principles

This is high stakes: before shipping anything that takes Robux, read the full vault notes cited here (their **Common mistakes** and **Checklist** sections). Roblox policies change often, so check *[[Policy and Age Rules 2026]]* and the Roblox docs at build time.

## Design principles
1. **Sell scale, convenience, expression and time, not wins.** In PvP, nothing paid should beat a free player. *Case Study - Brookhaven RP*; *Case Study - Fisch* ("passes sell convenience before power"); *Case Study - Tower Defense Simulator*.
2. **If anything with gameplay effect is paid, it must also be earnable,** with a free rotation in ranked play. *Teardown - BedWars* ("make every one earnable and keep a free rotation in ranked").
3. **Cosmetic-only stores are the cleanest and safest under policy.** *Teardown - Evade*.
4. **Each product tied to one moment:** sell a revive at death, not in a menu nobody opens. Keep the store small. *Case Study - Doors* ("at most a handful of products, each tied to one moment"; free revives also exist).
5. **A price ladder of 3–5 rungs per category, where value per Robux grows with size.** *[[Pricing and Store Design]]*; *[[Robux Price Points and Offer Design]]*.
6. **Don't sell currency players have nothing worth spending on.** *[[Pricing and Store Design]]*.
7. **Event currency only works during the event; multiplier passes are cheap and expire with it.** Announce items before they're retired. *Case Study - Adopt Me*.
8. **Real discounts and real end dates.** "70% off" must be worked out from real prices; no countdown timers on permanent prices. *[[Pricing and Store Design]]*; *[[Ethical Design and Player Trust]]*; *[[Limited-Time Offers - Design and Ethics]]*.
9. **The parent test:** could a parent see exactly what their child gets, in plain words and in Robux, before paying? *[[Ethical Design and Player Trust]]*.

## Rules and implementation
10. **Paid random items show their odds** as real percentages, worked out from the same table the server rolls from, adding up to 100%, and updated live for active boosts. Honour `ArePaidRandomItemsRestricted` on the server. *[[Paid Random Items and Odds Disclosure in Practice]]*; *[[Policy and Age Rules 2026]]*; *[[Regional Compliance - Paid Random Items and Country Rules]]*.
11. **Exactly one script owns `ProcessReceipt`.** It grants and marks the receipt in **the same save**, with no yield in between, **saves, then returns `PurchaseGranted`**, and never grants from client signals. *[[Developer Products and ProcessReceipt]]* (section 3 has a full, correct implementation).
12. **Game passes:** one server-side ownership cache, refreshed on join and on purchase. If ownership is unknown, retry; never store it as "false". Never grant from a client remote. Use custom icons. *[[Game Passes]]*.
13. **Never hard-code prices:** read them with `GetProductInfoAsync`, which handles regional, test and Plus prices. *[[Monetization Overview]]*; *[[Pricing and Store Design]]*.
14. **Keep your own purchase log,** because Roblox doesn't keep per-user purchase history for you. *[[Monetization Overview]]* (Docs); *[[Purchase Receipts and Purchase History in UI]]*.
15. **Other income:** rewarded video ads (opt-in, a reward for watching), Premium payouts and Creator Rewards (based on engagement). *[[Ads and Rewarded Video]]*; *[[Subscriptions and Premium Payouts]]*. RDC 2026 *Mastering Monetization* [U] is the newest official source to watch.

## From RDC 2026 "Mastering Monetization" [W]
[Video](https://www.youtube.com/watch?v=hoMbv_R8AMU). Gemini watched it on 2026-12-04; these are **Roblox's own figures as presented in the talk**, not independently verified. Roblox has an interest in these results, so treat them as *platform claims*. Check the current Creator Hub docs before acting, since some features roll out over time.

**Store and platform features**
- **Item metadata:** give every in-game item a clear name, description and thumbnail. Roblox is surfacing items outside games ("Items Picked For You", search), and items without thumbnails are likely excluded (03:31).
- **Shopping bag icon:** turning on the opt-in shopping bag icon in the top bar was linked to **6× higher Robux spend** in Roblox's comparison (05:10).
- **Robux tab inside the game:** a survey found players left games to buy Robux because they thought the web had better deals (05:35).
- **Game Pass Free Trials:** **≥4% more Robux spend and spenders** in Roblox's experiments (06:20).
- **Roblox Plus:** subscribers play **2× longer** and spend **up to 7× more**. Creators get **750 Robux per Plus subscription started in their game** (07:00).

**Rewarded video**
- Viewers are mostly **non-payers**, so per Roblox it doesn't eat into purchases. **27%** of games using it earn more than 10% of their income from it (08:50).
- Rotate the rewards to avoid fatigue. "Join with Reward" on the game's page needs no code (11:20).
- Put ads at natural friction points, e.g. a revive after death (creators of *Ink Game* and *Adopt Me*).

**Ads (user acquisition)**
- 71 of the top 100 games run sponsored ads. A randomized study of 21 campaigns showed a **median 14% lift in sessions and 10% lift in D7 retention** (13:10).
- **Earnings objective:** about 2 in 3 games reinvesting up to 4% of daily earnings got more than 100% return on ad spend. Case: *Ink Game* spent $250/day and got 277% ROAS (15:15).

**Process**
- Collect community ideas, but **A/B test them**. *Adopt Me* notes that heavily requested features often fail in A/B tests (20:30).
- Retention comes first; monetization follows engagement.

## Build order (reasoning)
First make the game fun for free players. Then add 2–3 convenience passes (e.g. 2x cash, auto-collect) and cosmetics. Then add one product tied to a moment (e.g. a revive). Only later, if the design needs it, add battle passes and seasons (*[[Battle Pass and Season Design]]*: "retention and content capacity justify a pass").
