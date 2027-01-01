"""ENERGY-001 Stage A. Parent, small sector validation, signed free and pair calibration only."""
from itertools import combinations,product
import numpy as np, pandas as pd, qp002 as q, math, json,hashlib
from pathlib import Path
pi=np.pi
settings=list(product(q.LAW_MU, q.LAW_TH))
def check():
 for key,val in json.load(open('seal.json')).items():
  fn='qp002.py' if key.endswith('py') else 'QP002_CONTRACT.md'
  assert hashlib.sha256(Path(fn).read_bytes()).hexdigest()==val
def lift(N,mu,theta,m):
 # Explicit tensor product of disjoint gates via sparse occupation list.
 states=list(combinations(range(2*N),m)); ix={s:i for i,s in enumerate(states)}
 def mat(lay):
  d={a:(a,b,G,h,0) for (a,b),G,h in lay}
  d.update({b:(a,b,G,h,1) for (a,b),G,h in lay})
  M=np.zeros((len(states),len(states)),complex)
  for j,s in enumerate(states):
   terms=[]
   for a,b,G,h,i in map(d.get,s):
    if a in s and b in s:
     if i==0: terms.append([((a,b),h)])
    else: terms.append([((a,),G[0,i]),((b,),G[1,i])])
   for row in product(*terms):
    M[ix[tuple(sorted(z for t,_ in row for z in t))],j]+=math.prod(x[1] for x in row)
  return M
 B,A=map(mat,q.layers(N,mu,theta))
 return A@B,A,states
