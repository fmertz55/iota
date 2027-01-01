from detector import *
from kernel import test
def calibrate_windows(r,cache):
    """Test the actual three-occupation projection on known launch templates. No three-body ticks."""
    cal=np.load(file(cache,r.N,r.setting))['modes']
    vals={}
    for kind in ['free','held']:
        prep,loss=(capture(r) if kind=='free' else release(r,cal))
        s=Wave(r.N,r.mu,np.pi*r.theta_pi,8)
        s.start(prep)
        q,p,t=s.read(48,24,2*r.T,r.x_B,r.x_in,r.free_window,r.pair_window,True,False)
        a=projected(r,p,cal,s.norm)
        power=(abs(a)**2).sum(axis=(1,2))
        vals[kind]=[float(q[0]),float(q[1]),float(q[6]),float(power[0].sum()),float(power[1:].sum())]
        del p,a,s
    return vals
if __name__=='__main__':
    test()
    for r in rows():
        if r.role=='development':
            path=Path(sys.argv[1])/f'v{r.setting}_{r.N}.json'
            if not path.exists() and file(sys.argv[1],r.N,r.setting).exists():
                v=calibrate_windows(r,sys.argv[1])
                print(r.setting,r.N,v,flush=True)
                path.write_text(json.dumps(v,indent=2)+'\n')
