#!/usr/bin/env bash
# Self-test, then a round every 5 minutes (WATCHDOG_EVERY=seconds). Exits when there is something to act on.
S=$(cd "$(dirname "$0")" && pwd)
python "$S/watchdog-tasks.py" --selftest || exit 1
while true; do
  found=$(python "$S/watchdog-tasks.py" 2>&1 | tr -d '\r')
  if [ -n "$found" ]; then echo "$found"; exit 0; fi
  [ "${1:-}" = "--once" ] && exit 0
  sleep "${WATCHDOG_EVERY:-300}"
done
