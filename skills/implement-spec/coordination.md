# Coordination: how the orchestrator runs agents

Working agreements for the orchestrator of [implement-spec](SKILL.md). They keep token use, machine load and the user's attention under control when many agents run for days. The numbers are defaults: a project's AGENTS.md (or the user) may set others, and those win.

## Limits

- **Implementers:** at most N at once (default 4). Rework sent back by the user's own feedback (an image remark, a finetuning) may run above that, up to N + 2; new tickets start only below N.
- **Mergers** do not take an implementer slot (see the merge train), but they count for the machine's limits.
- **Heavy processes:** respect the project's limit on concurrent heavy runs (full test suites, simulations, engine instances). Default: at most 2 full test runs at once. Enforce it with a slot script (a FIFO queue of reservations) rather than by hand; the merge train may have a priority lane in it, implementers never use it.
- **Measure the heavy-run budget, don't fix it.** The slot script decides from the machine's load how many heavy processes may run: a new one starts only while the processor is under about 85% and enough memory is free (default 4 GB), between a floor (2) and a ceiling (12); a fixed cap from the project still applies. More processes than the processor can carry only make every run slower.
- **Behaviour-changing tickets** that share one baseline: at most 2 at once, from different specs; tickets inside one spec stay sequential. The merger reruns the baseline on the combination.
- **Heavy runs that fan out** (a simulation hunt with workers) book a slot per worker; give them a modest default worker count so one run never fills the machine. Runs outside the priority lane get a lower OS priority.
- **Never edit the slot script** while one of your own runs waits in it: a shell reads its script while running, and the waiting run breaks.
- **Model per kind of work:** the cheaper model (e.g. Sonnet) for mergers, research and lookups, and simple tickets without design or image choices; the strongest model for design decisions, image or animation work and hard behaviour changes.

- **Next ticket automatically:** when an implementer reports and a slot is free, start the next ticket of the frontier without asking; tell the user what started.

## The critical path first

- **One ticket on the critical path.** At most one ticket at a time is named the critical path: the ticket the next big ticket waits for. Only that ticket gets one extra heavy-run slot and a place right behind the merge train in the queue. Never two at once, so the machine stays under control.
- **Build on green branches.** A ticket may start from a local merge of branches that are green on their own (their own baseline byte for byte, their smokes green) instead of waiting for a train to land them. Before coding it reruns the cheap baseline on that merged base; not identical, it stops and waits for the train. When the train lands, it merges the integration tip in. If a car it built on drops out of a train, the part built on it is redone.
- The user's review gate stays first: nothing that changes behaviour or the picture lands without the user's approval.

## Split big tickets over agents

