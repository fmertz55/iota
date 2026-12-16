"""MIR-REVERSIBLE-FORM-002 (docs/ICP_MIR_REVERSIBLE_FORM_002_CONTRACT.md): FORM-001 Part F replicated in a new rule
family: RCA54 embedded at radius 2 with 1 or 2 table bits flipped (fam2.py), radius-2 engine rad2.py (validated at r = 1
against break2.species, T5 and BREAK-002), exact background readout.
Usage: form2.py digest | smoke | run | verdicts
"""
import glob, hashlib, json, os, subprocess, sys, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
ROOT = Path(os.environ.get('IOTA_ROOT', Path(__file__).resolve().parents[2])); sys.path.insert(0, str(ROOT / 'src'))
import minimal_realization_reversible.rad2 as R2
import minimal_realization_reversible.fam2 as FAM

TAG = 'mir-reversible-form-002-v0.1-frozen'
P_ = 'src/minimal_realization_reversible/'
OUT = ROOT / 'output/minimal_realization/MIR-REVERSIBLE-FORM-002'
SEALED = ['docs/ICP_MIR_REVERSIBLE_FORM_002_CONTRACT.md', P_ + 'form2.py', P_ + 'rad2.py', P_ + 'fam2.py', P_ + 'stress1_verdicts.py']
SEAL = ROOT / 'specs/icp_minimal_realization_reversible/form2_seal.json'
dig = lambda: {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in SEALED}
SEED, R, NCASE = 20261216, 2, 100
WORKERS = int(os.environ.get('FORM_WORKERS', '4'))


