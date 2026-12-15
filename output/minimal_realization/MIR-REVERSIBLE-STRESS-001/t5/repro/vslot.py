import sys, json, numpy as np
sys.path.insert(0,'/home/claude/t5/repro')
import cases as C
from core import X0
from collections import defaultdict
cnt=defaultdict(lambda:[0,0])
seen=defaultdict(int)
for case in C.INPUTS['cases']:
    if seen[case['rule']]>=6: continue
    seen[case['rule']]+=1
    R=C.get_rule(case['rule']); D=case['Delta']
    gx=int(R.species[case['X']]['v']*D)
    Xo=(case['X'],case['tauX'],X0)
    for o in (case['alpha'],case['beta']):
        s1=C.slots(R,case,o,1); s2=C.slots(R,case,o,2)
        t=1600
        w1,_,_=R.run([Xo,C.obj(o,s1)],[t]); w2,_,_=R.run([Xo,C.obj(o,s2)],[t+D])
        ok=np.array_equal(np.roll(w1[t],gx),w2[t+D])
        cnt[case['rule']][0]+=ok; cnt[case['rule']][1]+=1
print(dict(cnt))
