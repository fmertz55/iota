"""MIR-REVERSIBLE-FORM-001 (docs/ICP_MIR_REVERSIBLE_FORM_001_CONTRACT.md).
Part F: formation, elasticity and order on fresh distance-4 neighbours of RCA54 (break2/order2 machinery unchanged).
Part G: contact between records and outgoing movers in the 58s/114s read-back cases (ring 65536, readouts to +6400).
Part L: a late reader (slot k >= (6400 + Delta)/Delta) on the 588 read-back cases and 100 RCA54 cases.
Usage: form1.py digest | feas | smoke | run [F G L] | verdicts
"""
import glob, hashlib, json, math, os, subprocess, sys, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
from itertools import combinations
from pathlib import Path
import numpy as np
ROOT = Path(os.environ.get('IOTA_ROOT', Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(ROOT / 'src'))
import minimal_realization_reversible.order2 as O2
import minimal_realization_reversible.break2 as B2
import minimal_realization_reversible.elastic2 as E2
import minimal_realization_reversible.stress1 as S1

TAG = 'mir-reversible-form-001-v0.1-frozen'
P_ = 'src/minimal_realization_reversible/'
OM = ROOT / 'output/minimal_realization'; OUT = OM / 'MIR-REVERSIBLE-FORM-001'; SOUT = OM / 'MIR-REVERSIBLE-STRESS-001'
SEALED = ['docs/ICP_MIR_REVERSIBLE_FORM_001_CONTRACT.md', P_ + 'form1.py'] + [P_ + f for f in (
    'stress1.py', 'stress1_verdicts.py', 'order2.py', 'order3.py', 'break2.py', 'break1.py', 'elastic2.py', 'species1.py',
    'inventory1.py', 'collide2.py', 'vacuum_collide.py')] + [
    'output/minimal_realization/MIR-REVERSIBLE-SPECIES-001/results.json',
    'output/minimal_realization/MIR-REVERSIBLE-ORDER-002/results.json',
    'output/minimal_realization/MIR-REVERSIBLE-STRESS-001/RESULT.json']
SEAL = ROOT / 'specs/icp_minimal_realization_reversible/form1_seal.json'
dig = lambda: {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in SEALED}
SEED = 20261216
NCASE = 100
RT5 = (1600, 2400, 3200, 4800, 6400)
NBIG, X0BIG = 65536, 32768
NEAR = 8                       # contact: a background cell within NEAR cells of a mover cluster, or the mover gone
WORKERS = int(os.environ.get('FORM_WORKERS', '4'))


def mirror(w): return sum(((w >> (4 * l + 2 * c + r)) & 1) << (4 * r + 2 * c + l) for l in (0, 1) for c in (0, 1) for r in (0, 1))
def comp(w): return sum(((w >> (7 - k)) & 1) << k for k in range(8))
def sym_class(w): return min({w, mirror(w), comp(w), mirror(comp(w))})


def fresh_rules():
    old = {sym_class(w) for w in B2.RULES}
    d4 = [250 ^ (1 << a) ^ (1 << b) ^ (1 << c) ^ (1 << d) for a, b, c, d in combinations(range(8), 4)]
    return [w for w in d4 if sym_class(w) not in old]


# ----------------------------------------------------------------------------- Part F

def f_job(a):
    w, side = a
    if w == 'rule':
        return dict(w=side, rule=True, D=S1.damage(side, np.random.default_rng([SEED, side])),
                    Q4=S1.nontrivial_Q(side, 4, np.random.default_rng([SEED, side, 4])))
    sp = B2.species(w); R = O2.Rule(w, sp); G, pairs = O2.grid(R, side); t0 = time.time()
    if not pairs or len(G) == 0: return dict(w=w, side=side, testable=False)
    by = {o['id']: o for o in R.sp}; rng = np.random.default_rng([SEED, w, side + 1]); rows = []
    for gi in sorted(rng.choice(len(G), size=min(NCASE, len(G)), replace=False)):
        X, pi, tau, d, De = G[gi]; al, be = pairs[pi]; Xo = by[X]
        x = O2.case(R, Xo, tau, al, be, d, De, side, slot_check=len(rows) < 10)
        row = dict(valid=x['valid'], slot_ok=x['slot_ok'])
        if x['valid']: row.update(touched=x['touched'], c=O2.classify(x))
        try:
            T = De + O2.RT[0]
            row['el2'] = E2.elastic(R, Xo, tau, al, d, side, T)
            p, c = O2.run(R, *O2.world(R, [(Xo, tau, O2.X0), (al, al['phase'], O2.X0 - side * d)]), T)
            mv, bg, _ = O2.readout(R, p, c, T)
            row['elsp'] = sorted(mv) == sorted([(X, 1 if Xo['v'] > 0 else -1), (al['id'], 1 if Fr(al['v']) > 0 else -1)])
        except ValueError: pass
        rows.append(row)
    return dict(w=w, side=side, testable=True, rows=rows, secs=time.time() - t0)


def f_jobs():
    J = [('rule', w) for w in fresh_rules() + [250]]
    return J + [(w, s) for w in fresh_rules() + [250] for s in (1, -1)]


# ----------------------------------------------------------------------------- Part G

def read_ext(R, p, c, t):
    """Mover clusters with extents and direction, and background cells (order2.readout's mover rule, WMOV 16)."""
    V = R.V; ph = t % R.pv; d = (p ^ V[ph]) | (c ^ V[ph + 1]); p = p.copy(); c = c.copy(); mv = []
    for a, b in O2.clusters(d):
        if b - a + 1 > O2.WMOV: continue
        r = O2.orbit_id(R, p, c, t, a, b)
        if r is None or r[1] == 0: continue
        mv.append((r[0], 1 if r[1] > 0 else -1, a, b)); p[a - 2:b + 3] = V[ph]; c[a - 2:b + 3] = V[ph + 1]
    bgc = np.flatnonzero((p ^ V[ph]) | (c ^ V[ph + 1]))
    return mv, bgc


def contact(mv, bgc, direction, prev_n):
    m = [q for q in mv if q[1] == direction]
    if len(m) < prev_n: return True, len(m)
    if not len(bgc): return False, len(m)
    near = any(np.min(np.abs(bgc - a)) <= NEAR or np.min(np.abs(bgc - b)) <= NEAR for _, _, a, b in m)
    return bool(near), len(m)


def g_one(R, x, by):
    X, al, be = by[x['X']], by[x['al']], by[x['be']]; tau, d, De, side = x['tauX'], x['d'], x['Delta'], x['side']
    x0 = O2.X0; sh = int(X['v'] * De); tg = (X, tau, x0); rd = 1 if side == 1 else -1
    slot = lambda o, k: (o, o['phase'] + k * De, x0 - side * d + k * sh)
    out = {}
    for nm, objs in (('AB', [tg, slot(al, 0), slot(be, 1)]), ('BA', [tg, slot(be, 0), slot(al, 1)])):
        p, c = O2.world(R, objs); t = 0; nt = nr = None; rows = []
        for r in RT5:
            T = De + r; p, c = O2.run(R, p, c, T - t); t = T; mv, bgc = read_ext(R, p, c, T)
            ct, nt2 = contact(mv, bgc, -rd, nt if nt is not None else 0)
            cr, nr2 = contact(mv, bgc, rd, nr if nr is not None else 0)
            rows.append(dict(t_contact=ct, r_contact=cr, n_t=nt2, n_r=nr2, bg_cells=int(len(bgc))))
            nt, nr = nt2, nr2
        out[nm] = rows
    return out


def g_cases():
    import minimal_realization_reversible.order3 as O3
    S = {lab: (w, sp) for lab, w, sp, _ in O3.load_cases()}
    out = []
    for f in sorted(glob.glob(str(SOUT / 'big' / '*.json'))):
        j = json.loads(Path(f).read_text())
        if j['lab'] not in ('58s', '114s'): continue
        cs = [{k: x[k] for k in ('X', 'al', 'be', 'tauX', 'd', 'Delta', 'side')} for x in j['rows'] if x.get('valid')]
        if cs: out.append((j['lab'], S[j['lab']][0], S[j['lab']][1], cs, j['i0']))
    return out


def g_job(a):
    lab, w, sp, cases, i0 = a
    S1.set_engine(NBIG, X0BIG); R = O2.Rule(w, sp); by = {o['id']: o for o in R.sp}; rows = []; t0 = time.time()
    for x in cases:
        row = dict(x)
        try: row.update(valid=True, **g_one(R, x, by))
        except ValueError as e: row.update(valid=False, err=str(e))
        rows.append(row)
    return dict(lab=lab, i0=i0, rows=rows, secs=time.time() - t0)


# ----------------------------------------------------------------------------- Part L

def l_one(R, x, by, readers):
    X, al, be = by[x['X']], by[x['al']], by[x['be']]; tau, d, De, side = x['tauX'], x['d'], x['Delta'], x['side']
    x0 = O2.X0; sh = int(X['v'] * De); tg = (X, tau, x0)
    slot = lambda o, k: (o, o['phase'] + k * De, x0 - side * d + k * sh)
    k = math.ceil((6400 + De) / De); TL = [k * De + r for r in O2.RT]
    W = {'AB': [tg, slot(al, 0), slot(be, 1)], 'BA': [tg, slot(be, 0), slot(al, 1)]}
    base = {nm: O2.run(R, *O2.world(R, v), TL[0]) for nm, v in W.items()}; res = []
    for g in readers:
        r = {}
        for nm, v in W.items():
            p, c = O2.world(R, v + [slot(g, k)]); t = 0; mv = []; fin = None
            for T in TL:
                p, c = O2.run(R, p, c, T - t); t = T; mv.append(O2.readout(R, p, c, T)[0])
                if fin is None: fin = (p.copy(), c.copy())
            dp, dc, off = R.dev(g, g['phase'] + k * De, TL[0]); a = x0 - side * d + k * sh + off
            ps, cs = base[nm][0].copy(), base[nm][1].copy(); ps[a:a + len(dp)] ^= dp; cs[a:a + len(dc)] ^= dc
            r[nm] = (mv, not (np.array_equal(ps, fin[0]) and np.array_equal(cs, fin[1])))
        rb = bool(r['AB'][1] and r['BA'][1] and all(a != b for a, b in zip(r['AB'][0], r['BA'][0])))
        res.append(dict(g=g['id'], touched=bool(r['AB'][1] and r['BA'][1]), readback=rb))
        if rb: break                              # one late read-back suffices for the case (contract: any gamma)
    return dict(k=k, R=res, readback_any=any(q['readback'] for q in res))


def l_cases():
    import minimal_realization_reversible.order3 as O3
    S = {lab: (w, sp) for lab, w, sp, _ in O3.load_cases()}
    key = lambda lab, x: (lab, x['X'], x['al'], x['be'], x['tauX'], x['d'], x['Delta'], x['side'])
    keep = set()
    for f in glob.glob(str(OM / 'MIR-REVERSIBLE-ORDER-003/jobs/*.json')):
        r = json.loads(Path(f).read_text())
        for x in r['rows']:
            if r['lab'] == '250c' or (x.get('valid') and x['timing_ok'] and any(g['readback'] for g in x['R'])):
                if x.get('valid', True): keep.add(key(r['lab'], x))
    by = defaultdict(list)
    for f in sorted(glob.glob(str(OM / 'MIR-REVERSIBLE-ORDER-003/jobs/*.json'))):
        r = json.loads(Path(f).read_text())
        for x in r['rows']:
            if key(r['lab'], x) in keep: by[r['lab']].append({k: x[k] for k in ('X', 'al', 'be', 'tauX', 'd', 'Delta', 'side')})
    out = []
    for lab, cs in sorted(by.items()):
        for i in range(0, len(cs), 10): out.append((lab, S[lab][0], S[lab][1], cs[i:i + 10], i))
    return out


def l_job(a):
    lab, w, sp, cases, i0 = a
    S1.set_engine(NBIG, X0BIG); R = O2.Rule(w, sp); by = {o['id']: o for o in R.sp}; rows = []; t0 = time.time()
    for x in cases:
        readers = sorted([o for o in R.sp if o['v'] * x['side'] > 0], key=lambda o: o['id'])
        row = dict(x)
        try: row.update(valid=True, **l_one(R, x, by, readers))
        except ValueError as e: row.update(valid=False, err=str(e))
        rows.append(row)
    return dict(lab=lab, i0=i0, rows=rows, secs=time.time() - t0)


# ----------------------------------------------------------------------------- runner and verdicts

PARTS = {'F': (f_jobs, f_job, lambda j: f'{j[0]}_{j[1]}'),
         'G': (g_cases, g_job, lambda j: f'{j[0]}_{j[4]}'),
         'L': (l_cases, l_job, lambda j: f'{j[0]}_{j[4]}')}


def run_part(name):
    mk, fn, key = PARTS[name]; J = mk(); CK = OUT / name; CK.mkdir(parents=True, exist_ok=True)
    todo = [j for j in J if not (CK / f'{key(j)}.json').exists()]
    print(name, 'jobs', len(J), 'todo', len(todo), flush=True)
    with ProcessPoolExecutor(WORKERS) as ex:
        for j, r in zip(todo, ex.map(fn, todo)):
            (CK / f'{key(j)}.json').write_text(json.dumps(r, default=str)); print(name, key(j), 'done', round(r.get('secs', 0), 1), flush=True)


def verdicts():
    from scipy.stats import spearmanr
    import minimal_realization_reversible.stress1_verdicts as SV
    rng = np.random.default_rng(SEED); Rz = dict(contract='v0.1', validity={}, F={}, G={}, L={})
    # ---- Part F
    rules = {}; rows = defaultdict(list)
    for f in glob.glob(str(OUT / 'F' / '*.json')):
        j = json.loads(Path(f).read_text())
        if j.get('rule'): rules[j['w']] = j
        elif j.get('testable'): rows[j['w']].extend(j['rows'])
    ctl = [x for x in rows[250] if x['valid'] and all(x['touched'].values())]
    el250 = [x['el2'] for x in rows[250] if 'el2' in x]
    Rz['validity']['V_C'] = bool(ctl) and all(not x['c']['order_any'] and not x['c']['bg_ever'] for x in ctl) and np.mean(el250) >= 0.95
    per = {}
    for w, rr in rows.items():
        if w == 250: continue
        T = [x for x in rr if x['valid'] and all(x['touched'].values())]
        if not T: continue
        bgx = [x for x in T if x['c']['bg_ever']]
        per[w] = dict(e_sp=float(np.mean([x['elsp'] for x in rr if 'elsp' in x])), e=float(np.mean([x['el2'] for x in rr if 'el2' in x])),
                      F=float(np.mean([x['c']['bg_ever'] for x in T])), O=float(np.mean([x['c']['order'] for x in T])),
                      cbs=float(np.mean([x['c']['bg_only'] or x['c']['both'] for x in bgx])) if bgx else None,
                      D=rules[w]['D'], Q4=rules[w]['Q4'], n=len(T))
    C = SV.collapse(per); cl = sorted(C); col = lambda k: np.array([np.nan if C[c][k] is None else C[c][k] for c in cl], float)
    Rz['per_rule'] = {str(w): v for w, v in per.items()}; Rz['per_class'] = {str(c): v for c, v in C.items()}
    n = len(cl); Rz['validity']['V_n'] = n >= 8; Rz['F']['n_classes'] = n
    if n >= 3:
        esp, F, O, D, cb = col('e_sp'), col('F'), col('O'), col('D'), col('cbs')
        SV.NPERM = 100000; SV.NBOOT = 4000
        Rz['F']['rho_esp_F'], Rz['F']['p_esp_F'] = SV.perm_p(esp, F, rng)
        Rz['F']['partial_F_D'] = SV.partial_spearman(esp, F, D); Rz['F']['partial_F_D_CI'], _ = SV.boot_partial(esp, F, D, rng)
        m = F > 0; Rz['F']['n_forming'] = int(m.sum())
        Rz['F']['median_cbs'] = float(np.nanmedian(cb[m])) if m.any() else None
        if m.sum() >= 3:
            Rz['F']['rho_esp_cbs'] = float(spearmanr(esp[m], cb[m])[0]); bs = []
            for _ in range(4000):
                i = rng.integers(0, m.sum(), m.sum()); a, b = esp[m][i], cb[m][i]
                if a.std() > 0 and b.std() > 0: bs.append(spearmanr(a, b)[0])
            Rz['F']['rho_esp_cbs_CI'] = [float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))]
        Rz['F']['rho_esp_O'], Rz['F']['p_esp_O'] = SV.perm_p(esp, O, rng)
        Rz['F']['partial_O_D'] = SV.partial_spearman(esp, O, D); Rz['F']['partial_O_D_CI'], _ = SV.boot_partial(esp, O, D, rng)
    ok = Rz['validity']['V_C'] and Rz['validity']['V_n']; f = Rz['F']; v = lambda c: ('supported' if c else 'not_supported') if ok else 'inconclusive'
    if 'rho_esp_F' in f:
        f['H_F'] = v(f['rho_esp_F'] <= -0.5 and f['p_esp_F'] < 0.01)
        f['H_FD'] = v(f['partial_F_D'] < 0 and f['partial_F_D_CI'][1] < 0)
        f['H_R'] = v(f.get('median_cbs') is not None and f['median_cbs'] >= 0.5)
        f['H_C'] = v('rho_esp_cbs_CI' in f and f['rho_esp_cbs_CI'][0] <= 0 <= f['rho_esp_cbs_CI'][1])
        f['H_O'] = v(f['rho_esp_O'] <= -0.5 and f['p_esp_O'] < 0.01 and f['partial_O_D_CI'][1] < 0)
    # ---- Part G
    key = lambda lab, x: (lab, x['X'], x['al'], x['be'], x['tauX'], x['d'], x['Delta'], x['side'])
    big = {}
    for fpath in glob.glob(str(SOUT / 'big' / '*.json')):
        j = json.loads(Path(fpath).read_text())
        for x in j['rows']: big[key(j['lab'], x)] = x
    gro = {}
    for fpath in glob.glob(str(OUT / 'G' / '*.json')):
        j = json.loads(Path(fpath).read_text())
        for x in j['rows']: gro[key(j['lab'], x)] = x
    k588 = set()
    for fpath in glob.glob(str(OM / 'MIR-REVERSIBLE-ORDER-003/jobs/*.json')):
        r = json.loads(Path(fpath).read_text())
        for x in r['rows']:
            if x.get('valid') and x['timing_ok'] and any(g['readback'] for g in x['R']): k588.add(key(r['lab'], x))
    fail_t, fail_r, passing = [], [], []
    for k in k588:
        if k[0] not in ('58s', '114s'): continue
        x = big[k]; tdir = all(x['tdir']['16']); rt = SV.agg_time(x['rtime']['16'])
        rb = any(g['touched'] and all(g['diff']['16']) for g in x['R'])
        if tdir and rt == 'equal' and rb: passing.append(k)
        elif not tdir: fail_t.append((k, next(i for i, q in enumerate(x['tdir']['16']) if not q)))
        else: fail_r.append((k, next(i for i, q in enumerate(x['rtime']['16']) if q != 'equal')))
    def rate(items, side):
        vals = [any(gro[k][nm][i][side] for nm in ('AB', 'BA')) for k, i in items if k in gro and gro[k]['valid']]
        return (float(np.mean(vals)) if vals else None), len(vals)
    g = Rz['G']; g['n_fail_target'], g['n_fail_reader'], g['n_pass'] = len(fail_t), len(fail_r), len(passing)
    g['contact_fail_target'], _ = rate(fail_t, 't_contact'); g['contact_pass_target'], _ = rate([(k, 3) for k in passing], 't_contact')
    g['contact_fail_reader'], _ = rate(fail_r, 'r_contact'); g['contact_pass_reader'], _ = rate([(k, 3) for k in passing], 'r_contact')
    sup = lambda a, b: a is not None and b is not None and a >= 0.9 and b <= a - 0.4
    g['H_G'] = 'supported' if sup(g['contact_fail_target'], g['contact_pass_target']) else 'not_supported'
    g['H_G2'] = 'supported' if sup(g['contact_fail_reader'], g['contact_pass_reader']) else 'not_supported'
    # ---- Part L
    lro = defaultdict(list)
    for fpath in glob.glob(str(OUT / 'L' / '*.json')):
        j = json.loads(Path(fpath).read_text()); lro[j['lab']].extend(j['rows'])
    L = Rz['L']; ctl = [x for x in lro['250c'] if x['valid']]
    L['V_C'] = len(ctl) == 100 and not any(x['readback_any'] for x in ctl)
    cases = [x for lab, xs in lro.items() if lab != '250c' for x in xs if key(lab, x) in k588]
    L['n'] = len(cases); L['n_valid'] = sum(x['valid'] for x in cases)
    L['late_readback'] = sum(x['valid'] and x['readback_any'] for x in cases)
    L['fraction'] = L['late_readback'] / len(k588) if k588 else None
    L['by_rule'] = {lab: [sum(x['valid'] and x['readback_any'] for x in xs if key(lab, x) in k588), sum(key(lab, x) in k588 for x in xs)]
                    for lab, xs in lro.items() if lab != '250c'}
    L['H_L'] = ('supported' if L['fraction'] >= 0.8 else 'not_supported') if L['V_C'] else 'invalid'
    (OUT / 'RESULT.json').write_text(json.dumps(Rz, indent=1, default=str) + '\n')
    print(json.dumps(dict(validity=Rz['validity'], F={k: Rz['F'].get(k) for k in ('n_classes', 'H_F', 'H_FD', 'H_R', 'H_C', 'H_O')},
                          G={k: Rz['G'][k] for k in ('H_G', 'H_G2')}, L={k: Rz['L'][k] for k in ('V_C', 'H_L')}), indent=1, default=str))


