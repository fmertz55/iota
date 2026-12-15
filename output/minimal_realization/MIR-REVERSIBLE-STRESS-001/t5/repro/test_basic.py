import sys, time, json, numpy as np
sys.path.insert(0,'/home/claude/t5/repro')
from core import Rule, evolve
import cases as C
rng=np.random.default_rng(1)
# reversibility check
for w in [147, 22, 250, 123]:
    p=rng.integers(0,2,500,dtype=np.uint8); c=rng.integers(0,2,500,dtype=np.uint8)
    p0,c0=p.copy(),c.copy()
    evolve(p,c,137,w); evolve(p,c,137,w,backward=True)
    assert np.array_equal(p,p0) and np.array_equal(c,c0)
    # forward one step by hand
    p=p0.copy(); c=c0.copy(); evolve(p,c,1,w)
    l=np.roll(c0,1); r=np.roll(c0,-1); idx=4*l+2*c0+r
    new=((w>>idx)&1).astype(np.uint8)^p0
    assert np.array_equal(p,c0) and np.array_equal(c,new)
print('reversibility + step ok')
# timing
case=C.INPUTS['cases'][0]
t=time.time(); r=C.run_case(case); print(time.time()-t); print({k:v for k,v in r.items() if k!='info'})
