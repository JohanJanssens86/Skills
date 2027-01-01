---
name: implement-spec
description: "Implement the result of /to-spec and /to-tickets in code."
disable-model-invocation: true
---

You have been provided a spec. This spec should have tickets associated with it, describing how to implement the spec.

The issue tracker should have been provided to you. If not, tell the user to run `/setup-matt-pocock-skills`.

The goal is the entire spec implemented on a single **integration branch**, with every ticket resolved the way the issue tracker closes work.

The tickets are not a list of steps. They are a **task graph** with blocking relationships between them. This means there is always a **frontier** of tickets which are ready to be grabbed.

Communication to and from subagents should be sparse. Communicate primarily through **context pointers**: to the spec, tickets, research notes, and previous commits. Don't duplicate information already available via pointers.

Delegate all hands-on work, including debugging, to subagents, each started with a fresh context window.

**Implementer subagents** should be run in the background where possible for maximum concurrency.

Read [coordination](coordination.md) before starting agents: limits, model per kind of work, what every brief says (waiting, reports), a fresh orchestrator every week, the expensive check once per change, the review gate for images, rework and status. A ticket that adds or visibly changes a screen also follows [ui-screens](ui-screens.md): design, the user's choice, build, one UX review. Before any rework or follow-up fix, check the stop signals of [root-cause](root-cause.md): a subject that keeps coming back gets a look at its basis, not another small fix.

## Steps

1. Read the spec and tickets to understand the task graph.

2. (optional) Use an **exploration subagent** to conduct any exploration required by the tickets - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

