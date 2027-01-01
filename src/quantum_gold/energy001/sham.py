"""Exact causal sham. Enlarge the empty ring only for the control, no wrap or contact."""
from detector import *
def run(r):
    N=r.N;L=3*N;T=r.T
    # copy each compact launch packet to a separate interval; the reverse arm uses a
    # translated node pair and single. Worst-case separation even for maximal propagation.
    # The gap bounds also apply to 1-site timing/translation variants.
    slack=N-2*(6*r.sx+16)-4*T-2
    assert slack>48
    k,omega,u=bands(L,r.mu)
    err=err_v=err_pal=0.
    for a in capture(r)[0][:3]:
        full=np.zeros((L,2),complex);full[N:2*N]=a.reshape(N,2)
        i=np.flatnonzero((abs(full)>0).any(axis=1))
        y=full.copy()
        for t in range(2*T):
            y=np.stack([np.sqrt(1-r.mu**2)*np.roll(y[:,0],1)-1j*r.mu*y[:,1],
                        np.sqrt(1-r.mu**2)*np.roll(y[:,1],-1)-1j*r.mu*y[:,0]],axis=1)
        err=max(err,abs(np.vdot(y,y)-1))
        spec=fft.fft(full,axis=0,norm='ortho')
        pos=(spec*u).sum(axis=1);neg=spec[:,1]*u[:,0]-spec[:,0]*u[:,1]
        pred=pos[:,None]*u*np.exp(-1j*omega[:,None]*2*T)+neg[:,None]*np.stack([-u[:,1],u[:,0]],axis=1)*np.exp(1j*omega[:,None]*2*T)
        err_v=max(err_v,np.linalg.norm(pred-fft.fft(y,axis=0,norm='ortho')))
        for t in range(2*T):
            y=np.stack([np.sqrt(1-r.mu**2)*np.roll(y[:,0],-1)+1j*r.mu*y[:,1],
                        np.sqrt(1-r.mu**2)*np.roll(y[:,1],1)+1j*r.mu*y[:,0]],axis=1)
        err_pal=max(err_pal,np.linalg.norm(y-full))
    assert max(err,err_v,err_pal)<1e-10
    return dict(setting=r.setting,N=N,m=r.m,control_N=L,min_gap=slack,capture=0.,
                unitary=float(err),signed_spectrum=float(err_v),inverse=float(err_pal))
if __name__=='__main__':
    pd.DataFrame([run(r) for r in rows()]).to_csv(Path(sys.argv[1])/'sham.csv',index=False)
