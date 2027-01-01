"""Post-run consistency checks specific to the archived results. No new selection."""
from pathlib import Path
import csv,json,math,hashlib
base=Path(__file__).resolve().parents[3]/'output/quantum_gold/ENERGY-001'
def csvread(path):
 with open(path) as f:return list(csv.DictReader(f))
def idx(v):
 return (int(v['setting']),int(v['N']),int(v['m']))
def near(x,y):
 assert math.isclose(float(x),float(y),rel_tol=1e-12,abs_tol=1e-14),(x,y)
manifest=csvread(base/'stage_a/manifest.csv')
ex={(*idx(p),k):p for p in manifest if p['role']=='development' for k in ('capture','release')}
assert len(ex)==24
scores={(*idx(v),v['arm']):v for v in csvread(base/'stage_b/scores.csv')}
read={(*idx(v),v['direction'], int(v['t'])):v for v in csvread(base/'stage_b/readouts.csv')}
assert scores.keys()==ex.keys() and len(read)==48
allq=[]
for f in (base/'stage_b/cases').glob('s*.json'):
 d=json.loads(f.read_text())
 key=(*idx(d),d['direction'])
 mm=ex.pop(key); r=scores[key]; arm=key[-1];s,N,m,_=key
 assert mm['role']==d['role']==r['role']=='development'
 near(sum(d['sector_norms']),d['initial_norm'])
 assert [a['t'] for a in d['reads']]==([182,192] if N==768 else [228,240])
 for i,x in enumerate(d['reads']):
  q=x['receiver'];b=x['three']
  near(sum(x[k] for k in ['node','edgeP','edgeM','pair_continuum','unresolved','wide_free']),1.)
  assert abs(x['norm']-1)<1e-10 and abs(x['C1']-d['initial'][1])<1e-10 and abs(x['Cmean']-d['initial'][2])<1e-10
  assert x['unresolved']<=.01
  z=read[(*key,x['t'])]
  near(z['receiver_target'],q['target']);near(z['three_mass'],b['mass']);near(z['accounted'],1.)
  if arm=='capture':
   prob=q['target'];near(q['plus_K']+q['minus_K'],prob)
   near(q['delta_recv'],q['single_clock']-float(mm['omega_ref']))
   near(q['delta_pair'],2*float(mm['omega_in'])-q['pair_clock'])
   shift=q['delta_recv'];prediction=float(mm['transfer'])
   assert prob>=.90*x['node'] and d['persistence']>=.9
   assert q['localized']>=.8*prob
  else:
   prob=b['mass'];assert prob<=x['window_three']
   near(b['reverse_change'],b['clocks'][1]-float(mm['omega_r']))
   shift=b['reverse_change'];prediction=float(mm['reverse_change'])
  near(r[['early','final'][i]],prob)
  near(prediction,r['prediction'])
  if i==1:near(shift,r['change'])
  assert abs(shift-prediction)<=float(mm['resolution']) and abs(shift)>5*float(mm['resolution'])
  assert prob<.001 and prob>10*float(r['leakage_floor'])
  allq.append((prob,f.name,x['t']))
 assert [r[k] for k in ['valid','signed','separation','resolved','threshold','arm_gate','replicated']]==['True']*4+['False']*3
assert len(allq)==48 and not ex
print('Independent check passed on 24 outcomes and 48 readouts. Maximum target weight',max(allq))
