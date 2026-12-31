"""Everything that runs must be explained . No list of known faults: each task of this session is tied to
the tool call and the agent that started it (its output file carries the task id), and what cannot be explained is reported.

A task is reported when
  NOOWNER  nobody started it as far as the transcripts tell, for 10 min
  LEFT     its agent has handed in its report, the task still runs 10 min later
  QUIET    it used no processor time and wrote nothing for 60 min, and no other task of the same agent is working
  OLD      it runs over 4 hours (repeated every 2 hours)
  LOOSE    a program on WATCHDOG_ROOT outside every task, for 15 min (build servers up to 90 min)
  BLIND    the watchdog cannot find itself: its way of looking no longer works
Usage: python watchdog-tasks.py            one round; writes watchdog-tasks.txt (the count, one line per task), prints findings
       python watchdog-tasks.py --selftest plants a stuck command and must find it; prints SELFTEST ok or BLIND
"""
import glob, json, os, re, subprocess, sys, time
from datetime import datetime
H = os.path.dirname(os.path.abspath(__file__)); STATE = os.path.join(H, 'watchdog-tasks.json')
BASH = r'C:\Program Files\Git\usr\bin\bash.exe'
SESSION = os.environ.get('CLAUDE_CODE_SESSION_ID', '')
PROJECT = next(iter(glob.glob(os.path.expanduser('~/.claude/projects/*/' + SESSION + '.jsonl'))), '') if SESSION else ''
ROOT = re.compile(r'[\\/]'.join(map(re.escape, re.split(r'[\\/]+', os.environ.get('WATCHDOG_ROOT') or os.path.expanduser('~')))), re.I)
LIMIT = dict(owner=10, left=10, quiet=60, old=240, loose=15, server=90)
REPEAT = dict(OLD=120, QUIET=60, NOOWNER=60, LEFT=60, LOOSE=120, BLIND=0)
IDLE = {'conhost.exe'}
now = time.time()

def windows():
    ps = ("[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-CimInstance Win32_Process | ForEach-Object { [pscustomobject]@{p=$_.ProcessId;"
          "pp=$_.ParentProcessId;n=$_.Name;t=([DateTimeOffset]$_.CreationDate).ToUnixTimeSeconds();"
          "cpu=($_.KernelModeTime+$_.UserModeTime)/1e7;c=\"$($_.CommandLine)\"} } | ConvertTo-Json -Compress")
    out = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, timeout=90).stdout
    return {x['p']: x for x in json.loads(out.decode('utf-8', 'replace'))}

def shells():
    out = subprocess.run([BASH, os.path.join(H, 'watchdog-list.sh').replace('\\', '/')], capture_output=True, timeout=90).stdout
    rows = []
    for l in out.decode('utf-8', 'replace').splitlines():
        a = l.split('\t')
        if len(a) == 6 and a[1].isdigit(): rows.append(dict(m=int(a[0]), w=int(a[1]), s=int(a[2]), o=a[3], cs=a[4], c=a[5]))
    return rows

def transcripts(state):
    """Per agent: its commands (time, text, task id, answered) and whether its last word was its report. Read on from last time."""
    T = state.setdefault('transcripts', {})
    files = [PROJECT] + glob.glob(PROJECT[:-6] + '/subagents/agent-*.jsonl') if PROJECT else []
    for f in files:
        t = T.setdefault(f, dict(at=0, calls={}, handed=0))
        if os.path.getsize(f) <= t['at']: continue
        with open(f, 'rb') as h:
            h.seek(t['at'])
            for raw in h:
                if not raw.endswith(b'\n'): break
                t['at'] += len(raw)
                if b'tool_use' not in raw and b'tool_result' not in raw: continue
                try: o = json.loads(raw)
                except ValueError: continue
                c = (o.get('message') or {}).get('content')
                if not isinstance(c, list) or not o.get('timestamp'): continue
                ts = datetime.fromisoformat(o['timestamp'].replace('Z', '+00:00')).timestamp()
                for b in c:
                    if b.get('type') == 'tool_use':
                        t['handed'] = ts if b.get('name') == 'SubagentHandback' else 0
                        if b.get('name') in ('Bash', 'PowerShell'):
                            i = b.get('input') or {}
                            t['calls'][b['id']] = dict(ts=ts, d=(i.get('description') or i.get('command', ''))[:90], c=i.get('command', '')[:6000], id='', done=False)
                    elif b.get('type') == 'tool_result' and b.get('tool_use_id') in t['calls']:
                        x = str(b.get('content')); k = t['calls'][b['tool_use_id']]
                        m = re.search(r'background[^.]{0,40}?ID: (\w+)', x[:400])
                        if m: k['id'] = m.group(1)
                        else: k['done'] = True
        t['calls'] = {k: v for k, v in t['calls'].items() if not v['done'] and ts_ok(v)}
    return T

def ts_ok(v): return now - v['ts'] < 14 * 86400

