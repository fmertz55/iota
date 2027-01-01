"""Independent 2-packet initial-state contamination diagnostic only. No encounter evolved."""
from packets import *
def edge_modes(N):
 mid=N//2
 return [(d,a,a^(d%2)) for d in range(1,mid+1) for a in [0,1]]
def edge_ts(N,mu):
 n=np.sqrt(1-mu*mu);label=edge_modes(N);idx={t:j for j,t in enumerate(label)}
 def opts(x,s):return ((x+1-2*s,s,n),(x,1-s,-1j*mu))
 ii=[];jj=[];amps=[];shifts=[]
 for j,(d,a,b) in enumerate(label):
  if d==1 and a==0 and b==1:
   # both occupy one edge. Exact unchanged both-full gate, then node swaps
   ii.append(idx[(1,1,0)]);jj.append(j);amps.append(1);shifts.append(0);continue
  for (x,s,c),(y,t,e) in itertools.product(opts(0,a),opts(d,b)):
   amp=c*e; g=(y-x)%N
   assert g>0
   if g>N//2:shift=y;key=((-g)%N,t,s)
   else:shift=x;key=(g,s,t)
   amp*=np.sqrt((.5 if d==N//2 else 1)/(.5 if key[0]==N//2 else 1))
   ii.append(idx[key]);jj.append(j);amps.append(amp);shifts.append(shift)
 return np.array(ii),np.array(jj),np.array(amps),np.array(shifts)
def edge_block(N,ts,m):
 B=block(N,ts,tw*m/N)
 return B if m%2==0 else B[:-2,:-2]
def edge_compare(N,mu,h):
 coords=edge_modes(N);ts=edge_ts(N,mu);U,s=q.two_coherence(N,mu,h*pi);labels={a:i for i,a in enumerate(s)}
 mx=0.
 for m in range(N):
  k=tw*m/N;B=edge_block(N,ts,m);T=np.zeros((len(s),B.shape[0]),complex)
  for j,(d,a,b) in enumerate(coords[:B.shape[0]]):
   length=N if d<N//2 else N//2
   for x in range(length):
    st=tuple(sorted([2*x+a,2*((x+d)%N)+b]))
    T[labels[st],j]=np.exp(1j*k*x)/np.sqrt(length)
  mx=max(mx,np.max(abs(U@T-(B.T@T.T).T)))
 return mx
def projectors(N,mu,h,edge):
 # Finite-ring modes for the previously independently identified node or edge branches.
 n=np.sqrt(1-mu*mu);a=n*n;b=-mu**2*np.cos(pi*h)
 ts=edge_ts(N,mu) if edge else transitions(N,mu,h)
 g=np.array([t[0] for t in (edge_modes(N) if edge else modes(N))])
 rows=[];P=np.zeros((1+int(edge),N,N),complex)
 worst=0.;worst_gap=0.
 for j in range(N):
  k=tw*j/N; B=edge_block(N,ts,j) if edge else block(N,ts,k);D=B.shape[0]
  phase=w(k,a/(1+mu**2)) if edge else w(k,a,b)
  for i in range(1+int(edge)):
   target=np.exp(-1j*(1-2*i)*phase)
   fac=splu(B-sp.eye(D,format='csc')*(target*(1+1e-6)))
   z=np.zeros(D,complex);z[0]=1
   for _ in range(4):
    z=fac.solve(z);z/=np.linalg.norm(z)
   er=np.linalg.norm(B@z-target*z);worst=max(worst,er);worst_gap=max(worst_gap,g[:D]@(abs(z)**2))
   P[i,j,:D]=z.conj()
 assert worst<1e-10 and worst_gap<8,(worst,worst_gap)
 return P,worst,worst_gap
def packet(N,sx,mu,p,pos):
 n=np.sqrt(1-mu*mu);k=tw*np.fft.fftfreq(N);dk=wrap(k-p);sigma=1/(2*sx)
 f=np.exp(-dk**2/(4*sigma**2)-1j*k*pos)
 f[abs(dk)>8*sigma]=0;f/=np.linalg.norm(f)
 z=np.column_stack([np.ones(N),(np.exp(-1j*w(k,n))-n*np.exp(-1j*k))/(-1j*mu)])
 z/=np.linalg.norm(z,axis=1)[:,None]
 return np.fft.ifft(z*f[:,None],axis=0,norm='ortho')
def initial(N,A,B,node,edges):
 weights=[]
 for edge,P in [(False,node),(True,edges)]:
  d,a,b=np.array(edge_modes(N) if edge else modes(N)).T;x=np.arange(N)[:,None]
  y=(x+d)%N
  Z=A[x,a]*B[y,b]+B[x,a]*A[y,b]
  Z=np.fft.fft(Z,axis=0,norm='ortho')
  if edge:
   Z[:,-2:]/=np.sqrt(2);Z[1::2,-2:]=0
  weights.append((abs(Z)**2).sum())
  weights.extend((abs((P*Z[None,:,:]).sum(axis=2))**2).sum(axis=1))
 W=weights[0]+weights[2]
 expected=1+abs(np.vdot(A,B))**2-2*(abs(A*B)**2).sum()
 assert abs(W-expected)<1e-11 and abs(W-1)<1e-7
 return np.asarray(weights)/W
def main():
 check();mx=max(edge_compare(N,mu,h) for mu,h in settings for N in (8,12,16))
 print('edge small lift',mx,flush=True);assert mx<1.e-12
 df=pd.read_csv('packet_geometry.csv');rows=[];vs=[]
 for N,T,sx in config:
  for mu in q.LAW_MU:
   ep,err,gap=projectors(N,mu,0,True);vs.append([N,mu,'all','edge',err,gap,mx])
   for s,(m_mu,h) in enumerate(settings):
    if m_mu!=mu:continue
    node,err,gap=projectors(N,mu,h,False);vs.append([N,mu,h,'node',err,gap,np.nan])
    sub=df[(df.N==N)&(df.setting==s)&(df.role!='excluded')]
    for r in sub.itertuples():
     p=[packet(N,sx,mu,u,x) for u,x in [(r.p,-r.x_in),(-r.p,r.x_in),(0.,0)]]
     for i,j in [(0,1),(0,2),(1,2)]:
      t=initial(N,p[i],p[j],node,ep)
      rows.append([s,N,r.m,r.role,i+1,j+1,*t,sum(t[[1,3,4]])])
    print('initial only',N,s,err,gap,flush=True)
 out=pd.DataFrame(rows,columns='setting N m role i j C2zero node C2four edge_plus edge_minus all_held'.split());out.to_csv('pair_initial.csv',index=False)
 pd.DataFrame(vs,columns='N mu theta_pi family residual max_gap edge_lift_error'.split()).to_csv('packet_modes.csv',index=False)
 print(out.groupby(['setting','role'])[['node','edge_plus','edge_minus','all_held']].max())
if __name__=='__main__':main()
