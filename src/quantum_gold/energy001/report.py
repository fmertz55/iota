"""Tabulate the sealed tests without selecting any outcomes. Also save the complete readouts in CSV form."""
from score import read,rows,Path,sys,pd,json
import numpy as np

def flatten(d,prefix=''):
    for k,v in d.items():
        if isinstance(v,dict):yield from flatten(v,prefix+k+'_')
        elif isinstance(v,list):
            for i,t in enumerate(v):yield prefix+k+'_'+str(i), t
        else:yield prefix+k,v

def summarize(dest,cache):
    dest=Path(dest)
    d=read(dest,cache)
    if not len(d):return
    details=[];cases=[]
    for f in sorted(dest.glob('s*_m*_N*_*.json')):
        info=json.loads(f.read_text())
        idx=dict((k,info[k]) for k in ('setting','role','m','N','direction'))
        assert abs(sum(info['sector_norms'])-info['initial_norm'])<1.e-12
        for k,obs in enumerate(info['reads']):
            rec={**idx,**dict(flatten(obs))}
            rec['persistence']=info['persistence']
            rec['aperture_loss']=info['aperture_loss']
            rec['seconds']=info['seconds'];rec['peak_GiB']=info['peak_KiB']/2**20
            rec['accounted']=sum(obs[key] for key in ('node','edgeP','edgeM','wide_free','unresolved','pair_continuum'))
            rec['off_target_node']=obs['node']-obs['receiver']['target']
            rec['mirror_difference']=abs(obs['receiver']['plus_K']-obs['receiver']['minus_K'])
            assert rec['off_target_node']>-1e-10 and abs(rec['accounted']-obs['norm'])<1e-10
            assert obs['three']['mass']<=obs['window_three']+1.e-10
            assert abs(obs['receiver']['positive']+obs['receiver']['negative']-obs['node'])<1e-10
            assert abs(obs['receiver']['minus_K']+obs['receiver']['plus_K']-obs['receiver']['target'])<1.e-10
            assert obs['t']==(info['N']//8+round(.9*(info['N']//8)) if not k else info['N']//4)
            details.append(rec)
    frame=pd.DataFrame(details)
    frame.to_csv(dest/'readouts.csv',index=False)
    for r in rows():
        if r.N!=768:continue
        g=d[(d.setting==r.setting)&(d.m==r.m)]
        key=dict(setting=r.setting,mu=r.mu,theta_pi=r.theta_pi,m=r.m,role=r.role)
        if len(g)!=4:
            cases.append(dict(**key,executed=len(g),complete=False));continue
        c=g[g.arm=='capture'].sort_values('N');b=g[g.arm=='release'].sort_values('N')
        assert len(c)==len(b)==2
        cases.append(dict(**key,executed=4,complete=True,valid=bool(g.valid.all()),
            cap_768=c.final.iloc[0],cap_960=c.final.iloc[1],rel_768=b.final.iloc[0],rel_960=b.final.iloc[1],
            H1=bool(c.replicated.all()),H2=bool(c.replicated.all() and c.attribution.all()),
            H3=bool(b.replicated.all()),qualified=bool(g.replicated.all() and c.attribution.all())))
    tab=pd.DataFrame(cases)
    tab.to_csv(dest/'cases.csv',index=False)
    if tab[tab.role=='development'].complete.all():
        n=sum((tab.setting<5)&(tab.role=='development')&(tab.qualified==True))
        print('Development with full holdout support:',n,'->', 'confirm' if n>=3 else 'stop')
    print(tab.to_string(index=False))
if __name__=='__main__':summarize(*sys.argv[1:3])