3. Create the integration branch. If the issue tracker closes work through PRs, or the user asks for one, open a draft PR after the first merge in step 5 (a branch with no commits ahead of main can't open one), marked as closing the spec and tickets.

4. Use a fresh **implementer subagent** for each ticket, each in its own worktree on its own branch, within the limits and with the brief rules of [coordination](coordination.md). Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting; if it is not, uses a clean worktree based on that branch without discarding existing changes;
   - reads [tdd](../tdd/SKILL.md) and follows its instructions to build the ticket, using the seams already agreed in the spec;
   - merges the integration branch tip into its own branch before reporting done;
   - for a ticket with a screen: starts only once the user has approved its design ([ui-screens](ui-screens.md)), and builds that design;
   - stops at a review gate (images, a design choice) for the user's approval; rework after it goes to a fresh implementer

5. Once an **implementer subagent** completes, merge its work to the integration branch with a **merger subagent**, following the **merge train** below.

6. If this changes the **frontier** of available tickets, kick off more **implementer subagents** to work on the new tickets. This allows for maximum concurrency.

7. Once all tickets are complete, read [code-review](../code-review/SKILL.md) and review the integration branch against its recorded starting commit and the originating spec. Fix actionable issues raised by the code review in a single fresh **implementer subagent**.

8. If a draft PR exists, rewrite its body (keeping the closing references), comment the code review's reports on it and mark it ready for review. Otherwise, resolve each ticket the way the issue tracker closes work, and report the integration branch.

9. Clean up all **implementer subagent** worktrees.

## Merge train

Merges go by **merge train**, so the expensive checks run once per batch, not once per branch.

- **Departure.** A train departs when at least 2 ready branches wait, or the oldest ready branch has waited 3 hours, or another agent needs a branch right away as its base. It departs without asking the user; report the result afterwards.
- **One merger at a time.** Never start a second merger while one runs. A merger is not an implementer and does not take an implementer slot, but it does count for the machine's limits (CPU, test runners, other heavy processes).
- **A train takes every branch that is ready**: the implementer has reported done, and the user has approved anything that waits for their approval (an image gate, a design choice). A branch that finishes while a train runs waits for the next train; never add a car after the train's full test run has started. Start the next train as soon as the previous one has pushed and there is something ready. Don't hold a train back for a branch that still waits for the user.
- **A behaviour-changing car rides alone**, or only with display-only cars (images, text), so the new baseline stays explainable. Exception: two behaviour-changing cars from the same spec that touch different things may share one train and one baseline run. If the comparison breaks a hard limit, rerun the baseline per car to find the culprit.
- **Merge the cars one by one** onto the integration tip, in a sensible order (shared infrastructure first, then branches that others build on). Use one `--no-ff` merge commit per branch, with the ticket in its message. Resolve conflicts so both sides keep working. If a conflict needs a design decision, stop and report instead of guessing. Numbers that must be unique across branches (save versions, migration numbers, ids) are assigned in merge order.
- **Run the expensive checks once, on the final tree:**
  - one full test run;
  - every build/edition;
  - the end-to-end or smoke checks the cars touch;
  - if any car changes behaviour that has a recorded baseline (a simulation, a benchmark, golden files), one baseline run with its comparison on the merged tree. Don't trust any single branch's baseline. Who runs it, and when a fast-forward skips it: see [coordination](coordination.md#the-expensive-check-runs-once-per-change).
  - Use the project's own rules for these (its AGENTS.md / docs) and any limits it sets on parallel runs. If the project has a priority lane for the train's runs, the merger uses it and implementers never do.
- **Keep the train fast:**
  - Run independent checks side by side, within the project's limits: the full test run beside the baseline run and the smoke checks when they don't compete for the same resource (for example tests without the engine beside engine runs), and smoke checks in parallel up to the engine limit.
  - Give checks that are known to be slow their longer timeout from the start, so a run never times out and has to start again.
  - When every car merges without a conflict, each car has already run its own feature checks and its full run on its final tree. The train then runs only the cheap smoke, the baseline check(s), the full test run, and the checks of the files where cars meet. On any conflict, run every check the cars touch.
- **Lighter checks per kind of train, a nightly full run as backstop.** A train of display-only cars skips the slow and balance tests; a train of pure refactors (byte-for-byte baselines) skips the balance tests and the long career/simulation tests. A scheduled full run each night catches what they skip; a red night run is fixed before the next train.
- **Comparisons only when something is red.** A run on the old base to compare with runs only when the train's own run of that check fails; green on the train, it is skipped.
- **Stop early, find the culprit fast.** A baseline run compares on the fly and stops at the first differing case; then replay only that case on one worktree per suspect car to find the culprit.
- **One command for the train.** Put the whole sequence (import, builds, suite in the background, baseline run, smokes, a summary with PASS/FAIL and seconds per step) in one project script, so every merger runs the same thing and the timings are visible.
- **If the train fails,** find the culprit with filtered tests per car, leave that car out, and report. Never rewrite another implementer's branch.
- **At landing, clean up.** The merger stops all its own runs and removes its worktree once it has pushed. A check after landing never holds the heavy-run queue for the next train.
- **After a green push,** resolve each car's ticket the way the issue tracker closes work, naming the integration commit, and remove the "in progress" / "ready" markers.
- **Implementers in the meantime** run only the filtered tests of what they touch while building. They do one full run on their final tree with the integration tip merged in, so the train mostly checks the combination.
- **Docs-only and scripts-only changes** (no product code, no data) need no train: commit them straight onto the integration branch; the next train merges them in without rerunning anything.
- **Keep a queue.** The orchestrator keeps a short list of the branches waiting for the next train (branch, tip, what the merger must know: baseline changes, approved exceptions, known-red checks that must not block). It hands that list to the next merger and drops cars once merged.

## Codex execution

Read `docs/agents/issue-tracker.md` and `docs/agents/domain.md` when present.
Use Codex collaboration tools for subagents. Each implementer must run Git commands
and edits in its assigned worktree directory; subagents otherwise share a workspace.
Use the `codex/` branch prefix unless the user specifies another. Record the
integration branch's starting commit for the final review. Respect the available
agent slots and start further ready tickets as slots become available.
Archive managed worktrees with the Codex worktree tool after their work is merged.
Preserve unmerged work and never discard existing changes to prepare or clean up.

## Claude Code execution

In Claude Code, start each **implementer subagent** with the Agent tool and
`isolation: "worktree"` instead of the Codex collaboration and worktree tools.
Use the `claude/` branch prefix unless the user or session specifies another.
All other rules from the Codex section apply unchanged.
