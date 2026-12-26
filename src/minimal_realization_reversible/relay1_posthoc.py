
import os,sys,json; from collections import Counter,defaultdict
import numpy as np, relay1 as M
def role_rec(Wd,st,rng,ks):
    s,t,x,_=st; out={}
    for k in range(1,max(ks)+1):
        ro,x,t=M.handover(Wd,x,t,s,M.draw(Wd,s,rng))
        if k in ks: out[k]=(ro,0 if x is None else len(x),0 if x is None else int(np.count_nonzero(x)))
    return out
def blind(a):
    w,nc,nd,ks=a; Wd=M.World(w,2,M.catalogue()[w]); st,_=M.starts(Wd,2*nc,np.random.default_rng([M.SEED,w])); st=st[1::2][:nc]; acc={k:[] for k in ks}; size={k:[] for k in ks}; nul={k:[] for k in ks}
    for i,(s,t,x,y) in enumerate(st):
        R={h:[role_rec(Wd,(s,t,z,None),np.random.default_rng([777,w,i,h,m]),ks) for m in range(nd)] for h,z in ((0,x),(1,y))}
        for k in ks:
            f=lambda q:(q[k][0],q[k][1]>0); g=lambda q:(len(q[k][0]),sum(d for _,d in q[k][0]),q[k][1]>0)
            best=[]
            for feat in (f,g):
                c=defaultdict(lambda:[0,0]); hit=0.0
                for h in (0,1):
                    for q in R[h][:nd//2]: c[feat(q)][h]+=1
                for h in (0,1):
                    for q in R[h][nd//2:]: u=c.get(feat(q),[0,0]); hit+=.5 if u[0]==u[1] else float((u[1]>u[0])==bool(h))
                best.append(hit/(2*(nd-nd//2)))
            acc[k].append(best); size[k].append([np.mean([len(q[k][0]) for h in (0,1) for q in R[h]]),np.mean([q[k][1] for h in (0,1) for q in R[h]])])
    return dict(w=w,acc={k:np.mean(v,0).tolist() for k,v in acc.items()},size={k:np.mean(v,0).tolist() for k,v in size.items()})
