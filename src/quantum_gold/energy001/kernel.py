import numpy as np, ctypes as C, os, sys, time
from pathlib import Path
HOME=Path(__file__).resolve().parent
ROOT=HOME.parents[2]
A=ROOT/'output/quantum_gold/ENERGY-001/stage_a'
sys.path[:0]=[str(A),str(HOME.parent)]
import qp002 as parent
from packets import modes, transitions, block
from overlap import edge_modes, edge_ts, edge_block, packet
from scipy.sparse import eye
from scipy.sparse.linalg import splu
from scipy import fft
lib=C.CDLL(str(HOME/'walk.so'))
P=C.c_void_p;I=C.c_int;D=C.c_double
for fname,ret,args in [('build',P,[I,D,D,I]),('destroy',None,[P]),('prepare',D,[P]*5+[I,I]),('evolve',D,[P,I,D]),('bytes_used',C.c_long,[P]),('snapshot',None,[P,P]),('readout',None,[P]+[I]*7+[P]*3)]:
    q=getattr(lib,fname);q.restype=ret;q.argtypes=args
def ptr(x):
    if x is None:return None
    assert x.flags.c_contiguous and x.dtype in (np.complex128,np.float64)
    return x.ctypes.data
class Wave:
    def __init__(self,N,mu,theta,threads=4):
        self.N=N;self.obj=lib.build(N,mu,theta,threads);self.t=0;self.tail=0.
    def __del__(self):
        if getattr(self,'obj',None):lib.destroy(self.obj)
    def start(self,abc):
        a,b,c,p=abc
        assert a.shape==(2*self.N,)
        mask=(a!=0)
        if p is None:mask|=(b!=0)|(c!=0)
        else:mask|=np.any(p!=0,axis=0)|np.any(p!=0,axis=1)
        i=np.nonzero(mask)[0];x=i//2-i%2
        assert x.min()>0 and x.max()<self.N-1
        self.bounds=(int(x.min()),int(x.max()))
        self.norm=lib.prepare(self.obj,*map(ptr,abc),*self.bounds)
        assert self.norm>0
    def go(self,t,eps=2.e-20):
        assert t>=self.t
        v=lib.evolve(self.obj,t-self.t,eps)
        assert v>=0,'support approaching seam'
        self.t=t;self.tail+=v/np.sqrt(self.norm)
    def snap(self):
        a=np.zeros((2*self.N,)*3,complex)
        lib.snapshot(self.obj,ptr(a));return a
    def read(self,d,g,w,xb,xin,f,R,pairs=True,three=False):
        z=np.zeros(12);p=np.zeros((2*(2*w+1),4*d+1,2*w+1),complex) if pairs else None
        t=np.zeros((2*(2*f+1),)*3,complex) if three else None
        lib.readout(self.obj,d,g,w,xb,xin,f,R,ptr(p),ptr(t),ptr(z))
        return z/self.norm,p,t
    def mem(self):return lib.bytes_used(self.obj)/2**20
def single(N,mu,sx,p,x,radius):
    a=np.roll(packet(N,sx,mu,p,x),N//2,axis=0).ravel()
    y=np.arange(N*2)//2-N//2
    outside=abs(y-x)>radius
    loss=np.linalg.norm(a[outside])**2
    a[outside]=0
    return a/np.linalg.norm(a),float(loss)
def capture(r,sham=False):
    # Free packet reference at 0. Outward orientation used for a control.
    N=r.N; h=1 if not sham else -1
    z=[single(N,r.mu,r.sx,p,x,6*r.sx) for p,x in
       [(h*r.p,-r.x_in),(-h*r.p,r.x_in),(0.,0)]]
    return [x[0] for x in z]+[None],max(x[1] for x in z)

def test():
    import itertools
    from calibration import lift,settings
    # One U vs. the independent occupation lift. Random products restricted away from the seam.
    rng=np.random.default_rng(713681)
    maxerr=0
    for N in [8,10]:
        slots=np.arange(2*N)
        for mu,theta in settings:
            U,_,S=lift(N,mu,theta*np.pi,3)
            ix=tuple(np.asarray(S).T)
            for pair in [False,True]:
                a=rng.normal(size=(3,2*N))+1j*rng.normal(size=(3,2*N))
                a[:,(slots//2<3)|(slots//2>=N-2)]=0
                a/=np.linalg.norm(a,axis=1)[:,None]
                s=Wave(N,mu,np.pi*theta,1)
                M=np.outer(a[1],a[2])+np.outer(a[2],a[1])
                s.start((a[0],None,None,M) if pair else (*a,None))
                start=s.snap()[ix]
                i,j,k=ix; expected=a[0,i]*M[j,k]+a[0,j]*M[i,k]+a[0,k]*M[i,j]
                maxerr=max(maxerr,abs(start-expected).max())
                s.go(1,0)
                y=s.snap()[ix];z=s.read(3,1,N//2-1,1,1,1,2,False)[0]
                maxerr=max(maxerr,abs(y-U@expected).max(),abs(z[0]-1))
                assert maxerr<1e-12,(maxerr,z)
    print('one tick maximum error',maxerr,flush=True)
if __name__=='__main__':test()
