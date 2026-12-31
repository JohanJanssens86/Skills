# Watchdog: everything that runs must be explained

Use it when agents or background commands run for longer than you stay with them. It answers one question without the user having to ask: **does anything run that nobody is waiting for?**

## The principle

A watchdog that looks for known faults finds only the faults it was told about. Each new one is then found by the user, and becomes one more rule. Turn it around:

1. **List everything** that runs under the session. No filter on program names or on text in a command line: such a filter goes blind without a word when the format changes.
2. **Tie each task to who started it**, by something the system keeps itself (the session id of the shell, the output file that carries the task id), then to the tool call and the agent in the transcripts.
3. **Report what cannot be explained,** whatever kind it is. When two agents are possible, say "unknown"; never guess.
4. **Test the watchdog at every start:** plant a stuck command, it must be found; and in every round it must find itself. If not, it reports `BLIND` and stops. "Nothing found" and "I no longer see anything" may never look the same.
5. **Report the count** in every status: running, explained, new (just started, not in the transcript yet), unexplained. The user can lay it beside the list in their own app.

## When a task is reported

| Kind | When |
| --- | --- |
| `NOOWNER` | nobody started it as far as the transcripts tell, for 10 minutes |
| `LEFT` | its agent handed in its report and it still runs 10 minutes later |
| `QUIET` | no processor time and nothing written for 60 minutes, while the same agent has no other task that works |
| `OLD` | older than 4 hours, even when it works |
| `LOOSE` | a program on the project's folders outside every task, for 15 minutes |
| `BLIND` | the watchdog cannot find its plant or itself |

## What the orchestrator does

- Act on each line at once; do not pass it on to the user as a question about whether something still runs.
- Stop only what you or your agents started, by process id, after checking the start time and the transcript. Anything else: tell the user what it is.
- **Say what you checked.** "Nothing hangs" is allowed only when every task was explained, with the count. If you looked at part of it, name the part.
- A fault it missed is a fault in the principle or the self-test, not a reason for one more pattern. Repair that, and add the case to the test.

## The scripts

A working version for Claude Code on Windows with Git Bash, in this folder:

- `watchdog-tasks.py`: one round (about 2 seconds); `--selftest` plants and finds a stuck command. Writes the count and one line per task to `watchdog-tasks.txt`.
- `watchdog-list.sh`: the list of Git Bash programs with their session id and output file.
- `watchdog-loop.sh`: self-test, then a round every 5 minutes; it exits when there is something to act on, so that the orchestrator is told. Start it as a background task and start it again after each report.
- `watchdog-tasks-test.py`: the rules on made-up tasks. Run it after every change.

Copy the folder to a place outside the repository (it writes its state beside itself) and set `WATCHDOG_ROOT` to the folder that holds the projects. On another system the principle stays; replace `windows()` and `shells()`.
