"""Diagnostics only. Localized-pair subspaces are calibrated from the unchanged two-slot circuit."""
from kernel import *
import pandas as pd
import functools
import json
from scipy import sparse
def rows():
    d=pd.read_csv(A/'manifest.csv')
    return list(d[d.role!='reserve'].sort_values(['role','setting','N','m'],ascending=[False,True,True,True]).itertuples())
def wrap(x):return (x+np.pi)%(2*np.pi)-np.pi
def bands(N,mu):
    k=np.fft.fftfreq(N)*2*np.pi
    n=np.sqrt(1-mu**2); w=np.arccos(n*np.cos(k))
    # QP002 spinors in (+i k x) convention. Negative spinor is the orthogonal complement.
    u=np.stack([np.ones(N),(np.sin(w)-n*np.sin(k))/mu],axis=1)
    u/=np.linalg.norm(u,axis=1)[:,None]
    return k,w,u
def phaseB(k,mu,h):return np.arccos((1-mu**2)*np.cos(k)-mu**2*np.cos(h*np.pi))
def file(cache,N,s):return Path(cache)/f'cal_{s}_{N}.npz'
def make_modes(cache,r):
    N,mu,h=r.N,r.mu,r.theta_pi
    K,_,_=bands(N,mu)
    dmax=48
    out=np.zeros((3,N,1+4*dmax),complex)
    err=tail=0.
    # Same relative coordinates as the independently discovered Stage A modes.
    for edge in [False,True]:
        ts=edge_ts(N,mu) if edge else transitions(N,mu,h)
        labels=edge_modes(N) if edge else modes(N)
        at=np.array([4*d-3+2*a+b if d else 0 for d,a,b in labels])
        keep=at<out.shape[2]
        for j,k in enumerate(K):
            B=edge_block(N,ts,j) if edge else block(N,ts,k)
            D=B.shape[0]
            for tag in ([1,2] if edge else [0]):
                omega=(1 if tag==1 else -1)*np.arccos((1-mu**2)/(1+mu**2)*np.cos(k)) if edge else phaseB(k,mu,h)
                lam=np.exp(-1j*omega)
                M=splu(B-(1+1.e-6)*lam*eye(D,format='csc'))
                z=np.zeros(D,complex);z[0]=1
                for _ in range(4):
                    z=M.solve(z);z/=np.linalg.norm(z)
                z*=np.exp(-1j*np.angle(z[0]))
                err=max(err,np.linalg.norm(B@z-lam*z))
                tail=max(tail,np.sum(abs(z[~keep[:D]])**2))
                out[tag,j,at[keep]]=z[keep[:D]]
    assert err<1.e-10
    np.savez(file(cache,N,r.setting),modes=out,err=err,tail=tail)
    return err,tail