def damage(w, rng, n=4096, T=512, seeds=32):
    tab = R2.table(w, R); out = []
    for _ in range(seeds):
        p = rng.integers(0, 2, n).astype(np.uint8); c = rng.integers(0, 2, n).astype(np.uint8)
        q, e = p.copy(), c.copy(); e[n // 2] ^= 1
        for _ in range(T): p, c = R2.step(tab, R, p, c); q, e = R2.step(tab, R, q, e)
        out.append(float(np.mean(c != e)))
    return float(np.mean(out))


def job(a):
    kind, w, side = a; t0 = time.time()
    if kind == 'rule': return dict(w=w, rule=True, D=damage(w, np.random.default_rng([SEED, w])), secs=time.time() - t0)
    sp = R2.species(w, R); Rr = R2.Rule(w, R, sp); G, pairs = R2.grid(Rr, side)
    if not pairs or len(G) == 0: return dict(w=w, side=side, testable=False, secs=time.time() - t0)
    by = {o['id']: o for o in Rr.sp}; rng = np.random.default_rng([SEED, w, side + 1]); rows = []
    for gi in sorted(rng.choice(len(G), size=min(NCASE, len(G)), replace=False)):
        X, pi, tau, d, De = G[gi]; al, be = pairs[pi]; Xo = by[X]
        x = R2.case(Rr, Xo, tau, al, be, d, De, side, slot_check=len(rows) < 10)
        row = dict(valid=x['valid'], slot_ok=x['slot_ok'])
        if x['valid']: row.update(touched=x['touched'], c=x['c'])
        try: row['elsp'], row['el2'] = R2.single(Rr, Xo, tau, al, d, side, De + R2.RT[0])
        except ValueError: pass
        rows.append(row)
    return dict(w=w, side=side, testable=True, rows=rows, secs=time.time() - t0)


def jobs():
    rules = FAM.family() + [FAM.BASE]
    return [('rule', w, 0) for w in rules] + [('case', w, s) for w in rules for s in (1, -1)]


def collapse(per):
    g = defaultdict(list)
    for w, v in per.items(): g[FAM.sym_class(w)].append(v)
    out = {}
    for c, vs in g.items():
        out[c] = {k: (float(np.mean([v[k] for v in vs if v.get(k) is not None])) if any(v.get(k) is not None for v in vs) else None) for k in vs[0]}
        out[c]['members'] = len(vs)
    return out


def verdicts():
    from scipy.stats import spearmanr
    import minimal_realization_reversible.stress1_verdicts as SV
    rng = np.random.default_rng(SEED); Rz = dict(contract='v0.1', validity={}, F={})
    rules = {}; rows = defaultdict(list)
    for f in glob.glob(str(OUT / 'jobs' / '*.json')):
        j = json.loads(Path(f).read_text())
        if j.get('rule'): rules[j['w']] = j
        elif j.get('testable'): rows[j['w']].extend(j['rows'])
    B = FAM.BASE; ctl = [x for x in rows[B] if x['valid'] and all(x['touched'].values())]; el = [x['el2'] for x in rows[B] if 'el2' in x]
    Rz['validity']['V_C'] = bool(ctl) and bool(el) and all(not x['c']['order_any'] and not x['c']['bg_ever'] for x in ctl) and float(np.mean(el)) >= 0.95
    Rz['validity']['V_slot'] = all(x['slot_ok'] for rr in rows.values() for x in rr if 'slot_ok' in x)
    per = {}
    for w, rr in rows.items():
        if w == B: continue
        T = [x for x in rr if x['valid'] and all(x['touched'].values())]
        if not T: continue
        bgx = [x for x in T if x['c']['bg_ever']]
        per[w] = dict(e_sp=float(np.mean([x['elsp'] for x in rr if 'elsp' in x])), e=float(np.mean([x['el2'] for x in rr if 'el2' in x])),
                      F=float(np.mean([x['c']['bg_ever'] for x in T])), O=float(np.mean([x['c']['order'] for x in T])),
                      cbs=float(np.mean([x['c']['bg_only'] or x['c']['both'] for x in bgx])) if bgx else None, D=rules[w]['D'], n=len(T))
    C = collapse(per); cl = sorted(C); col = lambda k: np.array([np.nan if C[c][k] is None else C[c][k] for c in cl], float)
    Rz['per_rule'] = {str(w): v for w, v in per.items()}; Rz['per_class'] = {str(c): v for c, v in C.items()}
    n = len(cl); Rz['validity']['V_n'] = n >= 8; f = Rz['F']; f['n_classes'] = n
    if n >= 3:
        esp, F, O, D, cb = col('e_sp'), col('F'), col('O'), col('D'), col('cbs')
        SV.NPERM = 100000; SV.NBOOT = 4000
        f['rho_esp_F'], f['p_esp_F'] = SV.perm_p(esp, F, rng)
        f['partial_F_D'] = SV.partial_spearman(esp, F, D); f['partial_F_D_CI'], _ = SV.boot_partial(esp, F, D, rng)
        m = F > 0; f['n_forming'] = int(m.sum()); f['median_cbs'] = float(np.nanmedian(cb[m])) if m.any() else None
        if m.sum() >= 3:
            f['rho_esp_cbs'] = float(spearmanr(esp[m], cb[m])[0]); bs = []
            for _ in range(4000):
                i = rng.integers(0, m.sum(), m.sum()); a, b = esp[m][i], cb[m][i]
                if a.std() > 0 and b.std() > 0: bs.append(spearmanr(a, b)[0])
            f['rho_esp_cbs_CI'] = [float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))]
        f['rho_esp_O'], f['p_esp_O'] = SV.perm_p(esp, O, rng)
        f['partial_O_D'] = SV.partial_spearman(esp, O, D); f['partial_O_D_CI'], _ = SV.boot_partial(esp, O, D, rng)
    ok = Rz['validity']['V_C'] and Rz['validity']['V_n'] and Rz['validity']['V_slot']
    v = lambda c: ('supported' if c else 'not_supported') if ok else 'inconclusive'
    if 'rho_esp_F' in f:
        f['H_F'] = v(f['rho_esp_F'] <= -0.5 and f['p_esp_F'] < 0.01)
        f['H_FD'] = v(f['partial_F_D'] < 0 and f['partial_F_D_CI'][1] < 0)
        f['H_R'] = v(f.get('median_cbs') is not None and f['median_cbs'] >= 0.5)
        f['H_C'] = v('rho_esp_cbs_CI' in f and f['rho_esp_cbs_CI'][0] <= 0 <= f['rho_esp_cbs_CI'][1])
        f['H_O'] = v(f['rho_esp_O'] <= -0.5 and f['p_esp_O'] < 0.01 and f['partial_O_D_CI'][1] < 0)
    (OUT / 'RESULT.json').write_text(json.dumps(Rz, indent=1, default=str) + '\n')
    print(json.dumps(dict(validity=Rz['validity'], F={k: f.get(k) for k in ('n_classes', 'H_F', 'H_FD', 'H_R', 'H_C', 'H_O')}), indent=1, default=str))


def main():
    a = sys.argv[1:]
    if a == ['digest']: print(json.dumps(dig(), indent=1, sort_keys=True)); return
    if a == ['smoke']:
        J = jobs(); t = time.time(); r = job(('case', FAM.family()[5], 1))
        print('one case job secs', round(time.time() - t, 1), 'testable', r.get('testable'), 'rows', len(r.get('rows', [])))
        t = time.time(); job(('rule', FAM.family()[5], 0)); print('one rule job secs', round(time.time() - t, 1), '| jobs', len(J)); return
    if a == ['verdicts']: verdicts(); return
    if a == ['run']:
        subprocess.run(['git', '-C', str(ROOT), 'rev-parse', TAG], check=True, capture_output=True)
        assert json.loads(SEAL.read_text()) == dig(), 'seal mismatch'
        CK = OUT / 'jobs'; CK.mkdir(parents=True, exist_ok=True); key = lambda j: f'{j[0]}_{j[1]}_{j[2]}'
        J = [j for j in jobs() if not (CK / f'{key(j)}.json').exists()]; print('jobs', len(jobs()), 'todo', len(J), flush=True)
        with ProcessPoolExecutor(WORKERS) as ex:
            for j, r in zip(J, ex.map(job, J)):
                (CK / f'{key(j)}.json').write_text(json.dumps(r, default=str)); print(key(j), 'done', round(r['secs'], 1), flush=True)
        return
    print(__doc__)


if __name__ == '__main__':
    main()