def label(f):
    if f == PROJECT: return 'lead'
    try: d = json.load(open(f[:-6] + '.meta.json', encoding='utf-8')).get('description', '')
    except (OSError, ValueError): d = ''
    return 'agent %s (%s)' % (os.path.basename(f)[6:-6], d[:50])

def look(state):
    win, rows = windows(), shells(); T = transcripts(state)
    kids = {}
    for p in win.values():   # a program older than its parent is no child: Windows gives the number of an ended program to a new one
        if p['pp'] in win and win[p['pp']]['t'] <= p['t'] + 1: kids.setdefault(p['pp'], []).append(p['p'])
    groups = {}
    for r in rows: groups.setdefault(r['s'], []).append(r)
    cmds = {r['w']: r['c'] for r in rows}
    tasks, used = [], set()
    def tree(start):
        got, todo = set(), list(start)
        while todo:
            p = todo.pop()
            if p in got or p not in win: continue
            got.add(p); todo += kids.get(p, [])
        return got
    own = int(os.environ.get('CLAUDE_PID') or 0)
    allshell = {r['w'] for r in rows}
    for s, g in groups.items():
        root = next((r for r in g if r['m'] == s), None)
        outs = {r['o'] for r in g if re.match(r'^[A-Za-z]:/', r['o'])}
        tid = next((m.group(1) for r in g for m in [re.search(r'/tasks/(\w+)\.output$', r['o'])] if m), '')
        cs = root['cs'] if root else ''
        pids = tree([r['w'] for r in g]) - (allshell - {r['w'] for r in g})
        if not (cs or tid) or not pids: continue
        tasks.append(dict(key='s%d' % s, tid=tid, cs=cs, pids=pids, outs=outs)); used |= pids
    for p in kids.get(own, []):   # the small starter program above a shell belongs to the task that began with it
        if p in used or p not in win or win[p]['n'].lower() != 'bash.exe': continue
        near = [t for t in tasks if t['pids'] and abs(min(win[q]['t'] for q in t['pids']) - win[p]['t']) <= 2]
        if near: near[0]['pids'].add(p); used.add(p)
    for p in kids.get(own, []):
        if p in used or p not in win or win[p]['n'].lower() not in ('pwsh.exe', 'powershell.exe', 'cmd.exe', 'bash.exe'): continue
        pids = tree([p]) - used; tasks.append(dict(key='w%d' % p, tid='', cs=SESSION, pids=pids, outs=set())); used |= pids
    open_ = [(f, k, v) for f, t in T.items() for k, v in t['calls'].items()]
    for t in tasks:
        t['start'] = min((win[p]['t'] for p in t['pids']), default=now)
        t['other'] = bool(t['cs'] and SESSION and t['cs'] != SESSION)
        o = next((x for x in open_ if t['tid'] and x[2]['id'] == t['tid']), None)
        if not o:   # still in the foreground: the last unanswered call before it started
            c = [x for x in open_ if not x[2]['id'] and -3 <= t['start'] - x[2]['ts'] <= 1200]
            mine = [w for p in t['pids'] for w in re.findall(r'[\w./:-]{6,}', cmds.get(p, '')) if p in cmds and '__CLAUDE' not in cmds[p] and 'snapshot' not in cmds[p]]
            score = lambda x: sum(w in x[2]['c'] for w in set(mine))
            top = max(map(score, c), default=0); c = [x for x in c if score(x) == top]
            # Nothing of its text to go by: say so, never guess. Only a PowerShell call, which shows no text, goes by its start.
            if not top: c = [x for x in c if t['key'][0] == 'w' and t['start'] - x[2]['ts'] <= 20] if len({x[0] for x in c}) == 1 else []
            o = max(c, key=lambda x: x[2]['ts'], default=None)
        t['f'], t['what'] = (o[0], o[2]['d']) if o else ('', '')
    return win, tasks, used, T

