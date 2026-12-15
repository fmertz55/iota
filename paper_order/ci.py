"""Confidence intervals for the PRE paper from stored outputs (no new runs). 95%: Wilson for per-rule proportions;
percentile bootstrap (B = 4000, seed 1) over cases, over species triples (cluster), and over rules (Spearman rho)."""
import json, sys, glob, math
import numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, '/Users/douglasclark/iota/src')
import minimal_realization_reversible.order2 as O2
OM = '/Users/douglasclark/iota/output/minimal_realization/'; B = 4000; rng = np.random.default_rng(1)
def wilson(k, n, z=1.96):
    if n == 0: return (None, None)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 3), round(c + h, 3))
def boot_mean(x, groups=None):
    x = np.asarray(x, float)
    if groups is None: idx = rng.integers(0, len(x), (B, len(x))); m = x[idx].mean(1)
    else:
        g = np.asarray(groups); u = np.unique(g); s = np.array([x[g == k].sum() for k in u]); c = np.array([(g == k).sum() for k in u])
        idx = rng.integers(0, len(u), (B, len(u))); m = s[idx].sum(1) / c[idx].sum(1)
    return [float(v) for v in np.round(np.percentile(m, [2.5, 97.5]), 3)]
out = []
# ORDER-002: per-rule order / background / background-only, case-level Wilson and species-triple cluster bootstrap
J = json.load(open(OM + 'MIR-REVERSIBLE-ORDER-002/results.json'))
by = {}
for j in J['jobs']:
    for x in (j['rows'] or []):
        if x['valid'] and O2.classify(x)['touched']: by.setdefault(j['lab'], []).append(x)
out.append('## ORDER-002 (per rule; touched cases; 95% Wilson | species-triple cluster bootstrap)')
out.append('| rule | n | order | background | background-only |'); out.append('|---|---|---|---|---|')
for lab, xs in by.items():
    k = [O2.classify(x) for x in xs]; g = [(x['X'], x['al'], x['be']) for x in xs]; g = [hash(t) for t in g]
    o = [c['order'] for c in k]; b = [c['bg_only'] or c['both'] for c in k]; bo = [c['bg_only'] for c in k]; n = len(xs)
    f = lambda v: f"{np.mean(v):.3f} [{wilson(sum(v), n)[0]}, {wilson(sum(v), n)[1]}] cl{list(boot_mean(v, g))}"
    out.append(f"| {lab} | {n} | {f(o)} | {f(b)} | {f(bo)} |")
# BREAK-002: per-rule Wilson; Spearman rho bootstrap over rules
S = json.load(open(OM + 'MIR-REVERSIBLE-BREAK-002/results.json')); T = S['summary']['table']; jobs = S['jobs']
nel = {}
for r in jobs:
    if r.get('testable'): a = nel.setdefault(r['w'], [0, 0]); a[0] += r['elastic']; a[1] += r['n_el']
br = sorted(int(w) for w in T if int(w) != 250 and T[w]['elastic'] is not None)
e = np.array([T[str(w)]['elastic'] for w in br]); o = np.array([T[str(w)]['order'] for w in br]); b = np.array([T[str(w)]['bg'] for w in br])
def rho_ci(y):
    rs = []
    for _ in range(B):
        i = rng.integers(0, len(br), len(br)); r = spearmanr(e[i], y[i])[0]
        if not np.isnan(r): rs.append(r)
    return [float(v) for v in np.round(np.percentile(rs, [2.5, 97.5]), 2)]
out.append('\n## BREAK-002 (24 rules)')
out.append(f"rho(elasticity, order) = {spearmanr(e, o)[0]:.2f}, 95% CI (bootstrap over rules) {rho_ci(o)}")
out.append(f"rho(elasticity, background) = {spearmanr(e, b)[0]:.2f}, 95% CI {rho_ci(b)}")
out.append('| rule | elasticity [Wilson] | touched | order [Wilson] | background [Wilson] |'); out.append('|---|---|---|---|---|')
for w in [250] + br:
    t = T[str(w)]; n = t['touched']; ke, ne = nel[w]
    out.append(f"| {w} | {ke/ne:.2f} {list(wilson(ke, ne))} | {n} | {t['order']:.2f} {list(wilson(round(t['order']*n), n))} | {t['bg']:.2f} {list(wilson(round(t['bg']*n), n))} |")
# ORDER-003
rows = {}
for f in glob.glob(OM + 'MIR-REVERSIBLE-ORDER-003/jobs/*.json'):
    r = json.load(open(f)); rows.setdefault(r['lab'], []).extend(x for x in r['rows'] if x.get('valid'))
out.append('\n## ORDER-003 (Wilson)'); out.append('| rule | cases | timing_ok | read-back pairs / touched | timing_ok AND read-back |'); out.append('|---|---|---|---|---|')
for lab, xs in sorted(rows.items()):
    n = len(xs); t = sum(x['timing_ok'] for x in xs); rb = [g for x in xs for g in x['R']]; gt = sum(g['touched'] for g in rb); gr = sum(g['readback'] for g in rb)
    bo = sum(x['timing_ok'] and any(g['readback'] for g in x['R']) for x in xs)
    out.append(f"| {lab} | {n} | {t} {list(wilson(t, n))} | {gr}/{gt} {list(wilson(gr, gt))} | {bo} {list(wilson(bo, n))} |")
# REACH-001 / 002 (paired; same case order)
def reach_rows(d, key):
    R = {}
    for f in sorted(glob.glob(OM + d + '/jobs/*.json'), key=lambda f: (f.split('/')[-1].rsplit('_', 1)[0], int(f.rsplit('_', 1)[1][:-5]))):
        r = json.load(open(f)); R.setdefault(r['lab'], []).extend(x.get(key) if x.get('valid') else None for x in r['rows'])
    return R
s1 = reach_rows('MIR-REVERSIBLE-REACH-001', 'reach'); s2 = reach_rows('MIR-REVERSIBLE-REACH-002', 'fresh_reach')
out.append('\n## REACH-001/002 (case bootstrap; ratio paired by case)'); out.append('| rule | n | sequential reach | fresh reach | fresh/sequential |'); out.append('|---|---|---|---|---|')
for lab in sorted(s1):
    a = np.array(s1[lab], float); c = np.array(s2[lab], float); n = len(a); idx = rng.integers(0, n, (B, n))
    ratio = c[idx].mean(1) / np.maximum(a[idx].mean(1), 1e-9)
    rr = [float(v) for v in np.round(np.percentile(ratio, [2.5, 97.5]), 2)] if a.mean() > 0 else '-'
    out.append(f"| {lab} | {n} | {a.mean():.2f} {list(boot_mean(a))} | {c.mean():.2f} {list(boot_mean(c))} | {c.mean()/a.mean() if a.mean() else 0:.2f} {rr} |")
open('paper/CONFIDENCE_INTERVALS.md', 'w').write('# 95% confidence intervals for the PRE paper (from stored outputs; ci.py)\n\n' + '\n'.join(out) + '\n')
print('\n'.join(l for l in out if l.startswith('rho') or 'RCA' in l)[:600])
