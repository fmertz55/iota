"""Stage A asymptotic kinematics. Reads only calibration tables and the tagged rule constants."""
import numpy as np, pandas as pd, math, itertools
from scipy.optimize import brentq
from calibration import settings,check
from pathlib import Path
pi=np.pi; tw=2*pi
def wrap(p):return (p+pi)%tw-pi
def w(p,a,b=0):return np.arccos(a*np.cos(p)+b)
def v(p,a,b=0):return a*np.sin(p)/np.sqrt(1-(a*np.cos(p)+b)**2)
def branches(mu,h):
 n=np.sqrt(1-mu**2);edge=(1-mu**2)/(1+mu**2)
 for label,a,b,bs in [('node+',1-mu**2,-mu**2*np.cos(pi*h),1),('edge+',edge,0,1),('edge-',edge,0,-1)]:
  for rs in [1,-1]:yield label,a,b,bs,n,rs
def triple(L,n):
 ids=np.array(list(itertools.combinations_with_replacement(range(2*L),3)))
 signs=np.where(ids<L,1,-1); k=wrap(tw*(ids%L)/L); omega=signs*w(k,n)
 vel=signs*v(k,n); speedgap=np.diff(np.sort(vel,axis=1),axis=1).min(axis=1)
 return ids,ids.sum(axis=1)%L,omega,vel,speedgap
def roots(L,P,W,a,b,bs,n,rs,grid):
 def G(x,p):return bs*w(x,a,b)+rs*w(p-x,n)
 def D(x,p):return bs*v(x,a,b)-rs*v(p-x,n)
 mesh=np.linspace(0,tw,grid+1)
 tasks=[]
 for p in range(L):
  tot=p*tw/L; F=D(mesh,tot)
  breaks=[0.,tw]+list(mesh[abs(F)<1.e-12])
  for j in np.where((F[:-1]*F[1:]<0)&(abs(F[1:])>1e-12)&(abs(F[:-1])>1e-12))[0]:
   breaks.append(brentq(lambda x:D(x,tot),mesh[j],mesh[j+1],xtol=1e-14))
  breaks=np.unique(breaks)
  ii=np.where(P==p)[0];u=W[ii]
  for x,y in zip(breaks[:-1],breaks[1:]):
   left,right=G(x,tot),G(y,tot)
   for ell in range(-2,3):
    f=u-ell*tw
    # half-open intervals, winding W-G=2 pi ell
    on=abs(f-left)<1e-10
    inside=(f>min(left,right)+1e-10)&(f<max(left,right)-1e-10)
    ok=inside|on
    if not ok.any():continue
    idx=ii[ok];tasks.append([idx,np.full(len(idx),ell),np.full(len(idx),x),np.where(on[ok],x,y),np.full(len(idx),right>left)])
 i,e,lo,hi,up=[np.concatenate(c) for c in zip(*tasks)]
 tot=P[i]*tw/L; goal=W[i]-e*tw
 for _ in range(48):
  m=(lo+hi)*.5
  mask=(G(m,tot)<goal)==up
  lo=np.where(mask,m,lo);hi=np.where(mask,hi,m)
 k=(lo+hi)*.5
 assert np.max(abs(G(k,tot)-goal))<1.1e-10
 idx=np.lexsort((k,e,i))
 return i[idx],e[idx],k[idx]
def compare(r,s):
 i,e,k=r;j,f,z=s
 assert np.array_equal(i,j) and np.array_equal(e,f)
 err=abs(np.exp(1j*k)-np.exp(1j*z)).max(initial=0.)
 assert err<1.e-8
 return err
def run():
 check();cal=pd.read_csv('pair_calibration.csv')
 assert len(cal)==306 and cal.stable.all() and cal.error.max()<1.e-7
 assert set(map(tuple,cal[['C2','sign']].values))=={(0,1),(4,1),(4,-1)}
 Path('roots').mkdir(exist_ok=True); rec=[];total=[]
 for s,(mu,h) in enumerate(settings):
  n=np.sqrt(1-mu**2); old={}
  for L in (16,32):
   ids,P,omegas,vel,vg=triple(L,n);W=omegas.sum(axis=1)
   if L==32:
    sub=np.where((ids%2==0).all(axis=1))[0]
    assert np.array_equal(ids[sub]//2,ids16)
    idx16=np.full(len(ids),-1);idx16[sub]=np.arange(len(sub))
   else:ids16=ids
   data=dict(triples=ids.astype('uint8')); any_ok=np.zeros(len(ids),bool);any_node=any_ok.copy()
   for j,(label,a,b,bs,n,rs) in enumerate(branches(mu,h)):
    r,t=[roots(L,P,W,a,b,bs,n,rs,g) for g in (256,1024)]
    refine=compare(r,t);i,e,k=t
    if L==16:old[j]=t
    else:
     keep=idx16[i]>=0
     refine=max(refine,compare(old[j],(idx16[i[keep]],e[keep],k[keep])))
    kr=wrap(P[i]*tw/L-k)
    rel=abs(bs*v(k,a,b)-rs*v(kr,n))
    # Re-evaluate the reverse spectra and group velocities at the mirrored momenta, keeping signs.
    rev_w=rs*w(-kr,n)+bs*w(-k,a,b)-W[i]+e*tw
    rev_p=wrap(-k-kr+tw*P[i]/L)
    assert abs(rev_w).max()<1.1e-10 and abs(rev_p).max()<1e-11
    assert abs((bs*v(-k,a,b)-rs*v(-kr,n))+(bs*v(k,a,b)-rs*v(kr,n))).max()<1e-10
    assert np.max(abs(np.exp(1j*W[i])-np.exp(1j*(bs*w(k,a,b)+rs*w(kr,n)))))<1.1e-10
    # Includes every designation of a receiver in the input triple. No postselection by phase fit.
    dr=rs*w(kr,n)[:,None]-omegas[i]
    movable=(rel>1e-7)&(vg[i]>1.e-7)
    clear=(abs(dr)>5*(np.sqrt(5)/16+tw/768+1e-5)).any(axis=1)
    good=movable&(e==0)&clear
    data[f'i{j}']=i.astype('uint16'); data[f'ell{j}']=e.astype('int8');data[f'K{j}']=wrap(k)
    mask=np.bincount(i,minlength=len(ids))>0
    any_ok|=mask
    if label=='node+':any_node|=mask
    rec.append(dict(setting=s,mu=mu,theta_pi=h,L=L,j=j,held=label,receiver_sign=rs,inputs=len(ids),has_root=mask.sum(),closed=(~mask).sum(),roots=len(i),winding=(e!=0).sum(),equal_velocity_in=(vg[i]<=1.e-7).sum(),equal_velocity_out=(rel<=1.e-7).sum(),distinct_velocities_zero_wind_any_resolved=good.sum(),refinement_error=refine,reverse_W_max=abs(rev_w).max(),reverse_P_max=abs(rev_p).max()))
   np.savez_compressed('roots/s%d_L%d.npz'%(s,L),**data)
   total.append([s,mu,h,L,len(ids),any_ok.sum(),(~any_ok).sum(),any_node.sum(),(~any_node).sum()])
   print(total[-1],flush=True)
 df=pd.DataFrame(rec);df.to_csv('census.csv',index=False);pd.DataFrame(total,columns='setting mu theta_pi L triples open_any closed_all open_node closed_node'.split()).to_csv('input_counts.csv',index=False)
 print(df[df.L==32].groupby('j')[['closed','has_root','roots','winding']].sum(),df.refinement_error.max())
if __name__=='__main__':run()
