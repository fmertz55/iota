"""Outcome-independent scoring. Missing runs never pass. Read only committed family IDs."""
import json,sys
import pandas as pd
from detector import rows
from pathlib import Path
def score(v,r,a):
    x,y=v['reads']
    init=v['initial']; rev=v['direction']=='release'
    floor=max(a.false_positive,a.launch_bound_numerator/v['initial_norm'],1e-12)
    numeric=max(abs(o['norm']-1) for o in [x,y])
    color=max(max(abs(o['C1']-init[1]),abs(o['Cmean']-(-1)**o['t']*init[2])) for o in [x,y])
    inv=2*y['tail_bound']+2*64*2.221e-16*y['t']
    part=max(abs(sum(o[k] for k in ['node','edgeP','edgeM','pair_continuum','wide_free','unresolved'])-1) for o in [x,y])
    valid=(max(numeric,color,inv)<1e-10 and part<=1e-6 and min(x['pair_continuum'],y['pair_continuum'])>=-1e-10 and
           floor<=1e-6 and a.mode_resid<1e-8 and a.isolated_positive>=.999 and a.false_positive<1e-6)
    w=lambda o:o['three']['mass'] if rev else o['receiver']['target']
    minw=min(w(x),w(y))
    isolated=max(x['unresolved'],y['unresolved'])<=.01
    big=minw>=max(.001,10*floor)
    separated=rev or (v['persistence']>=.90 and y['receiver']['mean_sep']>x['receiver']['mean_sep'] and
         all(o['receiver']['localized']>=.8*o['receiver']['target'] for o in (x,y)))
    if rev:
        signed=all(abs(o['three']['reverse_change']+r.transfer)<=r.resolution and
           abs(o['three']['reverse_change'])>5*r.resolution and o['three']['rms_phase']<=r.resolution
           and o['three']['rms_P']<=r.resolution for o in (x,y))
        accept=valid and big and separated and isolated and signed
        specific=False
    else:
        signed=all(abs(q['delta_recv']-r.transfer)<=r.resolution and
          abs(q['delta_recv'])>5*r.resolution and abs(q['delta_pair']-q['delta_recv'])<=r.resolution
          and q['phase_rms']<=r.resolution and q['momentum_rms']<=r.resolution
          and q['target']>=.90*o['node'] and abs(q['abs_kr']-r.K)<=4*r.sigma_k
          and abs(q['abs_K']-r.K)<=4*r.sigma_k for o in [x,y] for q in [o['receiver']])
        accept=valid and big and separated and isolated
        # H2 requires a bound-state signal, independent signed single, and a conservative
        # ambiguity bound. Any globally unresolved channel can count against attribution.
        specific=accept and signed and max(o['unresolved'] for o in [x,y])+floor<=.10*minw
    return dict(setting=r.setting,m=r.m,N=r.N,role=r.role,arm=v['direction'],valid=valid,
        norm_error=numeric,charge_error=color,inverse_bound=inv,partition_error=part,
        early=w(x),final=w(y),node_final=y['node'],unresolved=max(x['unresolved'],y['unresolved']),
        leakage_floor=floor,threshold=big,separation=separated,resolved=isolated,
        signed=signed,arm_gate=accept,attribution=specific,persistence=v['persistence'],
        change=y['three']['reverse_change'] if rev else y['receiver']['delta_recv'],prediction=-r.transfer if rev else r.transfer,
        on_support=(y['receiver']['target']/max(1e-100,y['node']) if not rev else None))
def read(dst,cache):
    ans=[]
    controls=pd.read_csv(Path(cache)/'controls.csv')
    for r in rows():
        a=controls[(controls.N==r.N)&(controls.m==r.m)&(controls.setting==r.setting)].iloc[0]
        for kind in ['capture','release']:
            f=Path(dst)/f's{r.setting}_m{r.m}_N{r.N}_{kind}.json'
            if f.exists():ans.append(score(json.loads(f.read_text()),r,a))
    z=pd.DataFrame(ans)
    if len(z):
        z['replicated']=False
        for _,g in z.groupby(['setting','m','arm']):
            if len(g)==2:
                a,b=g.sort_values('N').final
                z.loc[g.index,'replicated']=bool(g.arm_gate.all() and abs(a-b)<=max(.001,.2*a))
        z.to_csv(Path(dst)/'scores.csv',index=False)
        print(z.to_string(index=False))
    return z
if __name__=='__main__':read(*sys.argv[1:3])
