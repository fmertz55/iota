"""Stage A arithmetic, symmetry support and pre-encounter diagnostics. No scattering data."""
import math, hashlib
from pathlib import Path
from itertools import permutations
import numpy as np
import pandas as pd
from overlap import packet,settings,config,w,tw,check

def initial_colour(N,sx,r):
    # Norm of a three-mode hard-core permanent on a specified set of slots.
    # Sum the six relative permutations and use inclusion-exclusion for repeated slots.
    # No three-body evolution or wavefunction array.
    psi=np.array([packet(N,sx,r.mu,p,x).ravel() for p,x in
                  ((r.p,-r.x_in),(-r.p,r.x_in),(0.,0.))])
    c=np.arange(2*N)
    plus=((c//2+c%2)%2)==0
    def norm(mask):
        z=psi[:,mask]
        a=0j
        for perm in permutations(range(3)):
            x,y,t=z.conj()*z[list(perm)]
            a+=x.sum()*y.sum()*t.sum()-(x*y).sum()*t.sum()-(y*t).sum()*x.sum()-(x*t).sum()*y.sum()+2*(x*y*t).sum()
        assert abs(a.imag)<1e-12
        return a.real
    Z=norm(np.ones(2*N,dtype=bool))
    return Z,1-(norm(plus)+norm(~plus))/Z

def parent():
    check()
    assert hashlib.sha256(Path('DESIGN.md').read_bytes()).hexdigest()==Path('design.sha256').read_text().split()[0]
    read=lambda s:pd.read_csv('qp002_out/qp002_'+s+'.csv')
    p=read('validity').iloc[0]
    assert p.V1_circuit_err<1e-12 and p.V2_unitary_err<1e-12 and p.V3_blocks_count_ok==1
    assert p.V3_blocks_err<1e-10 and p.V4_one_coherence_err<1e-10
    a,b=read('law'),read('size')
    assert len(a)==486 and len(b)==9 and max(a.P_edge.max(),b.P_edge.max())<1e-6
    assert a.law_err.max()<1e-6 and a.law_err.median()<1e-12
    x,y=[b[b.mu==m].set_index('theta_pi') for m in (.06,.24)]
    assert (x.mean_gap>3*y.mean_gap).all() and (abs(x.s-.5)<.02).all() and (abs(x.s-.5)<abs(y.s-.5)).all()
    print('parent V1-4, HELD, LAW, SPREAD, SIZE pass',a.law_err.max(),a.law_err.median(),a.P_edge.max(),b.P_edge.max())

def resources():
    rows=[]
    for N,T,sx in config:
        D=math.comb(2*N,3)
        long=(D-2*N//3)//N
        assert long*N+2*(N//3)==D
        mm=long+2
        rows.append(dict(N=N,ticks=2*T,D=D,full_vector_GiB=D*16/2**30,max_block=mm,
            vector_MiB=16*mm/2**20,block_core_MiB=192*mm/2**20,max_contributions=8*D*2*T))
    d=pd.DataFrame(rows)
    print(d.to_string(index=False),'\n34 x sum',34*d.max_contributions.sum())
    d.to_csv('resources.csv',index=False)

def main():
    parent()
    resources()
    f=pd.read_csv('families.csv',keep_default_na=False)
    print(f.groupby(['setting','fail']).size())
    geom=pd.read_csv('packet_geometry.csv',keep_default_na=False)
    d=geom[geom.role!='excluded'].copy()
    keys=['setting','N','m','role']
    q=pd.read_csv('packet_checks.csv')
    init=pd.read_csv('pair_initial.csv').groupby(keys).all_held.max().reset_index(name='max_pairwise_initial')
    d=d.merge(q,on=keys,validate='1:1').merge(init,on=keys,validate='1:1')
    assert len(d)==70 and (d.groupby(['setting','m']).size()==2).all() and (d.fail=='').all()
    assert (d.template_change>5*d.resolution).all() and (d.joint_rms<d.resolution).all()
    assert (abs(d.transfer+d.reverse_change)<1e-10).all() and (abs(d.p-d.reverse_p)<1e-10).all()
    assert (d.wrap_margin>0).all() and (d.early_pair_clearance>0).all() and (d.early_free_clearance>0).all()
    d['reverse_pair_k']=-d.K
    d['reverse_free_k']=-d.k_r
    d['target_C2']=1
    d['input_hardcore_norm_sq'],d['input_C2_1']=zip(*(initial_colour(r.N,r.sx,r) for r in d.itertuples()))
    assert (d.input_C2_1>.74).all()
    n=np.sqrt(1-d.mu**2)
    d['grid_K']=np.rint(d.K*d.N/tw)*tw/d.N
    d['grid_phase_miss']=abs(w(d.grid_K,n*n,-d.mu**2*np.cos(np.pi*d.theta_pi))+w(d.grid_K,n)-2*d.omega_in-d.omega_ref)
    assert (d.grid_phase_miss<tw/d.N).all()
    assert (abs(d.transfer-d.same_K_gap-d.relative_motion)<1e-10).all()
    # Interpretive checks added after geometry selection. Never used to select or replace a family.
    d['mixed_gap']=d.omega_B-w(d.K,n*n,d.mu**2)
    d['near_free_gap']=np.minimum(d.mixed_gap,d.same_K_gap)
    d['change_vs_moving']=d.omega_r-d.omega_in
    d['moving_R']=d.change_vs_moving/d.resolution
    d['gap_fraction']=d.same_K_gap/d.transfer
    assert (d.near_free_gap>0).all()
    # Verify the continuum edges independently by a dense relative-momentum sweep.
    k=np.linspace(-np.pi,np.pi,131072,endpoint=False)
    for r in d[d.N==768].itertuples():
        a=np.sqrt(1-r.mu**2)
        f1,f2=w(k,a),w(r.K-k,a)
        assert abs(np.min(f1+f2)-r.omega_B-r.same_K_gap)<1e-8
        assert abs(np.max(f1-f2)-r.omega_B+r.mixed_gap)<1e-8
    d.to_csv('manifest.csv',index=False)
    z=d[d.N==768]
    print(z[['setting','m','role','transfer','relative_motion','same_K_gap','gap_fraction','near_free_gap','gain_R','gap_R']].to_string(index=False))
    fl=d.assign(plus=d.gap_R>5,nearest=d.near_free_gap>5*d.resolution).groupby(['setting','m'])[['plus','nearest']].all()
    print('both sizes',fl.groupby(level=0).sum())
    for n,g in d.groupby('N'):
        print(n, 'centers passing',len(g))
        print(g[['input_hardcore_norm_sq','input_C2_1','joint_rms','resolution','gain_R','wrap_margin','grid_phase_miss','near_free_gap','max_pairwise_initial']].agg(['min','max']).T.to_string(float_format=lambda x:f'{x:.14g}'))
        for suffix in ['_wrap_tail','_early_tail','_out_window','_speed_check','_meet_center','_width_w']:
            print(suffix,g.filter(regex=suffix+'$').abs().max().max())
        print('max template balance',g.template_balance.abs().max(),'min template ratio',(g.template_change/g.resolution).min())
    print('max pairwise selected',d[d.role!='reserve'].max_pairwise_initial.max())
if __name__=='__main__':main()
