# The rules on made-up tasks: a finished agent's command that waits for ever and its neighbours.
import importlib.util,os,time
sp=importlib.util.spec_from_file_location('w',os.path.join(os.path.dirname(os.path.abspath(__file__)),'watchdog-tasks.py')); w=importlib.util.module_from_spec(sp); sp.loader.exec_module(w)
n=time.time(); w.now=n
def case(name,want,age,quiet,owner='a',handed=0,cpu=0,extra=None):
    t=dict(key='s1',tid='b1',cs='',pids={1},outs=set(),start=n-age*60,other=False,f=owner,what=name); win={1:dict(p=1,pp=0,n='tail.exe',t=n-age*60,cpu=cpu,c='tail -3')}
    ts=[t]; old={'s1':dict(start=t['start'],cpu={'1':0},size=0,moved=n-quiet*60,at=n-300)}
    if extra:
        e=dict(key='s2',tid='b2',cs='',pids={2},outs=set(),start=n-300,other=False,f=owner,what='x'); win[2]=dict(p=2,pp=0,n='godot.exe',t=n-300,cpu=200,c='g'); ts.append(e); old['s2']=dict(start=n-300,cpu={'2':0},size=0,moved=n,at=n-300)
    w.look=lambda st:(win,ts,{1,2},{owner:dict(handed=handed)}); _,f,_=w.round_({'tasks':old}); got=[k for k,key,_ in f if key=='s1']
    print('ok   ' if got==([want] if want else []) else 'WRONG',name,got)
case('agent reported, command waits','LEFT',68*60,68*60,handed=n-60*3600)
case('waits for ever, agent not reported','QUIET',70,70)
case('waits, the agent has other work going',None,70,70,extra=1)
case('the same after 4 hours','OLD',250,250,extra=1)
case('works hard for 2 hours',None,120,0,cpu=250)
case('works hard for 5 hours','OLD',300,0,cpu=250)
case('nobody started it','NOOWNER',12,1,owner='')
case('just started, not in the transcript yet',None,2,1,owner='')
case('agent reported 2 min ago',None,30,1,handed=n-120)