def validation():
 check(); r=[]
 for N,(mu,h) in product([4,6],settings):
  theta=h*pi
  # Independent construction: explicitly index every bit string, write gates in place.
  dim=4**N; full=np.arange(dim)
  U,A,states=lift(N,mu,theta,3); ix=np.array([sum(1<<z for z in s) for s in states])
  X=np.zeros((dim,len(ix)),complex); X[ix,np.arange(len(ix))]=1
  for part in (0,1):
   for x in range(N):
    a,b=(2*x+1,2*((x-1)%N)) if part==0 else (2*x,2*x+1)
    left=full[((full>>a)&1==1)&((full>>b)&1==0)]; right=left^(1<<a)^(1<<b)
    if part==0:
     n=np.sqrt(1-mu**2)
     X[left],X[right]=-1j*mu*X[left]+n*X[right],n*X[left]-1j*mu*X[right]
    else:
     X[left],X[right]=X[right].copy(),X[left].copy()
     X[left|(1<<b)]*=np.exp(1j*theta)
  mx=lambda a: float(np.max(np.abs(a)))
  lift_err=mx(X[ix]-U); X[ix]=0
  S=np.array(states); C=((-1)**((S//2+S%2)%2)).sum(axis=1)
  mirror=[states.index(tuple(sorted((2*(-(i//2)%N)+1-(i%2)) for i in s))) for s in states]
  shift=[states.index(tuple(sorted((i+2)%(2*N) for i in s))) for s in states]
  tests=dict(lift=lift_err,leakage=mx(X),unitary=mx(U.conj().T@U-np.eye(len(U))),colour=mx(U*(C[:,None]+C[None,:])),
    translation=mx(U[np.ix_(shift,shift)]-U),mirror=mx(U[np.ix_(mirror,mirror)]-U),
    reverse=mx(A@U.conj()@A.conj().T-U.conj().T),time_square=mx(A@A.conj()-np.eye(len(A))),
    lower1=mx(lift(N,mu,theta,1)[0]-q.one_coherence(N,mu)),
    lower2=mx(lift(N,mu,theta,2)[0]-q.two_coherence(N,mu,theta)[0].toarray()))
  assert max(tests.values())<1e-12
  r.append(dict(N=N,mu=mu,theta_pi=h,dim=len(U),**tests))
 pd.DataFrame(r).to_csv('lift.csv',index=False)
 print('lift max',pd.DataFrame(r).iloc[:,4:].max())
def bands():
 # p uses plane exp(+i p x), opposite the sign of qp002.k_block. Both laws even.
 N=512; x=np.arange(N)-N//2; p=2*pi*np.fft.fftfreq(N); rows=[]
 for mu in q.LAW_MU:
  n=np.sqrt(1-mu**2)
  U=q.one_coherence(N,mu)
  for sign in (1,-1):
   w=sign*np.arccos(n*np.cos(p))
   ev=np.exp(-1j*w); v=n*np.sin(p)/np.sin(w)
   spin=np.column_stack([np.ones(N), (ev-n*np.exp(-1j*p))/(-1j*mu)])
   spin/=np.linalg.norm(spin,axis=1)[:,None]
   for m in range(32):
    k=m*N//32
    b=np.exp(1j*p[k]*x[:,None])*spin[k]
    residual=np.linalg.norm(U@b.ravel()-ev[k]*b.ravel())/np.sqrt(N)
    dp=np.angle(np.exp(1j*(p-p[k]))); f=spin*np.exp(-dp**2/(4*.045**2))[:,None]
    f/=np.linalg.norm(f)
    state=np.roll(np.fft.ifft(f,axis=0,norm='ortho'),N//2,axis=0).ravel()
    first=x@(abs(state.reshape(N,2))**2).sum(axis=1)
    # exact tagged one-particle tick as sparse operation
    g=q.sp.csr_matrix(U)
    for _ in range(48): state=g@state
    meas=(x@(abs(state.reshape(N,2))**2).sum(axis=1)-first)/48
    pred=v@(abs(f)**2).sum(axis=1)
    rows.append(dict(mu=mu,m=m,sign=sign,p=p[k],omega=w[k],eigen_residual=residual,central_v=v[k],v_packet=pred,v_measured=meas,err=abs(meas-pred)))
 r=pd.DataFrame(rows);r.to_csv('singles.csv',index=False)
 print('one-particle checks',r.eigen_residual.max(),r.err.max());assert max(r.eigen_residual.max(),r.err.max())<1e-10
def pairs():
 # Discover candidates before comparing any dispersion relation. Magnitudes after selection.
 rec=[]; degeneracies=[]; audit=[]
 for N in (128,256):
  for mu,h in settings:
   u,s=q.two_coherence(N,mu,pi*h); g=q.node_gap(s,N); i=np.asarray(s)
   C2=(((-1)**((i//2+i%2)%2)).sum(axis=1))**2
   for m in range(17): # remaining 15 by verified reflection
    k,B,T=q.k_block(N,u,s,m*N//32)
    probs=T.conjugate().multiply(T).real.T
    c=probs@C2; d=np.rint(probs@g)
    assert np.max(np.abs((c[:,None]-c[None,:])*B))<1e-10
    for sec in [0,4]:
     j=np.where(abs(c-sec)<1.e-6)[0]; dist=d[j];b=B[np.ix_(j,j)]
     lam,V=np.linalg.eig(b); w=-np.angle(lam)
     L=abs(lam[:,None]-lam[None,:]); np.fill_diagonal(L,10)
     mult=(L.min(axis=1)<1e-8)
     for lam0 in (1,-1):
      count=(abs(lam-lam0)<1e-8).sum()
      if count>1:degeneracies.append([N,mu,h,m,sec,lam0,count])
     assert np.all((~mult)|(abs(lam**2-1)<1e-7))
     pr=abs(V)**2; gap=dist@pr; tail=(dist>=N/2-2)@pr
     keep=(~mult)&(gap<8)&(tail<1.e-5)
     for ii in np.where(keep)[0]:
      rec.append([N,mu,h,m,sec,int(np.sign(w[ii])),w[ii],gap[ii],tail[ii],L[ii].min(),(dist>32)@pr[:,ii],(dist>48)@pr[:,ii],(dist>64)@pr[:,ii]])
     audit.append([N,mu,h,m,sec,len(lam),int(mult.sum()),int(keep.sum()),np.min(gap[(~mult)&(~keep)],initial=np.inf)])
   print('calibrated',N,mu,h,flush=True)
 cols='N mu theta_pi m C2 sign omega mean_gap P_edge spectral_isolation P_gt32 P_gt48 P_gt64'.split()
 t=pd.DataFrame(rec,columns=cols);t.to_csv('localized.csv',index=False)
 pd.DataFrame(degeneracies,columns='N mu theta_pi m C2 eigenvalue multiplicity'.split()).to_csv('degeneracies.csv',index=False)
 pd.DataFrame(audit,columns='N mu theta_pi m C2 dim degenerate selected other_min_gap'.split()).to_csv('pair_counts.csv',index=False)
 z=t[t.N==256].merge(t[t.N==128],how='outer',on=cols[1:6],suffixes=['','_small'],validate='1:1')
 k=2*pi*z.m/32; a=1-z.mu**2
 z['reference_abs']=np.arccos(np.where(z.C2==0,a*np.cos(k)-z.mu**2*np.cos(pi*z.theta_pi),a/(1+z.mu**2)*np.cos(k)))
 z['error']=abs(abs(z.omega)-z.reference_abs)
 z['stable']=(abs(z.mean_gap-z.mean_gap_small)<0.05)&(abs(z.omega-z.omega_small)<1e-5)&(z.P_edge<1.e-6)
 z.to_csv('pair_calibration.csv',index=False)
 print(z.groupby(['C2','sign']).agg({'error':'max','stable':['sum','size'],'P_edge':'max','spectral_isolation':'min','mean_gap':'max'}))
 print(z[~z.stable].head(12))
if __name__=='__main__':
 validation();bands();pairs()
