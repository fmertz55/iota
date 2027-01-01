"""One-packet propagation, signed pair mode construction and independent checks.
No interacting three-occupation data enter this program."""
from motions import *
import scipy.sparse as sp
from scipy.sparse.linalg import splu
from functools import lru_cache
import qp002 as q
def modes(N):
 mid=N//2
 return [(0,0,1)]+[(d,a,(1-a) if d%2==0 else a) for d in range(1,mid) for a in [0,1]]+[(mid,0,1)]
def transitions(N,mu,h):
 # |C|=0 pair with representative (0,a),(d,b) has no doubly occupied edge.
 n=np.sqrt(1-mu*mu);label=modes(N);idx={t:j for j,t in enumerate(label)}
 def opts(x,s):return ((x+1-2*s,s,n),(x,1-s,-1j*mu))
 ii=[];jj=[];amps=[];shifts=[]
 for j,(d,a,b) in enumerate(label):
  for (x,s,c),(y,t,e) in itertools.product(opts(0,a),opts(d,b)):
   amp=c*e; g=(y-x)%N
   if g==0:amp*=np.exp(1j*pi*h)
   if g>N//2 or (g in [0,N//2] and s>t):
    shift=x0=y; key=((-g)%N,t,s)
   else:shift=x;key=(g,s,t)
   ii.append(idx[key]);jj.append(j);amps.append(amp);shifts.append(shift)
 return np.array(ii),np.array(jj),np.array(amps),np.array(shifts)
def block(N,ts,k):
 i,j,a,z=ts
 return sp.csc_matrix((a*np.exp(-1j*k*z),(i,j)),shape=(N,N))
def compare(N,mu,h):
 coords=modes(N);ts=transitions(N,mu,h);U,s=q.two_coherence(N,mu,h*pi);labels={a:i for i,a in enumerate(s)}
 mx=0.
 for m in range(N):
  k=tw*m/N;T=np.zeros((len(s),N),complex)
  for j,(d,a,b) in enumerate(coords):
   for x in range(N):
    st=tuple(sorted([2*x+a,2*((x+d)%N)+b]))
    T[labels[st],j]=np.exp(1j*k*x)/np.sqrt(N)
  mx=max(mx,np.max(abs(U@T-(block(N,ts,k).T@T.T).T)))
 return mx
