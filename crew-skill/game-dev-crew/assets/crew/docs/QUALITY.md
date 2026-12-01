# Quality gates — what "good enough to release" means

*The checks every release must pass, the budgets we hold, and the test hooks that let agents play the game*

## 1. Gates (all active gates must pass for `/release`)

| # | Gate | How it's checked | Active from |
|---|---|---|---|
| G1 | Type check / compile clean | `{{TYPECHECK_CMD}}` | now |
| G2 | Unit and simulation tests pass | `{{TEST_CMD}}` | now |
| G3 | Production build succeeds | `{{BUILD_CMD}}` | now |
| G4 | **Deterministic:** same content + seed + settings → identical game | Snapshot-hash test in `tests/` | phase 1 |
| G5 | **Every level can be generated** from every fixture, at every difficulty | `/content-check` | when content generation exists |
| G6 | **Plays end to end:** a scripted bot can both win and lose each mode | `/playtest` | when the bot exists |
| G7 | No console errors during a playtest | `/playtest` | phase 1 |
| G8 | Within the budgets in §2 | `/playtest` | phase 1 |
| G9 | Code review has no open blocker findings | `/review-code` | now |
| G10 | Balance within the target bands in §3, or a band change approved by the owner | `/balance` | after the first human playtests |

## 2. Budgets
<!-- ADAPT: set real numbers for this game and its weakest target device. -->

| Budget | Limit | Why |
|---|---|---|
| Simulation step at the largest expected entity count, headless | < 4 ms | Leaves room for rendering in a 16 ms frame |
| Draw calls (or the engine's equivalent) | < 150 | Phones and laptops |
| Download size (compressed) | < 400 KB code | Loads fast |
| Decoded audio and texture memory on a phone | < 40 MB audio | Phones kill tabs that use too much |
| **Full-screen flashes** | **≤ 3 per second** | Photosensitive epilepsy guideline (WCAG 2.3.1 "Three Flashes") |
| Screen shake | ≤ 5 px, off with reduced motion | Comfort |
| Smallest on-screen text | 14 px | Readability |
| Touch targets (if touch is supported) | ≥ 44 px | Fingers |

**About the cloud machine.** Agents run the game headless on a machine with no graphics card. Screenshots and correctness checks are trustworthy; frame rates are not the owner's device. Compare them only with earlier cloud runs. Real frame rate is checked by the owner at each phase sign-off.

## 3. Balance target bands (provisional; set after the first human playtests)
<!-- ADAPT -->

| Measure | Easiest | Hardest |
|---|---|---|
| Bot win rate | 85–100% | 25–60% |
| Median game length | 2–5 min | 4–8 min |

The bot is a floor, not a player model: it aims perfectly and has no sense of fun. Bands guide tuning; they are not the goal.

## 4. Network allow-list
Only these hosts may be contacted by the game:
<!-- ADAPT: list hosts, or "none". Keep tools/classify-change.ts ALLOWED_HOSTS in step. -->
- (none yet)

## 5. Test hooks (the contract that lets agents play)
<!-- ADAPT: the real API. Without these, G4, G6 and G10 can't run; building them is the first backlog item. -->

**Headless simulation**, runnable with no renderer:
```ts
createSim(content, opts: { mode, difficulty, seed }): Sim
sim.step(dtSeconds): void
sim.act(action): void          // whatever the player can do
sim.state(): { phase, time, result, ... }
```

**Bot**: a simple autopilot used by `/balance` and G6.

**Live-game hook**: in dev and test builds, a global (e.g. `window.__game`) exposes `ready`, `state()` and actions; URL parameters or flags (`?mode=x&difficulty=2&seed=7&autostart=1`) skip the menus. Hooks are installed only for automated browsers (e.g. `navigator.webdriver`), never for players.
