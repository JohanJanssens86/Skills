#!/usr/bin/env bash
# For watchdog-tasks.py: every Git Bash program, tab separated: msys pid, Windows pid, session id (the msys pid of the shell a
# tool call started: the same for all it started), stdout target, Claude session id, command line. Few forks: it runs every round.
cd /proc || exit 1
declare -A out
while IFS= read -r l; do k=${l%%/fd/1 -> *}; k=${k##* }; out[$k]=${l#*/fd/1 -> }; done < <(/usr/bin/ls -l [0-9]*/fd/1 2>/dev/null)
for d in [0-9]*; do
  { read -r s < "$d/sid" && read -r w < "$d/winpid"; } 2>/dev/null || continue
  o=${out[$d]}; case "$o" in /[a-z]/*) o=${o:1:1}:${o:2} ;; esac
  c=; if [ "$d" = "$s" ]; then e=(); mapfile -d '' e < "$d/environ" 2>/dev/null; for x in "${e[@]}"; do case "$x" in CLAUDE_CODE_SESSION_ID=*) c=${x#*=} ;; esac; done; fi
  a=(); mapfile -d '' a < "$d/cmdline" 2>/dev/null; t="${a[*]}"; t=${t//[$'\t\r\n']/ }
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$d" "$w" "$s" "$o" "$c" "${t:0:400}"
done
