import sys, json, time
sys.path.insert(0,'/home/claude/t5/repro')
from multiprocessing import Pool
import cases as C
def strip(r):
    return r
if __name__=='__main__':
    t=time.time()
    cs=C.INPUTS['cases']
    # heavy ones first
    order=sorted(range(len(cs)), key=lambda i: cs[i]['kind']!='order+readback')
    res=[None]*len(cs)
    with Pool(2) as pool:
        for k,(i,r) in enumerate(pool.imap_unordered(lambda_i:=None or __import__('runner').f, order)):
            res[i]=r
            if k%20==0: print(k, round(time.time()-t), flush=True)
        json.dump(res, open('/home/claude/t5/repro/raw_cases.json','w'))
        print('cases done', round(time.time()-t), flush=True)
        el=list(pool.imap(__import__('runner').g, C.INPUTS['elasticity_collisions'], chunksize=10))
        json.dump(el, open('/home/claude/t5/repro/raw_elastic.json','w'))
    print('all done', round(time.time()-t), flush=True)