def analyze(N,T,sx,mu,h,d,side):
 k=tw*np.fft.fftfreq(N);x=np.arange(N)-N//2;n=np.sqrt(1-mu**2)
 a=n*n;b=-mu**2*np.cos(pi*h)
 out=[];sigma=1/(2*sx);ts=transitions(N,mu,h)
 g=np.array([t[0] for t in modes(N)])
 def gaussian(p,pos):
  dk=wrap(k-p)
  rate=np.exp(-dk**2/(4*sigma**2)-1j*k*pos)
  rate[abs(dk)>8*sigma]=0
  return rate/np.linalg.norm(rate)
 @lru_cache(None)
 def eigen(j):
  # AFTER two-size localization. Shift-invert interpolates the calibrated mode on the packet mesh.
  B=block(N,ts,k[j]);target=np.exp(-1j*w(k[j],a,b))
  fac=splu(B-sp.eye(N,format='csc')*(target*(1.+1e-6)))
  z=np.zeros(N,complex);z[0]=1
  for _ in range(4):z=fac.solve(z);z/=np.linalg.norm(z)
  z*=np.exp(-1j*np.angle(z[0]))
  err=np.linalg.norm(B@z-target*z)
  assert err<1e-10 and g@(abs(z)**2)<8
  return z,err
 for row in d.itertuples():
  rec={'setting':row.setting,'m':row.m,'N':N,'role':row.role}
  # Outgoing templates are independently defined eigenpackets. Reverse preparation AM* leaves site densities unchanged.
  for typ,p,pos,width in [('in',row.p,-row.x_in,row.free_window),('ref',0.,0,row.free_window),
          ('out',row.k_r,row.x_free,row.free_window),('bound',row.K,row.x_B,row.pair_window)]:
   amp=gaussian(p,pos); nz=np.flatnonzero(amp); P=abs(amp)**2
   if typ=='bound':
    freq=w(k,a,b); speed=v(k,a,b); z=np.zeros((N,N),complex); err=0
    for j in nz:
     z[j],e=eigen(j);err=max(err,e)
    rec['eig_error']=err;rec['count_K']=len(nz)
    rec['pair_P_gt32']=P@(abs(z[:,g>32])**2).sum(axis=1)
    rec['pair_P_gt64']=P@(abs(z[:,g>64])**2).sum(axis=1)
    rec['pair_mean_gap']=P@((abs(z)**2)@g)
    # Map anchor x and gap d to absolute positions x and x+d before taking spatial statistics.
    # Keeping all relative coordinates avoids treating the two sites as coincident.
    DG=g[None,:]
   else:
    freq=w(k,n); speed=v(k,n); ev=np.exp(-1j*freq)
    z=np.column_stack([np.ones(N),(ev-n*np.exp(-1j*k))/(-1j*mu)])
    z/=np.linalg.norm(z,axis=1)[:,None]
    DG=np.zeros((1,2))
   rec[typ+'_width_w']=np.sqrt(P@(freq-P@freq)**2)
   rec[typ+'_width_k']=np.sqrt(P@(wrap(k-p)**2))
   rec[typ+'_mean_w']=P@freq
   rec[typ+'_mean_velocity']=P@speed
   for frac in [0.,0.1,1.]:
    t=round(T*frac)*(1 if typ in ('in','ref') else -1)
    Q=abs(np.fft.fftshift(np.fft.ifft(z*(amp*np.exp(-1j*freq*t))[:,None],axis=0,norm='ortho'),axes=0))**2
    assert abs(Q.sum()-1)<1e-12
    x1=x[:,None];x2=(x1+DG+N//2)%N-N//2
    xc=(x1+x2)*.5
    X=(Q*xc).sum()
    sd=np.sqrt((Q*(xc-X)**2).sum())
    if frac==0:
     rec[typ+'_sigma_x']=sd;rec[typ+'_center']=X
     rec[typ+'_out_window']=Q[(abs(x1-pos)>width)|(abs(x2-pos)>width)].sum()
     rec[typ+'_wrap_tail']=Q[(abs(x1)>=N//2-2*T)|(abs(x2)>=N//2-2*T)].sum()
     ref=X
    if frac==0.1:
     y=round(.9*pos)
     rec[typ+'_early_tail']=Q[(abs(x1-y)>width)|(abs(x2-y)>width)].sum()
    if frac==1.:
     rec[typ+'_meet_center']=X;rec[typ+'_meet_sd']=sd
     rec[typ+'_speed_check']=abs((X-ref)/t-P@speed)
  rec['joint_rms']=np.sqrt(2*rec['in_width_w']**2+sum(rec[nm+'_width_w']**2 for nm in ('ref','out','bound')))
  rec['template_balance']=2*rec['in_mean_w']+rec['ref_mean_w']-rec['out_mean_w']-rec['bound_mean_w']
  rec['template_change']=rec['out_mean_w']-rec['ref_mean_w']
  out.append(rec)
 print(N,mu,h,'modes',eigen.cache_info(),flush=True)
 return out
def run():
 check();r=[]
 for mu,h in settings:
  for N in [8,12,16]:
   err=compare(N,mu,h);r.append(dict(N=N,mu=mu,theta_pi=h,err=err))
   assert err<1e-12
 pd.DataFrame(r).to_csv('pair_block_validation.csv',index=False)
 print('block',max(a['err'] for a in r),flush=True)
 table=pd.read_csv('packet_geometry.csv');rows=[]
 for s,(mu,h) in enumerate(settings):
  for N,T,sx in config:
   d=table[(table.setting==s)&(table.N==N)&(table.role!='excluded')]
   rows+=analyze(N,T,sx,mu,h,d,s)
 df=pd.DataFrame(rows);df.to_csv('packet_checks.csv',index=False)
 print(df.abs().max() if False else df.select_dtypes('number').abs().max().to_string())
if __name__=='__main__':run()
