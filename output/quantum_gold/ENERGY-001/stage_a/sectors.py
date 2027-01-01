"""Translation structure and colour support. No multi-step or encounter calculation."""
import numpy as np
import pandas as pd
from itertools import product
from math import comb
from calibration import lift,check,settings
from census import tw
def spatial():
    rows=[]
    for N in (4,6):
        for s,(mu,h) in enumerate(settings):
            U,A,S=lift(N,mu,np.pi*h,3)
            labels={q:j for j,q in enumerate(S)}
            seen=set()
            orbits=[]
            for q in S:
                if q in seen:continue
                orbit=[]
                while q not in seen:
                    seen.add(q)
                    orbit.append(labels[q])
                    q=tuple(sorted((x+2)%(2*N) for x in q))
                orbits.append(orbit)
            for m in range(N):
                keep=[o for o in orbits if len(o)*m%N==0]
                short=2 if N%3==0 else 0
                dim=(comb(2*N,3)-short*(N//3))//N+short*(m%3==0)
                assert len(keep)==dim
                F=np.zeros((len(S),dim),complex)
                for j,o in enumerate(keep):
                    F[o,j]=np.exp(1j*tw*m/N*np.arange(len(o)))/np.sqrt(len(o))
                M=F.conj().T@U@F
                err=abs(U@F-F@M).max()
                assert err<1e-12 and (abs(M)>1e-12).sum(axis=0).max()<=8
                rows.append((N,s,m,dim,err))
    df=pd.DataFrame(rows,columns='N setting m dim intertwine_error'.split())
    df.to_csv('sector_checks.csv',index=False)
    print(len(df),'small momentum blocks max error',df.intertwine_error.max())

def colour():
    # Free asymptotic channels. The signed momentum partner under J=(-1)^x Z
    # has opposite frequency sign and k shifted by pi. C=sum J. In symmetrized
    # triples, a pair of partner modes contributes 1 to sum_{i<j} <J_i J_j>.
    rows=[]
    for s,L in product(range(6),(16,32)):
        z=np.load(f'roots/s{s}_L{L}.npz')
        ids=z['triples'].astype(int)
        jj=(ids%L+L//2)%L+L*(ids<L)
        n=sum((jj[:,i]==ids[:,j]).astype(int) for i,j in [(0,1),(0,2),(1,2)])
        P=ids.sum(axis=1)%L
        wt=(3-n)/4
        assert min(wt)>0 and max(wt)<1
        for j in range(6):
            ii=z['i'+str(j)]
            # An isolated C_pair^2=0 mode supports |C|=1 only.
            # C_pair^2=4 and a free signed single support |C|=1,3.
            for m in range(L):
                sel=P==m
                r=sel[ii]
                ix=ii[r]
                rows.append((s,L,m,j,sel.sum(),len(ix),np.unique(ix).size,
                    sel.sum()-np.unique(ix).size,len(ix),len(ix) if j>=2 else 0,
                    (wt[ix]==.75).sum(),(wt[ix]==.5).sum(),(wt[ix]==.25).sum()))
    df=pd.DataFrame(rows,columns='setting L total_m j inputs roots open closed common_absC1 common_absC3 roots_free_w1_075 roots_free_w1_050 roots_free_w1_025'.split())
    df.to_csv('sector_census.csv',index=False)
    d=df.groupby(['setting','L','j'])[['inputs','roots','open','closed']].sum()
    c=pd.read_csv('census.csv').set_index(['setting','L','j']).rename(columns={'has_root':'open'})
    assert d.equals(c[d.columns].sort_index())
    print(df.groupby('L')[['roots','common_absC1','common_absC3']].sum())
if __name__=='__main__':
    check();spatial();colour()
