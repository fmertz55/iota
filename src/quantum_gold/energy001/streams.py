"""Memory-only execution path for the sealed run. The score, preparations and measurement
functions are imported unchanged. Orthogonal C sectors share no physical slot triples.
Collect complex amplitudes, never probabilities, before projecting the joint detector."""
from run import *
import kernel as old
import ctypes, tempfile, subprocess
p=ctypes.CDLL(str(HOME/'shard.so'))
for name in ['build','destroy','prepare','evolve','bytes_used','snapshot','readout']:
    getattr(p,name).argtypes=getattr(lib,name).argtypes
    getattr(p,name).restype=getattr(lib,name).restype
p.setodd.argtypes=[ctypes.c_void_p,ctypes.c_int]
p.setodd.restype=None
def make(N,mu,theta,threads,odd):
    old.lib=lib if odd<0 else p
    s=Wave(N,mu,theta,threads)
    if odd>=0:p.setodd(s.obj,odd)
    return s
def check():
    # One complete operator step on arbitrary products. Multi-step test uses disjoint cones.
    rng=np.random.default_rng(5812)
    worst=0
    for n,t in [(16,1),(52,4)]:
        for mu in (.35,.65):
            for h in (.3,.6,.8):
                data=[]
                for l in range(3):
                    a=np.zeros(2*n,complex)
                    idx=slice(6,2*n-6) if n==16 else slice(14+34*l,20+34*l)
                    a[idx]=rng.normal(size=a[idx].shape)+1j*rng.normal(size=a[idx].shape)
                    data.append(a/np.linalg.norm(a))
                prep=data+[None]
                for odd in [-1,0,1,2,3]:
                    s=make(n,mu,np.pi*h,3,odd)
                    s.start(prep);s.go(t)
                    snap=s.snap()
                    vals,q,g=s.read(8,2,n//2-1,3,5,2,2,True,True)
                    if odd<0:target=[snap,q,g,vals*s.norm];got=[0]*4
                    else:got=[x+y for x,y in zip(got,[snap,q,g,vals*s.norm])]
                    del s
                worst=max(worst,max(np.max(abs(x-y)) for x,y in zip(target,got)))
    assert worst<1e-12,worst
    print('storage equivalence max abs error',worst)
def path(temp,t,typ):return Path(temp)/f'{t}-{typ}.raw'
def buffers(temp,r,t,mode):
    return tuple(np.memmap(path(temp,t,i),mode=mode,dtype='complex128',shape=sh) for i,sh in
       enumerate([(8*r.T+2,193,4*r.T+1), (4*r.free_window+2,)*3]))
def collect(s,r,temp,t):
    z=np.zeros(12)
    a,b=buffers(temp,r,t,'r+')
    # Disjoint charge sectors write to disjoint physical coordinates. Window weights only
    # contribute to diagnostics. Spectra and persistence use the complete coherent tensors.
    p.readout(s.obj,48,24,2*r.T,round(r.x_B*((t-r.T)/r.T)),round(r.x_in*((t-r.T)/r.T)),
              r.free_window,r.pair_window,ptr(a),ptr(b),ptr(z))
    del a,b
    return z
def one_sector(r,kind,cache,threads,tmp,odd):
    cal=np.load(file(cache,r.N,r.setting))['modes']
    prep,loss=capture(r) if kind=='capture' else release(r,cal)
    s=make(r.N,r.mu,np.pi*r.theta_pi,threads,odd);s.start(prep);del prep
    assert s.bounds[0]>2*r.T and s.bounds[1]+2*r.T<=r.N-2
    init=s.read(48,24,2*r.T,r.x_B,r.x_in,r.free_window,r.pair_window,False,False)[0]*s.norm
    state=dict(norm=s.norm,initial=init.tolist(),bounds=s.bounds,loss=loss,read=[])
    start=time.monotonic()
    for t in range(1,2*r.T+1):
        s.go(t)
        if t%48==0:
            print(r.setting,r.m,r.N,kind,odd,t,round(s.mem(),1),s.tail,round(time.monotonic()-start,1),flush=True)
        if t in [r.T+round(.9*r.T),2*r.T]:
            z=collect(s,r,tmp,t)
            state['read'].append([z.tolist(),s.tail*np.sqrt(s.norm),s.mem()])
    state['peak']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    Path(tmp,f'{odd}.json').write_text(json.dumps(state))
class Combined:
    def __init__(self,d,tmp,r):
        self.norm=sum(i['norm'] for i in d);self.tmp=tmp;self.r=r;self.d=d
    def select(self,j,t):
        self.t=t
        self.z=sum(np.asarray(i['read'][j][0]) for i in self.d)/self.norm
        self.tail=sum(i['read'][j][1] for i in self.d)/np.sqrt(self.norm)
        self.peak=max(i['read'][j][2] for i in self.d)
    def read(self,*args):return self.z,*buffers(self.tmp,self.r,self.t,'r')
    def mem(self):return self.peak
def execute(r,kind,arg):
    start=time.monotonic()
    cal=np.load(file(arg.cache,r.N,r.setting))['modes']
    with tempfile.TemporaryDirectory(dir=arg.scratch) as tmp:
        stamps=[r.T+round(.9*r.T),2*r.T]
        for t in stamps:buffers(tmp,r,t,'w+')
        # Node pair has C=0. Its product with a single is entirely |C|=1.
        ids=range(4) if kind=='capture' else [1,2]
        states=[]
        for odd in ids:
            subprocess.run([sys.executable,__file__,arg.cache,arg.dst,'--case',str(arg.case),
                '--phase',arg.phase,'--odd',str(odd),'--scratch',tmp,'--threads',str(arg.threads)],check=True)
            states.append(json.loads(Path(tmp,f'{odd}.json').read_text()))
        s=Combined(states,tmp,r)
        init=sum(np.asarray(i['initial']) for i in states)/s.norm
        vals=[];spec=[]
        for j,t in enumerate(stamps):
            s.select(j,t)
            z,q=measure(r,s,cal,t-r.T);vals.append(z);spec.append(q)
        return dict(setting=r.setting,m=r.m,N=r.N,role=r.role,direction=kind,
          initial_norm=s.norm,aperture_loss=states[0]['loss'],initial=init.tolist(),bounds=states[0]['bounds'],
          reads=vals,persistence=persist(r,*spec,stamps[1]-stamps[0]),seconds=time.monotonic()-start,
          peak_KiB=max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,max(i['peak'] for i in states)),
          storage='separate initial odd counts',sector_norms=[i['norm'] for i in states])
if __name__=='__main__':
    if sys.argv[1]=='check':check();sys.exit()
    ap=argparse.ArgumentParser()
    ap.add_argument('cache');ap.add_argument('dst');ap.add_argument('--phase',choices=['development','confirmation'],default='development')
    ap.add_argument('--threads',type=int,default=8);ap.add_argument('--case',type=int,required=True)
    ap.add_argument('--odd',type=int,default=-1);ap.add_argument('--scratch')
    arg=ap.parse_args()
    verify()
    job=sorted([(r,k) for r in rows() if r.role==arg.phase for k in ('capture','release')],
               key=lambda e:(e[0].N,e[0].setting,e[0].m,e[1]))
    r,k=job[arg.case]
    if arg.odd>=0:
        one_sector(r,k,arg.cache,arg.threads,arg.scratch,arg.odd)
    else:
        name=Path(arg.dst)/f's{r.setting}_m{r.m}_N{r.N}_{k}.json'
        if name.exists():sys.exit()
        out=execute(r,k,arg)
        name.with_suffix('.part').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
        name.with_suffix('.part').rename(name)
        print('DONE',name,out['seconds'],flush=True)