- **Split check before starting.** Before a ticket starts, check its size. A ticket of more than half a day, or one that touches more than one domain of the code, gets a **split plan**: parts whose files do not overlap, one implementer per part, started at the same time. Do it without asking; tell the user how you split.
- **Disjoint files.** Each part owns its files. Shared files (registries, entry points, the feature file, indexes) get only small, local edits (one line to register or forward, one section per part), so merging the parts is mechanical.
- **One brief, one line per part.** Write one shared brief (goal, method, checks) and give each implementer only its branch and its part. Parts that only move code run their cheap checks per part; the expensive check runs once on the combination.
- **How many at once.** As many parts as the ticket has, limited by the measured heavy-run budget: the critical path gets its places first, other tickets fill up. Work that needs no heavy process (moving code, writing tests) can always run beside it; the implementer limit N may be exceeded for the parts of the critical-path ticket.
- **Combine.** When the parts are green, one merger merges them on the base, runs the expensive check once, and the result goes into the next train (or to the user's review if it changes behaviour or the picture).

## Briefs

Every implementer and merger brief is short and points at the spec, the ticket, the feature docs and the project's shared rules instead of repeating them. Keep one shared brief file (outside the repo) with the rules below and point every brief at it. Write and trim briefs and agent docs by [writing-for-agents](../writing-for-agents/SKILL.md).

Each brief says:

- **Waiting:** start every long run (tests, builds, simulations, renders) with the tool's background mode and wait for its completion notification. No log polling, no `tail -f`, no home-made `until`/`while … sleep` loops, no detached `( … ) &` plus a separate waiter. Runs that belong together go in one background command with `&` and `wait`. If a waiter is unavoidable, use one that also ends when the process or its folder is gone, or after a timeout.
- **Long runs at the end:** an agent with only runs of together more than 5 minutes left does not wait for them: every wake-up reads its whole memory again. It puts them in one script (independent parts in parallel, one short result file with PASS or FAIL and the key figures, last line `ALL-DONE`), writes in its state file what each result means and what to do when it is red, pushes, reports with the command and stops, without starting the script. The orchestrator starts it in its own background shell. A fresh agent on the cheaper model reads the result file; a red result that needs thought goes to a new agent on the stronger model. Runs under 5 minutes the agent simply does itself.
- **One report:** the orchestrator hears from an agent once: when all of its work is done, or when it is stuck. No notes in between. An agent does not end a turn while a run of its own still goes: each such stop wakes the orchestrator. Short runs it plays in the foreground.
- **Processes:** stop only your own processes, by PID. Never kill by name and never stop another agent's or the user's run. Before the final report, check that none of your background commands still runs.
- **Tests:** filtered tests of what you touch while building; one full run on the final tree with the integration tip merged in. Skip a run on a tree that was already checked. A full run always uses the release configuration; enforce that in the test slot script, not by hand.
- **Bugs:** a hard bug follows [diagnosing-bugs](../diagnosing-bugs/SKILL.md): one fast command that goes red on the user's exact symptom first, then causes, then the fix. The orchestrator re-ranks the causes in place of the user when they are away.
- **Builds before engine runs:** build the main edition right before any engine run. A demo or other edition built last leaves its assembly in place, and the next run silently runs that edition.
- **Missed notifications:** when a run should have ended and no notification came, check its output once yourself and continue; never sit idle on a run that already finished.
- **Correction on correction:** if the fix needs a layer on top of another layer, a special case or a looser check, stop and report the cause underneath instead ([root-cause](root-cause.md)).
- **Design questions:** if a decision is not settled by the spec, stop and report the question; do not guess.
- **GitHub:** post nothing beyond the status steps the project defines (labels, status). No comments, no new issues, no PRs unless the brief asks.
- **Final report:** at most ~15 lines: branch and tip, what changed (one line per item), check results as pass/fail with the key numbers, image paths if any, and only the decisions the user must take. No logs, no file lists, no restating the brief.

## The expensive check runs once per change

Some checks cost an hour (a simulation hunt, a benchmark, a golden-file sweep). Run each once per change, never twice:

- **A values-only change** (only data or config numbers, no new rule or code path): the implementer runs filtered tests and the cheap smoke, names the new result, and runs no expensive check. The merge train runs it once, writes the new baseline and puts the comparison in its merge commit.
- **A larger change** (new rule or behaviour): the implementer runs the expensive check itself, because that is how it measures and tunes. The train does not run it again when the merge is a fast-forward onto the implementer's tested commit (the tree is byte-identical); it only checks that the cheap smoke gives the branch's result. Only a merge that brings in other changes reruns it.
- Before any long run, ask: has this exact commit or tree already been checked? When the user waits on a build, build first and run extra checks beside or after it. Tell the user roughly how long each step takes.

## Review gate for images and video

- The implementer puts the images (screenshots, renders, short videos) on its branch with a short README listing them, sets the "waiting for approval" marker, and stops.
- The orchestrator looks at the frames itself first and sends back what is plainly wrong before the user sees it.
- Show them to the user **inline in the chat** (a file-send tool that renders them), with a short caption in the user's language; never only a link or a path.
- Motion is judged from video, not stills: a short MP4 (2-8 s, 30 fps, H.264) beside the stills.
- **Animations:** first in the authoring tool (e.g. a Blender render), approved there, and only then built into the product; then shown again in the product, side by side with the approved version and in sync.
- **Before/after of a behaviour change:** after the change the same moment may not happen any more (the run diverges). Film the worst cases of the new run beside the worst cases of the old one, with the numbers in the README, rather than the old moment at the same time.
- Each round re-checks and re-renders only what changed in it. Explain every limit or simplification with its reason.
- A gated branch merges only after the user approves. Windowed or rendering runs are muted unless the check is about sound.

## Screens: design first

A new or visibly changed screen is designed by a UX agent, chosen by the user, built, and reviewed once by a UX agent against the approved design, always before the user sees the built screen, also after a small or text-only change; the architect joins only when the design needs new data, a rule or saved data. The steps are in [ui-screens](ui-screens.md). A screen ticket is ready for an implementer only when its design is approved, so design the next screens while others are being built.

## Rework

First check the stop signals of [root-cause](root-cause.md) (the same subject a third time, a fifth stage, a fault that moves, a correction on a correction). One of them: no new fix, but a look at the basis and one plan for the user.

Rework after a review or image gate always goes to a **fresh agent** with a short brief: the branch and tip to continue on, the ticket and its feature doc, the user's notes verbatim, what was already approved, and the checks to rerun. Do not resume the original agent: it re-reads its whole long history on every step. A quick question to an agent still mid-task is fine.

## Stalls

An agent that waits on a notification that never comes can sit idle for hours. The orchestrator runs a watchdog every 15 minutes (a scheduled job of its own): for each running agent it checks the agent's worktree for a running process and for a file changed in the last 15 minutes. If neither, it first checks the heavy-run queue (a run queued there is waiting, not stalled), and otherwise messages the agent: read the output of any finished run and continue, and reply with a two-line status. The orchestrator keeps the list of running agents current (add on launch, remove on report).

Beside the agents, the watchdog accounts for **everything that runs**: each background task is tied to the agent that started it, and what cannot be explained is reported. It tests itself at every start. Read [the watchdog](watchdog/README.md) before starting background work; it holds working scripts. Every status names the count (running, explained), and "nothing hangs" is said only when all are explained.

## A fresh orchestrator every week

The orchestrator reads its whole conversation again at every step, and most of its steps are answers to notices and reports. A long-lived orchestrator therefore becomes one of the largest costs, and compacting helps less each time. So:

- **Replace it on a fixed day,** by default once a week, right after the user's usage limit starts again; sooner at a quiet moment, such as a landed version, when it starts nearly half full after a compaction. Agree the day with the user and set a timer for it.
- **Everything that counts stands in files,** written in the same turn: decisions of the user, the plan, what runs, what waits for an answer. The conversation is never the only place.
- **Hand over in this order.** The old session brings one short hand-over page up to date (state, running work, limits, open questions, timers with their full prompts, the watchdog's start command, its own to-do list) and goes through what stands only in its conversation. It starts the new session with a brief that points to that page. Only when the new one reports that it has taken over does the old one stop its own timers and watchdog, so nothing runs twice and nothing is left unwatched. The user gets a link to the new session.
- **Be woken less.** One report per agent, remote session or second machine; runs that belong together in one script with one result; no confirmations back and forth. A scheduled check that finds work which hangs stays.
- **Measure it.** Compare the orchestrator's share of the tokens before and a week after; if it did not drop, tell the user and drop the habit.

## Architect review

Speed-ups are proposed, not waited for. While agents run for days, the orchestrator starts a read-only **architect agent** on a schedule (default twice a day) with the brief of [architect-review](../architect-review/SKILL.md). It reads where the time went since its last report and writes the best proposals, ranked by time saved per effort, with evidence, gain and risk. What happens with each kind of proposal:

- **Safe script or doc change** within the user's standing rules: the orchestrator commits it directly and reports it.
- **Ticket, or anything that changes behaviour or a rule:** goes to the user for approval first.
- **"Nothing new":** nothing is said to the user.

A one-off architect review also fits when the user asks why the work is slow.

## Where the rules live

Working rules the user sets during the work go into the project's agent docs (e.g. `docs/agents/*.md`), committed as a docs-only change, so every new agent reads them. The orchestrator's own memory keeps only pointers and lead-only reminders.

## State and status

- **Check state fresh** before any status claim: query the tracker's labels and the remote branches right then, never from an earlier check. An open issue is not proof of open work: look in the integration branch's log for the ticket before assigning it.
- **Set the tracker status** beside the labels (in progress when work starts or is reworked, in review when it waits for the user or the merge), so the user's board shows it.
- **Name tickets in full** in every message: issue number, spec number and a short description, never a bare number.
- **The user's decisions** go on record where the project keeps them, e.g. a dated comment on the issue or spec, quoting the user's words, so later agents can point to them.

## Communication and permission

- Report to the user in their own language; code, commits and docs stay in English (or the project's language).
- **Missing tools:** when a program you want is not installed, say so and ask whether the user has an alternative or wants it installed; don't silently work around it.
- **Ask first** before downloading anything, posting on GitHub beyond the agreed status steps, creating issues or PRs, merging into main, or stopping a process you did not start.
- **Pause:** when the user asks for a pause, finish and merge what already runs (trains for ready branches, gated work only after approval), start nothing new (tickets, rounds, remote tasks), report the state once everything has landed or waits on the user, and resume only on their word.
