"""Evaluate the predeclared packet geometry. Only isolated-channel dispersions."""
from census import *
config=[(768,96,8),(960,120,10)]
def design():
 rows=[]; rec=[]
 for s,(mu,h) in enumerate(settings):
  n=np.sqrt(1-mu*mu);a=n*n;b=-mu**2*np.cos(pi*h)
  data=np.load('roots/s%d_L32.npz'%s);ids=data['triples']
  small=0
  for m in range(1,16):
   p=m*tw/32; w0=w(0,n); wp=w(p,n)
   triple_id=int(np.where((ids==[0,m,32-m]).all(axis=1))[0][0])
   K=data['K0'][(data['i0']==triple_id)&(data['ell0']==0)&(data['K0']>1.e-9)&(data['K0']<pi-1.e-9)]
   r=dict(setting=s,mu=mu,theta_pi=h,m=m,p=p,omega_in=wp,omega_ref=w0,triple_id=triple_id)
   if len(K)==0:
    rows.append(dict(r,fail='no_interior_positive_zero_winding_root'));continue
   assert len(K)==1
   K=K[0]; wr=w(K,n); wb=w(K,a,b)
   # independent reverse scalar solve, incoming pair and single at -K,+K, outgoing stationary reference
   rp=brentq(lambda x:2*w(x,n)+w0-w(-K,a,b)-w(K,n),0,pi)
   assert abs(p-rp)<1.e-10
   threshold=2*w(K/2,n); gain=wr-w0;gap=threshold-wb
   assert abs(gain-(2*wp-wb))<1.e-10
   fail=set()
   r.update(K=K,k_r=-K,omega_r=wr,omega_B=wb,transfer=gain,reverse_change=w0-wr,
            delta0=2*w0-w(0,a,b),same_K_gap=gap,relative_motion=2*wp-threshold,reverse_p=rp,
            v_in=v(p,n),v_B=v(K,a,b),v_receiver=-v(K,n))
   for N,T,sx in config:
    sigma=1/(2*sx); R=np.sqrt(5)*sigma+tw/N+1.e-5
    v0=v(p,n); vb=v(K,a,b);vr=v(K,n)
    pos=lambda dt: np.rint(dt*np.array([v0,vb,vr])).astype(int)
    A,B,F=pos(T); u,c,d=pos(T*.9)
    wf=4*sx-1;wh=4*sx+16
    safety=N//2-max(A+wf,B+wh,F+wf)-2*T
    check=[]
    if gain<=5*R:check+=['unresolved_change']
    if min(w0,pi-wp,pi-wb,wb,pi-wr)<5*sigma:check+=['phase_cut']
    if A<8*sx or u<=2*wf: check+=['free_overlap']
    if B+F<8*sx+32 or c+d<=wf+wh:check+=['pair_overlap']
    if safety<=0:check+=['causal_wrap']
    if check:fail.update(check)
    rec.append(dict(r,N=N,T=T,sx=sx,sigma_k=sigma,resolution=R,gain_R=gain/R,gap_R=gap/R,x_in=A,x_B=B,x_free=-F,free_window=wf,pair_window=wh,
        early_free_clearance=u-2*wf,early_pair_clearance=c+d-wf-wh,wrap_margin=safety,fail='|'.join(check)))
   rows.append(dict(r,fail='|'.join(sorted(fail))))
 a=pd.DataFrame(rows);a['role']='excluded'
 for s in range(6):
  good=a[(a.setting==s)&(a.fail=='')]
  order=sorted(good.index,key=lambda i:(abs(a.loc[i,'m']-8),a.loc[i,'m']))
  for j,i in enumerate(order):a.loc[i,'role']='development' if j==0 else ('confirmation' if j<=2 else 'reserve')
 a['signed_root']='node+, free+';a.to_csv('families.csv',index=False)
 b=pd.DataFrame(rec).merge(a[['setting','m','role']],on=['setting','m'])
 b.to_csv('packet_geometry.csv',index=False)
 print(pd.crosstab(a.setting,a.role))
 print(a.groupby('fail').size())
 print(b[(b.N==768)&(b.role.isin(['development','confirmation']))][['setting','m','K','transfer','delta0','same_K_gap','relative_motion','gain_R','gap_R','x_in','x_B','x_free','wrap_margin']].to_string(index=False))
if __name__=='__main__':design()