def release(r,cal):
    # Theta = A conjugation on independent isolated templates. Both full nodes get exp(i theta).
    N=r.N;k,_,_=bands(N,r.mu)
    amp=np.exp(-wrap(k-r.K)**2/(4*r.sigma_k**2)-1j*k*(N//2+r.x_B))
    amp[abs(wrap(k-r.K))>8*r.sigma_k]=0
    amp/=np.linalg.norm(amp)
    z=fft.ifft(cal[0]*amp[:,None],axis=0,norm='ortho')
    P=np.zeros((2*N,2*N),complex); x=np.arange(N);R=6*r.sx+16
    for j in range(z.shape[1]):
        d,a,b=((j+3)//4,((j-1)//2)%2,(j-1)%2) if j else (0,0,1)
        y=(x+d)%N;i=2*x+1-a;l=2*y+1-b
        val=z[:,j].conj()*(1 if d else np.exp(1j*np.pi*r.theta_pi))
        allow=(abs(x-N//2-r.x_B)<=R)&(abs(y-N//2-r.x_B)<=R)
        P[i,l]=P[l,i]=np.where(allow,val,0.)
    norm=np.vdot(P,P).real/2
    P/=np.sqrt(norm)
    f,loss=single(N,r.mu,r.sx,r.k_r,r.x_free,6*r.sx)
    a=np.ascontiguousarray(f.reshape(N,2).conj()[:,::-1].reshape(-1))
    return [a,None,None,P],float(max(1-norm,loss))
def projected(r,p,cal,norm,threads=4):
    # Masked pair isometry then total pair momentum and spectral projection.
    # The three branches are orthogonal in the full relative-coordinate space.
    N=r.N;W=p.shape[2]//2
    result=np.zeros((3,N,N,2),complex)
    for i in range(0,len(p),10):
        sl=p[i:i+10];n=len(sl)
        a=fft.fft(sl,n=N,axis=2,norm='ortho',workers=threads)
        for j in range(3):
            # All unrepresented gaps have zero input amplitude by the detector mask.
            result[j,:,N//2-W+i//2:N//2-W+(i+n)//2,:]=np.einsum('bdk,kd->kb',a,cal[j].conj()).reshape(N,n//2,2)
    phase=np.exp(-1j*2*np.pi*np.fft.fftfreq(N)*(N//2-W))
    result*=phase[None,:,None,None]/np.sqrt(norm)
    return result
def joint(r,z,t):
    N=r.N;k,w,u=bands(N,r.mu)
    K=k[:,None];kr=k[None,:]
    v=fft.fft(z,axis=1,norm='ortho',workers=4)
    pos=v[:,:,0]*u[None,:,0]+v[:,:,1]*u[None,:,1]
    neg=-v[:,:,0]*u[None,:,1]+v[:,:,1]*u[None,:,0]
    PB=phaseB(k,r.mu,r.theta_pi)
    total=2*r.omega_in+r.omega_ref
    dist=np.minimum(abs(wrap(K-r.K)),abs(wrap(K+r.K)))
    target=(dist<=4*r.sigma_k)&(abs(wrap(kr+K))<=4*np.sqrt(3)*r.sigma_k)&(abs(PB[:,None]+w[None,:]-total)<=3*r.resolution)&(K*kr<0)&(abs(abs(kr)-r.K)<=4*r.sigma_k)
    data=abs(pos)**2
    mask=data*target; mass=mask.sum()
    wt=mask/max(mass,1.e-100)
    def avg(a):return float((a*wt).sum())
    # Independent spectral readouts, then compare the balance. Frequency from free spinor projection.
    vfree=np.sqrt(1-r.mu**2)*np.sin(k)/np.sin(w)
    vpair=(1-r.mu**2)*np.sin(k)/np.sin(PB)
    one=avg(w[None,:]);two=avg(PB[:,None])
    arr=fft.ifft(z,axis=0,norm='ortho',workers=4)
    space=(abs(arr)**2).sum(axis=-1)
    x=np.arange(N)-N//2; X=x[:,None];Y=x[None,:]
    dt=(t-r.T)/r.T
    win=((abs(X-r.x_B*dt)<=r.pair_window)&(abs(Y-r.x_free*dt)<=r.free_window))|((abs(X+r.x_B*dt)<=r.pair_window)&(abs(Y+r.x_free*dt)<=r.free_window))
    sep=abs(X-Y)
    q=dict(positive=float(data.sum()),negative=float(np.vdot(neg,neg).real),target=float(mass),
       plus_K=float(mask[K[:,0]>0].sum()),minus_K=float(mask[K[:,0]<0].sum()),
       pair_clock=two,single_clock=one,delta_recv=one-r.omega_ref,delta_pair=2*r.omega_in-two,
       vs_moving=one-r.omega_in,matched_gap=avg(2*np.arccos(np.sqrt(1-r.mu**2)*np.cos(K/2))-PB[:,None]),
       phase_rms=np.sqrt(avg((PB[:,None]+w[None,:]-total)**2)),momentum_rms=np.sqrt(avg(wrap(K+kr)**2)),
       abs_K=avg(abs(K)),abs_kr=avg(abs(kr)),receiver_speed=avg(abs(vfree[None,:])),
       pair_speed=avg(abs(vpair[:,None])),localized=float(space[win].sum()),
       mean_sep=float((space*sep).sum()/max(space.sum(),1.e-100)),
       right_single=float(space[:,x>0].sum()),left_single=float(space[:,x<0].sum()))
    # Independent mode of propagation between the two readouts.
    return q,pos*target
def persist(r,z0,z1,dt):
    k,w,u=bands(r.N,r.mu)
    ph=np.exp(-1j*dt*(phaseB(k,r.mu,r.theta_pi)[:,None]+w[None,:]))
    ov=np.vdot(z1,z0*ph); a=np.vdot(z0,z0).real;b=np.vdot(z1,z1).real
    return float(abs(ov)**2/max(a*b,1.e-100))
def three_free(r,psi,norm):
    # Separate, predeclared left/center/right regions. Independent full-ring Fourier readout
    # restricted to the three positive bands selected by the geometry. Absolute probability.
    k,w,u=bands(r.N,r.mu)
    idx=np.arange(psi.shape[0]); x=idx//2-r.free_window
    axes=[];clocks=[]
    for p in (-r.p,0,r.p):
        sel=abs(wrap(k-p))<=4*r.sigma_k
        kk=k[sel]
        A=np.exp(-1j*kk[:,None]*x[None,:])*u[sel][:,idx%2]/np.sqrt(r.N)
        psi=np.tensordot(psi,A.T,axes=([0],[0]))
        axes.append(kk);clocks.append(w[sel])
    weight=abs(psi)**2/norm
    f=float(weight.sum()); wt=weight/max(f,1.e-100)
    E=clocks[0][:,None,None]+clocks[1][None,:,None]+clocks[2][None,None,:]
    P=axes[0][:,None,None]+axes[1][None,:,None]+axes[2][None,None,:]
    means=[float(wt.sum(axis=tuple(j for j in range(3) if j!=i))@clocks[i]) for i in range(3)]
    return dict(mass=f,clocks=means,reverse_change=means[1]-r.omega_r,
                rms_phase=float(np.sqrt((wt*(E-r.omega_B-r.omega_r)**2).sum())),
                rms_P=float(np.sqrt((wt*wrap(P)**2).sum())))

def measure(r,s,cal,dt):
    scale=dt/r.T
    tin=int(np.rint(scale*r.x_in))
    W=2*r.T
    z,p,three=s.read(48,24,W,round(r.x_B*scale),tin,r.free_window,r.pair_window,True,True)
    a=projected(r,p,cal,s.norm)
    del p
    branch=np.sum(abs(a)**2,axis=(1,2,3))
    obs,spec=joint(r,a[0],s.t)
    free=three_free(r,three,s.norm)
    return dict(t=s.t,norm=float(z[0]),C1=float(z[1]),Cmean=float(z[2]),near3=float(z[3]),
       wide_free=float(z[4]),unresolved=float(z[5]),candidate=float(z[6]),
       node=float(branch[0]),edgeP=float(branch[1]),edgeM=float(branch[2]),
       pair_continuum=float(z[6]-branch.sum()),window_three=float(z[8]),three=free,
       receiver=obs,tail_bound=s.tail,outside=float(z[10]),MiB=s.mem()),spec