def main():
    a = sys.argv[1:]
    if a == ['digest']: print(json.dumps(dig(), indent=1, sort_keys=True)); return
    if a == ['feas']:
        fr = fresh_rules(); print('fresh distance-4 rules', len(fr), 'classes', len({sym_class(w) for w in fr})); return
    if a == ['smoke']:
        t = time.time(); r = f_job((fresh_rules()[0], 1)); print('F one job secs', round(time.time() - t, 1), 'testable', r.get('testable'))
        jj = g_cases()[0]; t = time.time(); g_job((jj[0], jj[1], jj[2], jj[3][:1], jj[4])); print('G one case secs', round(time.time() - t, 1))
        jj = l_cases()[0]; t = time.time(); l_job((jj[0], jj[1], jj[2], jj[3][:1], jj[4])); print('L one case secs', round(time.time() - t, 1))
        print('job counts', {k: len(v[0]()) for k, v in PARTS.items()}); return
    if a[:1] == ['verdicts']: verdicts(); return
    if a[:1] == ['run']:
        subprocess.run(['git', '-C', str(ROOT), 'rev-parse', TAG], check=True, capture_output=True)
        assert json.loads(SEAL.read_text()) == dig(), 'seal mismatch'
        for p in (a[1:] or list(PARTS)): run_part(p)
        return
    print(__doc__)


if __name__ == '__main__':
    main()
