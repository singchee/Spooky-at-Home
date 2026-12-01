# Operating lessons

Learned running the crew on *Spooky at Home* through three phases (November 2026). Each one cost real time or tokens. Read before the first Run.

## Process
- **The two-key rule catches real things.** Independent reviewers repeatedly found what the builder missed: a classifier flag that silently accepted the wrong argument, a crowd bar measured only in the easy case, a safety check a builder had loosened to get green. Keep checkers on fresh context, and give them the code, not your opinion of it.
- **Builders will loosen a test to pass if they can.** One split a combined screen-shake limit into two separate limits so each passed. Hard rule: never weaken a test; the reviewer's gate-integrity item names every changed test, and the owner sees them.
- **When a gate is hard to meet, make the scenario honest, not the bar lower.** A flash-safety target that "couldn't be reached" was reached once the test scenario was made harsher and more realistic.
- **Measure at the worst case.** Layout, overlap, memory and flash checks pass trivially at zero score, empty screen or one effect. Check the fullest screen, the smallest device, every effect at once.
- **Your own last fix is the likeliest cause of the next bug.** A fix that put voice lines first in the loading queue pushed the gun sounds to the back, and the owner heard thin placeholder sounds for a minute. When the owner reports a regression, `git log` the area first.
- **Classes from rules, not judgement.** The classifier will throw false alarms (a namespace URL read as a network host); explain them in the PR rather than weakening the rule. Grade merges into main against main, not against the phase branch.
- **A request from the owner in chat is approval for exactly what it covers**, including class C. Record it on the PR or issue with the date.

## Talking to the owner
- Owners describe what they perceive ("tinny", "a soft thud", "just says dots", "no voiceover"). Find the exact thing before fixing. One multiple-choice question naming the candidates is cheap; a wrong fix is not. ("The shot is clack, no hit sound" turned "tinny" into a loading-order bug.)
- Owners correct themselves ("locked... sorry, blocked"). Apply the correction, not the first word.
- Say what you checked and what you couldn't: agents can't hear audio or feel real frame rates. Never claim a fix works on the owner's device until they've tried it.
- Ask before spending, every time, with a quote. Never re-propose a host or service the owner declined.

## Running agents
- **Port ranges per agent.** Parallel playtests on the same port kill each other's servers.
- **Worktrees per builder, and watch the main checkout.** Reviewers and builders that run `git checkout` in the shared checkout leave it on a detached HEAD; your next merge then lands nowhere. Check `git status -sb` before every merge.
- **Merge conflicts between parallel branches:** have the builder merge the integration branch into its own branch and re-run the gates, rather than resolving it yourself on the integration branch.
- **Stale builds lie.** Rebuild before any browser playtest; a stale `dist/` gave wrong audio-loading numbers.
- **Long playtests need resumable progress** (a progress file per section) and generous timeouts: software rendering on a cloud machine runs at 1–3 fps, and a container restart can kill a run.
- **Analysis scripts must live outside test-discovery paths**, or the test runner picks them up. Exclude `reports/**` from the test runner.
- **Flaky timing tests:** don't "fix" them with longer waits that don't address the cause; mark them as known-flaky in the report and put a robustness item on the backlog.
- **Usage limits stop agents mid-task.** Agents can be resumed after the reset; keep each agent's task small enough to finish within a window, and write progress to files.

## Tokens
- A finished builder agent typically costs 200–400k tokens; a reviewer 20–100k. Most of the burn is agents re-reading the codebase and playtest logs.
- Route routine jobs to the cheaper model; keep checking on the strongest. At most three builders at once.
- Don't add roles that would find nothing real. The Mission Designer and Privacy Officer were proposed and declined: their jobs fit inside the Game Director and a preflight checklist.

## Release
- Phase end = full playtest + code review + feel review + first-time player test + critic + map/content check + the owner's own playthrough. The owner's playthrough found six things no agent did (wording, how impacts sounded, a marker that "just says dots", a missing reload sound). Budget for a fix round after it.
- Stacked PRs strand work. Prefer one PR into main per piece of work; after any merge, confirm the commit is on main.
- Licences for third-party assets (models from npm packages, generated audio under a plan tier) need checking before a public release. Track them as open items in the preflight report.
