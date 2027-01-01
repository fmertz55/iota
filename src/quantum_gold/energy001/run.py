"""Frozen autonomous capture and independent reciprocal release. No output enters evolution."""
from detector import *
import argparse, gc, resource, hashlib
def verify():
    seal=ROOT/'specs/icp_quantum_gold/energy001_seal.json'
    for p,d in json.loads(seal.read_text()).items():
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==d, p
def one(r,kind,cache,threads):
    start=time.monotonic()
    cal=np.load(file(cache,r.N,r.setting))['modes']
    prep,loss=capture(r) if kind=='capture' else release(r,cal)
    s=Wave(r.N,r.mu,np.pi*r.theta_pi,threads)
    s.start(prep); del prep
    assert s.bounds[0]>2*r.T and s.bounds[1]+2*r.T<=r.N-2
    init=s.read(48,24,2*r.T,r.x_B,r.x_in,r.free_window,r.pair_window,False,False)[0]
    vals=[];spec=[]
    out=dict(setting=r.setting,m=r.m,N=r.N,role=r.role,direction=kind,
            initial_norm=s.norm,aperture_loss=loss,initial=init.tolist(),bounds=s.bounds)
    for t in range(1,2*r.T+1):
        s.go(t)
        if t%24==0:
            print(r.setting,r.m,r.N,kind,t,round(s.mem(),1),s.tail,round(time.monotonic()-start,1),flush=True)
        if t in (r.T+round(.9*r.T),2*r.T):
            q,z=measure(r,s,cal,t-r.T)
            vals.append(q);spec.append(z);gc.collect()
    out.update(reads=vals,persistence=persist(r,*spec,vals[1]['t']-vals[0]['t']),
               seconds=time.monotonic()-start,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return out
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('cache');ap.add_argument('dst');ap.add_argument('--phase',choices=['development','confirmation'],default='development')
    ap.add_argument('--threads',type=int,default=8);ap.add_argument('--case',type=int,default=None)
    arg=ap.parse_args()
    verify()
    job=[(r,k) for r in rows() if r.role==arg.phase for k in ('capture','release')]
    # Development sweep includes all settings before refinement. No selection by outcome.
    job.sort(key=lambda e:(e[0].N,e[0].setting,e[0].m,e[1]))
    dst=Path(arg.dst);dst.mkdir(parents=True,exist_ok=True)
    for j,(r,k) in enumerate(job):
        if arg.case is not None and arg.case!=j:continue
        name=dst/f's{r.setting}_m{r.m}_N{r.N}_{k}.json'
        if name.exists():continue
        data=one(r,k,arg.cache,arg.threads)
        text=json.dumps(data,indent=2,allow_nan=False)
        name.with_suffix('.part').write_text(text+'\n')
        name.with_suffix('.part').rename(name)
        print('DONE',name,round(data['seconds'],2),flush=True)
