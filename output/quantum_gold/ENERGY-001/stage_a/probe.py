import qp002 as f, numpy as np
for mu,th in [(.65,.6),(.35,.3)]:
 N=80
 u,pairs=f.two_coherence(N,mu,th*np.pi)
 d=f.node_gap(pairs,N)
 i=np.array(pairs)
 c2=((-1)**((i//2+i%2)%2)).sum(axis=1)**2
 for m in [0,1,2,5,8,12,16,20,28,35,39,40]:
  k,b,t=f.k_block(N,u,pairs,m)
  print('mu,th,m',mu,th,m,'ref',round(f.law_clock(mu,th*np.pi,k),5),round(np.arccos((1-mu**2)/(1+mu**2)*np.cos(k)),5))
  for sec in [0,4]:
   co=t.conj().T@c2/np.sqrt(t.getnnz(axis=0)) if False else (t.conj().multiply(t).real.T@c2)
   ix=np.where(abs(co-sec)<1.e-5)[0]
   e,v=np.linalg.eig(b[np.ix_(ix,ix)])
   gaps=(t.conj().multiply(t).real.T@d)[ix]
   P=abs(v)**2
   far=(gaps> N/2-3)@P
   mean=gaps@P
   print(sec,[(round(-np.angle(e[j]).item(),6),round(mean[j].item(),4),'%.1e'%far[j]) for j in np.argsort(mean)[:4] if mean[j]<N/9])