def round_(state, limit=LIMIT, only=None):
    win, tasks, used, T = look(state); old = state.get('tasks', {}); new = {}; found = []
    for t in tasks:
        cpu = {str(p): win[p]['cpu'] for p in t['pids'] if win[p]['n'].lower() not in IDLE}
        size = sum(os.path.getsize(f) for f in t['outs'] if os.path.isfile(f))
        w = old.get(t['key']); fresh = not w or abs(w['start'] - t['start']) > 5
        if fresh: w = dict(start=t['start'], cpu={}, size=-1, moved=now, at=now - 1)
        spent = sum(c - w['cpu'].get(p, 0) for p, c in cpu.items())
        moved = now if (not fresh and (spent / max(1, now - w['at']) > .02 or size != w['size'])) else w['moved']
        new[t['key']] = dict(start=t['start'], cpu=cpu, size=size, moved=moved, at=now)
        t['quiet'] = (now - moved) / 60; t['age'] = (now - t['start']) / 60
        t['self'] = any('watchdog-loop.sh' in win[p]['c'] or 'watchdog-tasks.py' in win[p]['c'] for p in t['pids'])
    for t in tasks:
        k = ''
        if t['other']: t['why'] = 'another session'; continue
        busy = any(u is not t and u['f'] == t['f'] and u['quiet'] < limit['quiet'] and not u['self'] for u in tasks)
        handed = T.get(t['f'], {}).get('handed', 0) if t['f'] else 0
        if not t['f']: k = 'NOOWNER' if t['age'] > limit['owner'] else ''
        elif handed and now - handed > limit['left'] * 60: k = 'LEFT'
        elif t['self']: k = ''
        elif t['quiet'] > limit['quiet'] and not busy: k = 'QUIET'
        elif t['age'] > limit['old']: k = 'OLD'
        t['why'] = k or ('explained' if t['f'] else 'new')
        if k and (only is None or t['pids'] & only): found.append((k, t['key'], t))
    for p, x in win.items():
        if p in used or not ROOT.search(x['c']) and x['n'].lower() not in ('testhost.exe',): continue
        if x['n'].lower() in ('claude.exe', 'explorer.exe', 'code.exe', 'conhost.exe', 'vlc.exe'): continue
        server = re.search(r'nodeReuse|VBCSCompiler|build-server', x['c']); age = (now - x['t']) / 60
        if age > limit['server' if server else 'loose'] and only is None:
            found.append(('LOOSE', 'l%d' % p, dict(age=age, quiet=0, f='', what=x['n'] + ' ' + x['c'][-80:], tid='', pids={p})))
    state['tasks'] = new
    return tasks, found, win

def show(k, t):
    who = label(t['f']) if t['f'] else 'unknown'
    return 'TASK %s %s min=%d quiet=%d owner=%s pids=%s: %s' % (k, t['tid'] or '-', t['age'], t['quiet'], who, ','.join(map(str, sorted(t['pids'])[:4])), t['what'])

def load():
    try: return json.load(open(STATE, encoding='utf-8'))
    except (OSError, ValueError): return {}

def save(state):
    json.dump(state, open(STATE + '.tmp', 'w', encoding='utf-8')); os.replace(STATE + '.tmp', STATE)

def sees_itself(tasks): return any(t['self'] and t['f'] for t in tasks)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    state = load()
    if '--selftest' in sys.argv:
        # Numbers nobody else uses: only these exact programs are ever stopped, never one of an agent.
        nap, end = '9%04d' % (os.getpid() % 10000), '7%04d' % (os.getpid() % 10000)
        ours = lambda x: x['n'].lower() in ('sleep.exe', 'tail.exe') and x['c'].rstrip().endswith((' ' + nap, ' -n ' + end))
        plant = subprocess.Popen([BASH, '-c', '/usr/bin/sleep %s | /usr/bin/tail -n %s; :' % (nap, end)],
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(4); st = {'transcripts': state.get('transcripts', {})}; now = time.time()
        tasks, _, win = round_(st); state['transcripts'] = st['transcripts']; save(state)
        mine = {p for p, x in win.items() if ours(x)}
        time.sleep(4); now = time.time()
        zero = dict(LIMIT, owner=0, quiet=.05); _, found, win = round_(st, zero, mine)
        for p, x in windows().items():
            if ours(x): subprocess.run(['taskkill', '/F', '/PID', str(p)], capture_output=True)
        plant.kill()
        me = sees_itself(tasks)
        if found and me: print('SELFTEST ok planted=found itself=found tasks=%d' % len(tasks)); sys.exit(0)
        print('TASK BLIND planted=%s itself=%s: the watchdog no longer sees what it must see; repair it first' % ('found' if found else 'MISSED', 'found' if me else 'MISSED')); sys.exit(1)
    tasks, found, win = round_(state); told = state.setdefault('told', {})
    if not sees_itself(tasks): found.append(('BLIND', 'self', dict(age=0, quiet=0, f='', what='it cannot find its own task: repair it first', tid='', pids=set())))
    ours = [t for t in tasks if not t['other']]
    lines = ['TASKS %s running=%d explained=%d new=%d unexplained=%d other_sessions=%d' % (time.strftime('%H:%M'), len(ours), sum(t['why'] == 'explained' for t in ours), sum(t['why'] == 'new' for t in ours), len(found), len(tasks) - len(ours))]
    lines += [show(t['why'], t) for t in sorted(ours, key=lambda t: -t['age'])] + [show(k, t) for k, _, t in found if k in ('LOOSE', 'BLIND')]
    open(os.path.join(H, 'watchdog-tasks.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    keys = {}
    for k, key, t in found:
        m = k + '|' + key
        if now - told.get(m, 0) >= REPEAT[k] * 60: print(show(k, t)); keys[m] = now
        else: keys[m] = told[m]
    state['told'] = keys; save(state)
