---
name: game-dev-crew
description: Set up and run an autonomous game-development crew in Claude Code - a Chief of Staff (the main session) plus independent checker and creative agents (game director, tech lead, feel and accessibility designer, code reviewer, QA playtester, player tester, balance analyst, content checker, critic, scout, art, audio and story), with slash commands for pitch, plan, build, fix-bug, review, playtest, preflight and release, rule-based change classes (A-D) that decide what the crew merges alone and what goes to the owner, and release quality gates. Use this whenever someone wants an agent team, crew, studio, dev team or "AI staff" for a game project, wants to bootstrap a new game repo with this process, asks to copy the Spooky at Home crew to another project, or wants their game developed autonomously with checks, approvals and evidence - even if they never say "crew" or name the skill.
---

# Game dev crew

A small studio of Claude Code agents for one game repository. The owner talks to one agent, the **Chief of Staff** (the main session). The Chief builds, delegates checks to agents with fresh context, merges small proven changes on its own, and brings everything about taste, scope, money and its own rules to the owner.

It was built and run on *Spooky at Home* (a browser gunship game in TypeScript, three.js and Vite) through three phases. The templates here are that crew with the game-specific parts marked for adaptation.

## Why it is shaped this way

These principles are what made it work. Keep them when you adapt the details.

1. **Agents check; one session builds.** Splitting the typing across several "engineer" agents adds handoffs without adding skill. Extra agents pay for themselves as *independent checkers*: a reviewer who didn't write the code isn't anchored on the author's reasoning.
2. **Two keys for every merge.** The builder never signs off its own work. An independent checker with fresh context must pass it.
3. **The class of a change comes from fixed rules on the diff**, not an agent's opinion (`tools/classify-change.ts`). A system grading its own work drifts towards calling things minor, so agents may raise a class and never lower it.
4. **Silence is never approval.** Anything class C waits as a draft PR plus a `needs-you` issue while the crew works on something else.
5. **Every check leaves evidence**: a report file and a gate table in the PR, so the owner can see what was checked, not just be told.
6. **Never weaken a test to get green.** If a test is wrong, say so by name and change it in its own commit.
7. **Human playtests outrank bot numbers** (Goodhart's law: a measure that becomes a target stops measuring).

## What's in the box

`assets/crew/` mirrors the layout it installs into a game repo. The command files are stored as `SKILL.md.tmpl` (a skill package may hold only one `SKILL.md`); the installer drops the suffix.

| Path | What it is |
|---|---|
| `.claude/skills/chief/` | The Chief of Staff's operating manual: Brief, Run, Decide modes |
| `.claude/skills/<stage>/` | One command per stage: `pitch`, `plan`, `build`, `fix-bug`, `review-code`, `playtest`, `player-test`, `balance`, `content-check`, `preflight`, `release`, `debrief`, `critic`, `scout`, `sound`, `visuals`, `story` |
| `.claude/agents/` | 13 roles with their checklists, tools and model choice |
| `docs/CREW.md` | Roster, workflow, which checks each kind of change needs, model routing |
| `docs/AUTONOMY.md` | Classes A–D, the two-key rule, escalation format, safety nets |
| `docs/QUALITY.md` | Release gates G1–G10, budgets, balance bands, network allow-list, test hooks |
| `docs/specs/000-template.md`, `docs/BACKLOG.md`, `docs/PLAYTEST-KIT.md` | Spec template, backlog, human playtest script |
| `tools/classify-change.ts` + `tests/classify-change.test.ts` | The rule-based change classifier and its tests |
| `CLAUDE-crew.md` | The repo's `CLAUDE.md` (installed as is, or merged by hand if one exists) |
| `PLAN.md`, `.github/workflows/ci.yml` | Plan skeleton; CI running gates G1–G3 |

`scripts/install.py` copies these into a repo and fills in the placeholders. `references/lessons.md` holds the operating lessons from running the crew; read it before the first Run.

## Mode 1: Set up the crew in a repo

### 0. Assumptions
The templates assume a Node project (npm scripts, Node 22+ to run the TypeScript classifier directly, vitest for its tests) and GitHub (PRs, issues, Actions). For another stack, keep the files and port the commands: the classifier's rules and tests matter, its language doesn't.

### 1. Look before asking
Read the repo: language, test runner, the typecheck, test and build commands, default branch (`git symbolic-ref refs/remotes/origin/HEAD`), GitHub `owner/name` (`git remote -v`), folder layout, whether there's a simulation separate from rendering, and any existing `CLAUDE.md`, `PLAN.md`, `.claude/`, CI. Fill in what you can; ask only for the rest.

### 2. Interview (one message, at most 6 questions)
- **Name and one-line pitch** of the game.
- **Pillars**: 3–5 sentences the game must stay true to. Offer a draft from the pitch.
- **Tone line**, e.g. "warm and wry, never mean".
- **Hard rules** the code must always keep. Offer defaults: deterministic game logic with a seeded random generator; simulation never imports rendering; every movement and timer scaled by frame time; untrusted text shown as plain text; network calls only to listed hosts; no personal data committed.
- **Which optional roles**: balance analyst (needs a bot and headless simulation), content checker (procedural or external content), audio, art and story directors, scout. The core is always installed: chief, game director, tech lead, feel designer, code reviewer, QA playtester, player tester, critic.
- **Spending**: any paid generation services and their cap. The default is no spending without the owner's written approval.
Also confirm anything from step 1 you weren't sure of (commands, default branch, repo).

### 3. Install
Write the answers to a JSON file **outside the repo** (e.g. the scratchpad), then run the installer from this skill's folder:

```bash
python3 <this-skill-folder>/scripts/install.py --repo <repo> --answers <answers.json> [--skip-role scout ...]
```

Keys: `GAME`, `PITCH`, `REPO`, `MAIN_BRANCH` (default `main`), `TYPECHECK_CMD`, `TEST_CMD`, `BUILD_CMD`, `TONE`, `PILLARS` (list), `HARD_RULES` (list). It stops if a required key is missing, never overwrites an existing file (it lists them; merge those by hand), drops the `.tmpl` suffix, and prints every `ADAPT:` marker left and every mention of a skipped role. Try `--dry-run` first on a repo that already has a crew or a `CLAUDE.md`.

### 4. Adapt
Rewrite each `ADAPT:` block from what you learned about the repo, then delete the marker. In particular:
- `tools/classify-change.ts`: `GAME_LOGIC_DIRS` (empty switches the determinism rule off, and every classification says so), `ALLOWED_HOSTS`, `PRIVATE`, what ships to the player, `PROTECTED`. Add a test for each rule you add.
- `docs/QUALITY.md`: real budgets, the network allow-list, and the test hooks. If the game has no headless simulation yet, mark G4, G6 and G10 "active from phase N"; building the hooks is the first backlog item. Agents can't playtest what they can't drive.
- `docs/CREW.md`: the "which checks a change needs" table with this repo's real folders.
- `PLAN.md`: architecture, phases, premortem. If the repo already has a plan, point the crew at it instead.
- Skipped roles: remove or mark "n/a" each mention the installer listed.
- `package.json` scripts: `"classify": "node tools/classify-change.ts"`.
- `.gitignore`: `reports/`, `private/` (and exclude `reports/**` from the test runner).
- `.github/workflows/ci.yml`: the toolchain setup, if not Node.

### 5. Verify
- Run the classifier tests and `npm run -s classify` on the branch; expect class C (the crew's own rules are protected files).
- Run the typecheck, tests and build once, so the gates start green.
- `grep -rn "ADAPT\|{{" .claude docs tools tests PLAN.md CLAUDE.md` should find nothing.

### 6. Hand over
The crew's rule files are its own constitution, so installing them is the owner's decision. Commit on a branch and open a PR. Tell the owner, in plain words:
- that they talk only to the Chief;
- the classes A–D, in one line each;
- the pause switch (an issue labelled `crew-paused`);
- what needs their accounts: GitHub labels `needs-you`, `crew-paused`, `bug`, `playtest-human`; a pinned `Crew digest` issue; optionally a twice-daily scheduled `/chief run`; preview deploys so they can play each PR.

## Mode 2: Run the crew

Once installed, follow the repo's own `.claude/skills/chief/SKILL.md`. It is the operating manual. In short:
- **"status" or a greeting** → Brief: what needs the owner (at most 3 decisions, each with a recommendation), what was done, what's next, health.
- **"keep going"** → one work cycle: pre-checks (paused? main green?), apply the owner's answers, pick one item, delegate through the stage commands, classify, merge A/B with two keys, escalate C, report.
- **A decision from the owner** → apply exactly what it covers, record it on the issue, Brief.

Read `references/lessons.md` before the first run; most of it was learned the expensive way.

## Adapting to games unlike the original

- **Not a browser game:** replace the Playwright parts of `qa-playtester`, `player-tester` and `critic` with the engine's own headless or automation route (Unity batchmode and test runner, Godot `--headless`, a replay harness). If none exists, the first backlog item is to build one. Without it, playtest gates can only be "n/a".
- **No simulation/render split:** keep the rule as a goal; the tech lead flags new coupling.
- **No procedural or external content:** skip `content-checker` and gate G5.
- **Solo creative work by the owner:** skip the art, audio or story director and keep the checkers.
- **Fewer roles is fine.** An idle role costs nothing; a role that finds nothing real for 4 weeks gets cut at `/debrief`.
