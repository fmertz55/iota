"""Diagnostic after selection. Compare the predicted receiver with nearby free channels."""
import numpy as np, pandas as pd
from scipy.optimize import brentq
from census import w
df=pd.read_csv('manifest.csv')
rows=[]
for r in df.itertuples():
    n=np.sqrt(1-r.mu**2)
    total=2*r.omega_in+r.omega_ref
    # Nearest positive free threshold below K. Allow a nonzero split as a second example.
    for eps in (0.,r.sigma_k):
        def balance(q):
            return w(q,n)+w(q/2+eps,n)+w(q/2-eps,n)-total
        q=brentq(balance,0,r.K)
        dr=r.omega_r-w(q,n)
        assert abs(balance(q))<1e-10 and dr>0
        rows.append((r.setting,r.m,r.role,r.N,eps,r.K,q,q/2+eps,q/2-eps,-q,dr,dr/r.resolution,balance(q)))
z=pd.DataFrame(rows,columns='setting m role N split K q k1 k2 kr receiver_difference difference_R closure'.split())
z.to_csv('free_comparison.csv',index=False)
print(z.groupby(['N',z.split>0]).difference_R.agg(['min','max']))
print(z[(z.N==768)&(z.role=='development')].round(6).to_string(index=False))
