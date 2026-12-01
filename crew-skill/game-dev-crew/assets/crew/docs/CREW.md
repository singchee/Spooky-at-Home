# The crew — who keeps the game good

*How the agent team is organised, what each role checks, and how work flows between them*

## The design principle: agents for checking, not for typing
- **Building is done by one main session** (or one builder agent per feature) with the spec in front of it. Splitting the typing across several "engineer" agents adds handoffs without adding skill.
- **Checking is done by separate agents with fresh context.** A reviewer who didn't write the code isn't anchored on the author's reasoning. That independence is where extra agents pay for themselves.
- **Every check leaves evidence** (a report file and a summary in the pull request) so the owner can see what was checked, not just be told it was.

## Roster

| Command | Role | Question it answers | Can edit code? | Agent file |
|---|---|---|---|---|
| `/chief` | **Chief of Staff**: the owner's single point of contact | What's next, who does it, and what needs the owner? | Builds and coordinates; never signs off its own work | main session |
| `/pitch` | **Game Director** | Is this worth building, and does it fit the game? | Specs only | `game-director` |
| `/plan` | **Tech Lead** | Will this design work, and how do we test it? | Specs only | `tech-lead` |
| `/plan` | **Feel & Access Designer** | Is it readable, satisfying and accessible to play? | Specs only | `feel-designer` |
| `/build` | **Builder** (main session or one builder agent) | — | Yes | — |
| `/fix-bug` | **Bug Fixer** (strict reproduce-first loop) | What exactly broke, and is it proven fixed? | Yes | — |
| `/review-code` | **Code Reviewer** | What bugs pass the tests but break the game? | No | `code-reviewer` |
| `/playtest` | **QA Playtester** | Does it actually run and play, end to end? | No (reports) | `qa-playtester` |
| `/player-test` | **Experience Playtester** | Is it fun, clear and complete? | No (reports) | `player-tester` |
| `/balance` | **Balance Analyst** (optional) | Is it fair across seeds and difficulties? | No (reports) | `balance-analyst` |
| `/content-check` | **Content Checker** (optional) | Does generation survive messy input? | No (reports) | `content-checker` |
| `/critic` | **Critic** | How would a reviewer score it, and what would raise the score? | No (reviews) | `critic` |
| `/scout` | **Scout** (optional) | What would bring players back? (ethics guardrail) | No (idea reports) | `scout` |
| `/sound` | **Audio Director** (optional, creative) | How should it sound? | Yes (audio) | `audio-director` |
| `/visuals` | **Art Director** (optional, creative) | How should it look? | Yes (visuals) | `art-director` |
| `/story` | **Story Writer** (optional, creative) | What do the characters and screens say? | Yes (text) | `story-writer` |
| `/preflight` + `/release` | **Release Engineer** | Has everything been checked, with evidence? | Version and changelog only | — |
| `/debrief` | **Debrief** | What went wrong this week, and which roles earned their keep? | Docs only | — |

**Creative builders vs checkers.** The audio director, art director and story writer *make* things, so their work is still checked by the independent checkers (two-key rule).

## How work flows

```
            OWNER (direction, taste, money)
                 ▲  check-ins, decisions
                 ▼
          CHIEF OF STAFF (/chief, main session)
                 │ delegates
                 ▼
idea ──/pitch──► spec (docs/specs/NNN-name.md)
                    │
                 /plan  (tech + feel review; both must approve)
                    │
                 /build ──► branch with commits + tests
                    │
     ┌──────────────┼──────────────┬──────────────┐
 /review-code    /playtest      /balance    /content-check   (in parallel,
     │              │              │              │           only those the change touches)
     └──── findings ─► /fix-bug loop ◄── findings ┘
                    │
                /preflight  (all gates green, evidence collected)
                    │
                 /release  (PR with evidence → merge per AUTONOMY.md)
                    │
                /debrief  (weekly)
```

**Bugs reported by the owner** go straight to `/fix-bug`, which must reproduce the bug as a failing test before it changes any code.

## Which checks a change needs
<!-- ADAPT: replace the folders with this repo's real layout. -->

| Change touches | Required checks |
|---|---|
| Content loading or generation | review-code, content-check |
| Game logic, simulation | review-code, playtest, balance |
| Rendering, world, effects | review-code, playtest (screenshots of each view) |
| UI, menus, HUD, CSS | review-code, playtest, player-test |
| Audio | review-code, playtest (audio section) |
| End of a phase | all of the above + feel review + player-test + critic + the owner's own playthrough |
| Docs only | none |

## Who decides
`docs/AUTONOMY.md` sets the limits. In short:
- **Class A/B** (fixes, tests, refactors, building approved items): the crew builds, checks and merges with two keys, then tells the owner in the digest.
- **Class C** (taste, scope, spending, new services, weakening tests, the crew's own rules, next phase): draft PR + `needs-you` issue; the crew works on something else meanwhile.
- **Class D** (main broken, secret or privacy leak, runaway): safe action, then stop and alert.
- The class comes from fixed rules (`tools/classify-change.ts`); agents can only raise it.
- **Pause the crew** by opening an issue labelled `crew-paused`.

## Keeping the crew honest
- `/debrief` tracks, per check: findings raised, findings that were real, and bugs that escaped to the owner anyway. A role that finds nothing real for 4 weeks gets simplified or cut. A check that only makes things *look* checked is worse than no check.
- Goodhart's law: if balance agents tune to hit a win-rate number, the number improves and the fun may not. Human playtest notes outrank bot statistics (`docs/PLAYTEST-KIT.md`).

## Which model runs which job
Every agent shares the owner's usage limit, and a typical builder uses a few hundred thousand tokens.
- **Cheaper model** for routine, written-down jobs: balance runs, content checks, QA playtests, scouting, re-running checks, simple merges, small one-file fixes with a failing test already written, backlog and doc updates.
- **Strongest model** for judgement: code review, tech lead, feel design, game direction, critic, experience playtest, builders of new features or anything touching determinism or safety rules, creative roles.
- **When unsure, use the strongest model for checking and the cheaper one for doing**, never the reverse: a weak check is worse than no check.
- **At most three builder agents at once**, each in its own worktree and with its own port range for playtests.
