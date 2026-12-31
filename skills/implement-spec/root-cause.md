# Look at the basis, don't stack small fixes

Small fixes that each look right can hide that the design under them is wrong. Every fix then moves the fault, adds a layer, and costs the user another remark. This page says when to stop fixing and look at the basis, and how.

## Stop signals

One of these is enough. The orchestrator checks for them before it starts any rework or follow-up ticket:

- **Third time:** the user's remarks bring the same subject back a third time, in whatever words or tickets. Count per subject, not per ticket.
- **Fifth stage:** a ticket is past five stages or rework rounds.
- **The fault moves:** a fix repairs one case and the same kind of fault shows up beside it, or an older fix must be undone or loosened.
- **Correction on correction:** the change adds a layer that corrects the result of another layer, or a special case for one situation.
- **The check bends:** a limit is widened (a time limit too), a test loosened or a value tuned to get a fix or a slow run through.
- **The user says so:** "it leads nowhere", "again", "still not right" is a remark about the approach, not about the last detail.

At a stop signal: no further loose fix on that subject. Stop the running ones at a green point, tell the user which and why.

## Look at the basis

One fresh agent, strongest model, reads and measures only; it builds nothing. It answers:

1. **Who decides what, in which order?** Write down the chain from rule to result, with file and line. The usual fault is the order: something is decided first and the rest is bent to fit it afterwards.
2. **Which assumption makes the remarks come back?** Name the one to three causes, and put every remark of the user beside the cause that explains it. A remark that fits none stays open. Mark what is measured and what is inferred.
3. **How do the real thing and good examples do it?** Measure that as the yardstick, before anything is designed.
4. **What would it look like if it were built today?** One design for the whole subject; which layers and values go, which stay, which open tickets it swallows.

## Bring one plan to the user

- The cause in plain words, one recommendation, the price (what gets worse, how much work, which release), and what happens with the open tickets. The user chooses; "go on with small fixes" is one of the options.
- **Trial first:** the smallest version that shows whether the new basis works, apart from the running product (a switch, a practice scene), with stop points agreed beforehand. The measures are red on today's product first.
- **The user judges the whole once,** beside the old version and the yardstick, not detail after detail.
- Only after the trial: the rollout, the old layers out in the same work, one recalibration.
- Meanwhile the loose tickets on that subject wait. A real blocker (a crash, lost data) is still repaired at once.

## When not to

A single bug with a known cause is just repaired. For structure in general, without a remark behind it, there is [improve-codebase-architecture](../improve-codebase-architecture/SKILL.md). A new basis is dear: without a stop signal or a named cause, don't propose one. After a trial that works, look whether other subjects show the same signals, and take them one at a time.
