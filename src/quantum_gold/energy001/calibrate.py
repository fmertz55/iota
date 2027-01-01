"""No interacting 3-body data. Preflight on calibrated isolated pairs, including moving continuum."""
from detector import *
def controls(r,cal):
    # Construct the closest all-free comparison in the same (+,+,+) branch as Stage A.
    # Put the two close travelers into a symmetrized packet. Remove all three held projections
    # in the isolated U2 sector BEFORE any observation; compare with independent held modes.
    from overlap import initial,projectors
    N=r.N;mu=r.mu;h=r.theta_pi
    meta=pd.read_csv(A/'free_comparison.csv')
    row=meta[(meta.setting==r.setting)&(meta.N==N)&(meta.m==r.m)&(meta.split>0)].iloc[0]
    k,_,_=bands(N,mu)
    # Resolve the isolated pair using full relative basis, then test the 48-cell aperture.
    a,b=[packet(N,r.sx,mu,p,0) for p in [row.k1,row.k2]]
    pos=0;negative=0;adj=0;removed=0;sum0=0
    for kind,labs in enumerate([modes(N),edge_modes(N)]):
        d,i,j=np.array(labs).T
        x=np.arange(N)[:,None];y=(x+d)%N
        Z=a[x,i]*b[y,j]+a[y,j]*b[x,i]
        z=fft.fft(Z,axis=0,norm='ortho')
        if kind:z[:,-2:]/=np.sqrt(2);z[1::2,-2:]=0
        sum0+=np.vdot(z,z).real
        keep=d<=48
        idx=np.where(d==0,0,4*d-3+2*i+j)[keep]
        P=full[kind]
        coef=np.einsum('jkd,kd->jk',P,z)
        removed+=np.vdot(coef,coef).real
        z-=np.einsum('jk,jkd->kd',coef,P.conj())
        adj+=np.linalg.norm(z[:,d<=3])**2
        sub=cal[1:,:,idx] if kind else cal[:1,:,idx]
        negative+=np.linalg.norm(np.einsum('jkd,kd->jk',sub.conj(),z[:,keep]))**2
    amp=np.exp(-wrap(k-r.K)**2/(4*r.sigma_k**2))
    pos=np.sum(abs(amp)**2*np.sum(abs(cal[0])**2,axis=1)**2)/np.vdot(amp,amp).real
    prep,loss=capture(r)
    init=[initial(N,prep[i].reshape(N,2),prep[j].reshape(N,2),*full) for i,j in [(0,1),(0,2),(1,2)]]
    initmax=max(sum(t[[1,3,4]]) for t in init)
    # Unmasked 3-body launch leakage upper bound from sum over three choices of spectator.
    # Pair projection is 1-Lipschitz. Missing repeated slots add at most the norms below.
    rep=sum(np.sqrt(2)*np.linalg.norm(prep[i]*prep[j]) for i,j in [(0,1),(0,2),(1,2)])
    leak=(3*np.sqrt(initmax*(1+1.e-7))+2*rep)**2
    _,lossp=release(r,cal)
    return dict(setting=r.setting,N=N,m=r.m,role=r.role,isolated_positive=pos,
                close_free_after_projection=adj/(sum0-removed),subtracted_bound=removed/sum0,
                false_positive=negative/(sum0-removed),initial_pair=initmax,launch_bound_numerator=leak,
                free_cut=loss,release_cut=lossp,free_compare_k=row.kr)
if __name__=='__main__':
    import sys
    from overlap import projectors
    cache=Path(sys.argv[1]);cache.mkdir(exist_ok=True,parents=True)
    vals=[]
    for s in range(6):
        for N in [768,960]:
            rs=[r for r in rows() if r.setting==s and r.N==N]
            r=rs[0];name=file(cache,N,s)
            if not name.exists():make_modes(cache,r)
            info=np.load(name);cal=info['modes']
            full=[projectors(N,r.mu,r.theta_pi,k)[0] for k in (False,True)]
            for rr in rs:
                val=controls(rr,cal)
                val.update(mode_resid=float(info['err']),worst_mode_tail=float(info['tail']))
                vals.append(val)
            print('calibrated',s,N,vals[-1],flush=True)
            pd.DataFrame(vals).to_csv(cache/'controls.csv',index=False)
