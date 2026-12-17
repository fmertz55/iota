"""MIR-REVERSIBLE-ARROW-001: does the arrow of time live in the same rules that keep records of history? (M2)

Contract: docs/ICP_MIR_REVERSIBLE_ARROW_001_CONTRACT.md (v0.1). Arrow measure A = drift memory loss (A4), selected by
the outcome-free design pilots (output/minimal_realization/EXPLORE-ARROW-PILOT/NOTES.md). Starts, reader and classifier
are imported unchanged from arrow_pilot2.py / arrow_pilot.py; statistics unchanged from stress1_verdicts.py.

Usage: arrow1.py digest | smoke | run | verdicts
  digest   print the seal JSON (sha256 of every sealed file)
  smoke    controls only (no test rule): reproduce pilot 2's control values exactly, time the radius-2 control
  run      A for the 3 controls and every testable rule of the 100 test classes (24 radius-1, 103 radius-2 rules)
  verdicts apply the frozen rules and write RESULT.json
"""
import hashlib, json, os, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(os.environ.get('IOTA_ROOT', Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(ROOT / 'src')); sys.path.insert(0, str(ROOT / 'src/minimal_realization_reversible'))
import arrow_pilot as AP
import arrow_pilot2 as AP2

TAG = 'mir-reversible-arrow-001-v0.1-frozen'
P_ = 'src/minimal_realization_reversible/'
OM = ROOT / 'output/minimal_realization'; OUT = OM / 'MIR-REVERSIBLE-ARROW-001'
SEALED = ['docs/ICP_MIR_REVERSIBLE_ARROW_001_CONTRACT.md', P_ + 'arrow1.py', P_ + 'arrow_pilot.py', P_ + 'arrow_pilot2.py',
          P_ + 'stress1_verdicts.py', P_ + 'fam2.py',
          'output/minimal_realization/MIR-REVERSIBLE-STRESS-001/RESULT.json',
          'output/minimal_realization/MIR-REVERSIBLE-FORM-002/RESULT.json',
          'output/minimal_realization/EXPLORE-ARROW-PILOT/pilot2_rules.json']
SEAL = ROOT / 'specs/icp_minimal_realization_reversible/arrow1_seal.json'
dig = lambda: {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in SEALED}

SEED = 20261217                       # permutations and bootstrap
STAB = 0.05                           # V_stab: max |A_setA - A_setB|
TOL = 1e-9                            # V_rep: pilot 2 reproduction (allows last-bit float differences across machines)


# ----------------------------------------------------------------------------- engine (radius r; r = 1 is AP.step)

def table(w, r): return np.array([(w >> k) & 1 for k in range(2 ** (2 * r + 1))], np.uint8)


def step_r(tab, r, p, c):
    if r == 1: return AP.step(tab, p, c)
    idx = np.zeros(c.shape, np.int64)
    for j in range(-r, r + 1):
        idx = (idx << 1) | np.roll(c, -j, -1)
    return c, tab[idx] ^ p


def measure(w, r, sset, S):
    """AP2.measure2 generalized to radius r (identical arithmetic at r = 1)."""
    tab = table(w, r); t0 = time.time(); (pr, cr), (pl, cl) = S; m = {}
    for t in range(AP.TFIN + 1):
        if t in AP.TIMES:
            kr, kl = AP2.codes_all(pr, cr, AP.W), AP2.codes_all(pl, cl, AP.W); m[t] = AP2.memory_all(kr, kl)
        if t == AP.TFIN: break
        pr, cr = step_r(tab, r, pr, cr); pl, cl = step_r(tab, r, pl, cl)
    out = dict(m={str(k): float(v) for k, v in m.items()}, A=1 - m[AP.TFIN] / m[0])
    if sset == 0: out['null99'] = AP2.null_band_all(kr, kl, np.random.default_rng([AP.SEED, 21, w]))
    out['sec'] = time.time() - t0
    return out


# ----------------------------------------------------------------------------- rule sets

def fam2():
    import fam2 as F2
    return F2


def controls():
    return [(250, 1, 'RCA54'), (5, 1, 'RCA201'), (fam2().BASE, 2, 'RCA54@r2')]


def test_rules():
    s = json.load(open(OM / 'MIR-REVERSIBLE-STRESS-001/RESULT.json'))
    f = json.load(open(OM / 'MIR-REVERSIBLE-FORM-002/RESULT.json'))
    return [(int(w), 1) for w in sorted(s['per_rule'], key=int)] + [(int(w), 2) for w in sorted(f['per_rule'], key=int)]


def starts():
    return {s: (AP2.drift_starts('R', s), AP2.drift_starts('L', s)) for s in (0, 1)}


def one(w, r, label, S):
    return dict(w=w, r=r, label=label, setA=measure(w, r, 0, S[0]), setB=measure(w, r, 1, S[1]))


# ----------------------------------------------------------------------------- modes

def smoke():
    S = starts(); p2 = json.load(open(OM / 'EXPLORE-ARROW-PILOT/pilot2_rules.json')); ok = True
    for w, r, lab in controls():
        x = one(w, r, lab, S)
        if r == 1:
            for s in ('setA', 'setB'):
                same = abs(x[s]['A'] - p2[str(w)][s]['A4']) <= TOL and all(abs(x[s]['m'][t] - p2[str(w)][s]['m'][t]) <= TOL for t in x[s]['m'])
                ok &= same; print(f'{lab} {s}: A {x[s]["A"]:.6f} pilot {p2[str(w)][s]["A4"]:.6f} exact {same}')
        print(f'{lab}: A {x["setA"]["A"]:.4f}/{x["setB"]["A"]:.4f} m256 {x["setA"]["m"]["256"]:.4f} '
              f'null99 {x["setA"]["null99"]:.4f} ({x["setA"]["sec"] + x["setB"]["sec"]:.1f} s)')
    n = len(test_rules()); print(f'test rules to run: {n}; reproduction within 1e-9: {ok}')


def run():
    OUT.mkdir(parents=True, exist_ok=True); path = OUT / 'rules.json'
    res = json.loads(path.read_text()) if path.exists() else {}
    S = starts(); jobs = [(w, r, lab) for w, r, lab in controls()] + [(w, r, 'test') for w, r in test_rules()]
    for i, (w, r, lab) in enumerate(jobs):
        k = f'{r}:{w}'
        if k in res: continue
        res[k] = one(w, r, lab, S); path.write_text(json.dumps(res))
        print(f'{i + 1}/{len(jobs)} r{r} {w} {lab}: A {res[k]["setA"]["A"]:.4f}/{res[k]["setB"]["A"]:.4f}', flush=True)


def verdicts():
    import stress1_verdicts as SV                      # frozen ranks, perm_p, partial_spearman, boot_partial
    rng = np.random.default_rng(SEED)
    res = json.loads((OUT / 'rules.json').read_text())
    s = json.load(open(OM / 'MIR-REVERSIBLE-STRESS-001/RESULT.json')); f = json.load(open(OM / 'MIR-REVERSIBLE-FORM-002/RESULT.json'))
    p2 = json.load(open(OM / 'EXPLORE-ARROW-PILOT/pilot2_rules.json')); F2 = fam2()
    Rz = dict(contract='v0.1', validity={}, tests={}, verdicts={})

    # validity
    ctl = {v['label']: v for v in res.values() if v['label'] != 'test'}
    Rz['validity']['V_rep'] = all(abs(ctl[l][s_]['A'] - p2[str(w)][s_]['A4']) <= TOL for w, l in ((250, 'RCA54'), (5, 'RCA201')) for s_ in ('setA', 'setB'))
    Rz['tests']['controls'] = {l: dict(A=v['setA']['A'], m256=v['setA']['m']['256'], null99=v['setA']['null99']) for l, v in ctl.items()}
    Rz['validity']['V_ctrl'] = all(v['setA']['m']['256'] > v['setA']['null99'] for v in ctl.values())     # H_A0
    diffs = [abs(v['setA']['A'] - v['setB']['A']) for v in res.values()]
    Rz['tests']['max_setA_setB'] = float(max(diffs)); Rz['validity']['V_stab'] = max(diffs) <= STAB
    Rz['validity']['V_fin'] = all(np.isfinite(v[s_]['A']) for v in res.values() for s_ in ('setA', 'setB'))

    def classes(per_rule, per_class, r, symc):
        g = {}
        for w in per_rule: g.setdefault(symc(int(w)), []).append(res[f'{r}:{w}']['setA']['A'])
        assert set(map(str, g)) == set(per_class), 'class sets differ'
        return {c: dict(A=float(np.mean(a)), O=per_class[str(c)]['O'], D=per_class[str(c)]['D'],
                        e_sp=per_class[str(c)]['e_sp'], members=len(a)) for c, a in g.items()}
    try:
        C1 = classes(s['per_rule'], s['per_class'], 1, SV.sym_class); C2 = classes(f['per_rule'], f['per_class'], 2, F2.sym_class)
        Rz['validity']['V_cls'] = len(C1) == 15 and len(C2) == 85
    except AssertionError:
        Rz['validity']['V_cls'] = False; C1 = C2 = {}
    Rz['per_class'] = {'r1': {str(k): v for k, v in C1.items()}, 'r2': {str(k): v for k, v in C2.items()}}
    valid = all(Rz['validity'].values())

    col = lambda C, k: np.array([C[c][k] for c in sorted(C)], float)
    if C2:
        O2, A2, D2, E2 = (col(C2, k) for k in ('O', 'A', 'D', 'e_sp'))
        r_oa, p_oa = SV.perm_p(O2, A2, rng)
        O1, A1 = col(C1, 'O'), col(C1, 'A'); r1_oa = float(np.corrcoef(SV.ranks(O1), SV.ranks(A1))[0, 1])
        pr = SV.partial_spearman(O2, A2, D2); ci, nb = SV.boot_partial(O2, A2, D2, rng)
        r_ea, p_ea = SV.perm_p(E2, A2, rng)
        Rz['tests'].update(H_A1=dict(rho_r2=r_oa, p_r2=p_oa, rho_r1=r1_oa), H_A2=dict(partial=pr, ci95=ci, nboot=nb),
                           H_A3=dict(rho=r_ea, p=p_ea))
        allC = list(C1.values()) + list(C2.values())
        Ao, Oo, Do = (np.array([x[k] for x in allC]) for k in ('A', 'O', 'D'))
        Rz['tests']['descriptive'] = dict(
            rho_AD_r2=float(np.corrcoef(SV.ranks(A2), SV.ranks(D2))[0, 1]),
            rho_OD_r2=float(np.corrcoef(SV.ranks(O2), SV.ranks(D2))[0, 1]),
            partial_r1=SV.partial_spearman(O1, A1, col(C1, 'D')),
            rho_e_A_r1=float(np.corrcoef(SV.ranks(col(C1, 'e_sp')), SV.ranks(A1))[0, 1]),
            rho_OA_pooled=float(np.corrcoef(SV.ranks(Oo), SV.ranks(Ao))[0, 1]),
            partial_pooled=SV.partial_spearman(Oo, Ao, Do))
        h1 = r_oa > 0 and p_oa < 0.01 and r1_oa > 0
        h2 = pr > 0 and ci[0] > 0
        h3 = r_ea < 0 and p_ea < 0.01
        V = Rz['verdicts']
        if not valid:
            V.update(H_A1='inconclusive (validity failed)', H_A2='inconclusive (validity failed)', H_A3='inconclusive (validity failed)',
                     link='inconclusive')
        else:
            V.update(H_A1='supported' if h1 else 'not supported', H_A2='supported' if h2 else 'not supported',
                     H_A3='supported' if h3 else 'not supported',
                     link='supported (M2 link stands)' if h1 and h2 else 'refuted (record in ICP_BRIDGE_STATEMENTS.md Section 4)')
    (OUT / 'RESULT.json').write_text(json.dumps(Rz, indent=1, default=float))
    print(json.dumps({k: Rz[k] for k in ('validity', 'verdicts')}, indent=1, default=float))
    print(json.dumps(Rz['tests'], indent=1, default=float))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'smoke'
    if mode == 'digest': print(json.dumps(dict(tag=TAG, files=dig()), indent=1))
    elif mode == 'smoke': smoke()
    elif mode == 'run': run()
    elif mode == 'verdicts': verdicts()
    else: sys.exit(__doc__)
