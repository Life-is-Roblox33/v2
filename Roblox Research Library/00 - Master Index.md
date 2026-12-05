# Roblox Research Library: Master Index

**What this is:** a curated, checked set of the best GitHub repos and YouTube resources for making Roblox games, plus the most important principles distilled from them. It sits **on top of** this fork's existing knowledge base, the LihFolk vault (`LihFolk Vault V2/`, 60+ folders of in-depth notes with code), and points into it instead of copying it.

Created 2026-12-04 by djacheta with Claude.

## How Claude uses this (for future sessions)
When asked to design or build a feature:
1. **Name the problem** (e.g. "players quit after 2 minutes" or "trades duplicate items").
2. **Look it up:** check this index, then the relevant section file, then the cited vault note (`python "LihFolk Vault V2/_tools/vault.py" "<problem>"`).
3. **Compare options** using the "when / when NOT" lines in each section, and recommend one for *this* game. Don't apply every technique blindly.
4. **Implement** from the worked builds (`12`) following the fork's CLAUDE.md and AGENTS.md (strict Luau, lint, quality score).
5. **Plan the test:** a funnel or metric (`06`), QA notes, and what could go wrong.

## Sections
| File | What's inside | Go here when… |
|---|---|---|
| `01 - Best GitHub Repositories.md` | ~45 repos checked (last commit, tests, strict typing, docs); top 10 explained; spam and archived repos flagged | Choosing a library, learning architecture |
| `02 - Best YouTube Resources.md` | 54 videos checked via oEmbed; top 10 explained; watched/known/unwatched labels | Learning a topic by video; finding talks |
| `03 - Roblox Development.md` | Architecture, Luau, player data, networking, performance, tooling | Writing systems and code structure |
| `04 - Game Design.md` | **20 game design principles** | Judging a game idea or feature |
| `05 - Gameplay Loops and Progression.md` | **20 loop and progression techniques** | Loops, curves, rebirths, drops |
| `06 - Player Retention, Analytics and Live Ops.md` | **20 retention techniques**; analytics; launch and live ops | First session, return hooks, events, metrics |
| `07 - UI and UX.md` | **15 UI/UX principles** | HUDs, menus, mobile layout, motion |
| `08 - Monetization.md` | **15 monetization principles**; RDC 2026 figures | Passes, products, store, ads, compliance |
| `09 - Game Feel and Polish.md` | **20 techniques for fun, satisfying, replayable play** | Making it feel good |
| `10 - Successful Game Breakdowns.md` | 20 Roblox hits: loop, mechanism, the principle to take | Finding a proven mechanism for a game idea |
| `11 - Reusable Techniques.md` | Pattern cards (problem → technique → when not → source) | Quick recipes |
| `12 - Implementation Examples.md` | Where full, reviewed code lives in the vault | Building a system |
| `14 - Watched Talk Notes.md` | Lessons and figures from the talks Gemini watched (RDC analytics, social, onboarding, Onett, GMTK) | Evidence for retention, analytics and A/B testing decisions |
| `15 - VFX, Animation and Sound Tools.md` | The tool stack for effects, animation and sound: what each app is for, cost, what Claude can connect to, AI tools, the asset-to-game workflow | Choosing tools; planning polish for a moment (VFX + animation + sound together) |
| `13 - Research Backlog.md` | Videos to watch, knowledge gaps, how to add resources | Continuing the research |

## Mapping to the original request's 14 knowledge sections
Roblox Development, Luau, Architecture, Performance, Multiplayer (technical) → `03` · Game Design → `04` · Gameplay Loops and Progression/Rewards → `05` · Player Retention, Analytics, Launch and Live Ops → `06` · UI/UX → `07` · Monetization → `08` · Game Feel and Polish → `09` · Multiplayer and Social (design) → `04` (#9–12), `06` (#13–15), `09` (#15)

## Trust labels used throughout
- **Docs:** Roblox documentation (often via the vault's citations).
- **Vault:** a LihFolk note, cited as *[[Note title]]*.
- **Repo:** a library's own README or measured code signals.
- **Opinion / reasoning:** a recommendation's logic, not a measured fact.
- **Video notes:** **[W]** watched by Gemini this session · **[K]** a known talk, notes from prior knowledge, not re-watched · **[U]** not watched yet; expected content only.

## Quick links into the vault
- Start pages: `00 Start Here.md`, `ROUTER.md`, `Top Games Case Studies Start Here`, `Game Feel Start Here`, `Economy Design Start Here`, `Live Ops Deep Dive Start Here`, `Worked Builds Start Here`, `Anti-Exploit Start Here`.
- Game research hub (owner's): `research/Roblox Game Research/Roblox Game Research.md`.
