"""MIR-REVERSIBLE-STRESS-001 verdicts: applies the frozen rules of docs/ICP_MIR_REVERSIBLE_STRESS_001_CONTRACT.md
(v0.1) to the outputs of stress1.py and writes output/minimal_realization/MIR-REVERSIBLE-STRESS-001/RESULT.json.
T5 (independent reproduction), T6 (literature gate) and T7 (outside reader) are recorded separately."""
import glob, json, os, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr, mannwhitneyu
ROOT = Path(os.environ.get('IOTA_ROOT', Path(__file__).resolve().parents[2]))
OM = ROOT / 'output/minimal_realization'; OUT = Path(os.environ.get('STRESS_OUT', OM / 'MIR-REVERSIBLE-STRESS-001'))
SEED = 20261215; NPERM = 100000; NBOOT = 4000
ELIG = ['147', '201', '22s', '26s', '58s', '82s', '114s']


# ----------------------------------------------------------------------------- symmetry classes

def mirror(w): return sum(((w >> (4 * l + 2 * c + r)) & 1) << (4 * r + 2 * c + l) for l in (0, 1) for c in (0, 1) for r in (0, 1))
def comp(w): return sum(((w >> (7 - k)) & 1) << k for k in range(8))
def sym_class(w): return min({w, mirror(w), comp(w), mirror(comp(w))})


def collapse(vals):
    """vals: {rule: {field: value}} -> {class: {field: mean over member rules present}}."""
    g = defaultdict(list)
    for w, v in vals.items(): g[sym_class(w)].append(v)
    out = {}
    for c, vs in g.items():
        out[c] = {k: float(np.mean([v[k] for v in vs if v.get(k) is not None])) if any(v.get(k) is not None for v in vs) else None
                  for k in vs[0]}
        out[c]['members'] = len(vs)
    return out


# ----------------------------------------------------------------------------- statistics

def ranks(x):
    from scipy.stats import rankdata
    return rankdata(x)


def perm_p(x, y, rng):
    rx, ry = ranks(x), ranks(y); rx = (rx - rx.mean()) / rx.std(); obs = float(np.mean(rx * (ry - ry.mean()) / ry.std()))
    P = np.array([rng.permutation(ry) for _ in range(NPERM)]); P = (P - P.mean(1, keepdims=True)) / P.std(1, keepdims=True)
    null = (P * rx).mean(1)
    return obs, float((np.sum(np.abs(null) >= abs(obs) - 1e-12) + 1) / (NPERM + 1))


def partial_spearman(x, y, z):
    rx, ry, rz = ranks(x), ranks(y), ranks(z); A = np.column_stack([np.ones_like(rz), rz])
    ex = rx - A @ np.linalg.lstsq(A, rx, rcond=None)[0]; ey = ry - A @ np.linalg.lstsq(A, ry, rcond=None)[0]
    if ex.std() == 0 or ey.std() == 0: return np.nan
    return float(np.corrcoef(ex, ey)[0, 1])


def boot_partial(x, y, z, rng):
    x, y, z = map(np.asarray, (x, y, z)); n = len(x); v = []
    for _ in range(NBOOT):
        i = rng.integers(0, n, n); r = partial_spearman(x[i], y[i], z[i])
        if not np.isnan(r): v.append(r)
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))], len(v)


def agg_time(states):
    if 'unassessable' in states: return 'unassessable'
    return 'equal' if all(s == 'equal' for s in states) else 'differ'


# ----------------------------------------------------------------------------- loading

def load(part):
    return [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(OUT / part / '*.json')))]


def main():
    rng = np.random.default_rng(SEED); R = dict(contract='v0.1', validity={}, tests={}, verdicts={})
    stored = {int(w): v for w, v in json.load(open(OM / 'MIR-REVERSIBLE-BREAK-002/results.json'))['summary']['table'].items()}
    rule = {r['w']: r for r in load('rule')}
    brk = load('break'); order = load('order'); big = load('big')

    # ---------------- validity
    V = R['validity']
    V['V_re_break'] = all(j['V_re'] for j in brk if j.get('testable'))
    orows = defaultdict(list)
    for j in order: orows[j['lab']].extend(j['rows'])
    V['V_re_order'] = all(x['V_re'] for rows in orows.values() for x in rows if x['valid'])
    V['V_Q'] = rule.get(250, {}).get('Q', {}).get('4', 0) >= 1
    brows = defaultdict(list)
    for j in brk:
        if j.get('testable'): brows[j['w']].extend(j['rows'])
    ctrl_rows = [x for x in brows[250] if x['valid']]
    V['V_C_T1'] = (all(not x['o']['order_any'] for x in ctrl_rows) and all(x['s'] is None or not x['s']['order_any'] for x in ctrl_rows)
                   and all(not x['o']['16']['order_any'] and (x['s'] is None or not x['s']['16']['order_any'])
                           for lab in ('250c', '5') for x in orows[lab] if x['valid']))
    V['valid_run'] = V['V_re_break'] and V['V_re_order']

    # ---------------- per-rule values (testable broken rules of BREAK-002)
    br = [w for w in stored if w != 250 and stored[w]['elastic'] is not None]
    per = {}
    for w in br:
        rows = [x for x in brows[w] if x['valid'] and x['tAB'] and x['tBA']]
        A = [x for x in rows if x.get('s') is not None and x['tABs']]
        bgever = [x for x in rows if x['o']['bg_ever']]
        el = [x['elsp'] for x in brows[w] if 'elsp' in x]
        per[w] = dict(e=stored[w]['elastic'], order=stored[w]['order'], bg=stored[w]['bg'],
                      O=np.mean([x['o']['order'] for x in A]) if A else None, S=np.mean([x['s']['order'] for x in A]) if A else None,
                      Obg=np.mean([x['o']['bg_only'] or x['o']['both'] for x in A]) if A else None,
                      Sbg=np.mean([x['s']['bg_only'] or x['s']['both'] for x in A]) if A else None,
                      D=rule[w]['D'] if w in rule else None, D_vac=rule[w]['D_vac'] if w in rule else None,
                      Q=rule[w]['Q']['4'] if w in rule else None, e_sp=float(np.mean(el)) if el else None,
                      cbs=np.mean([x['o']['bg_only'] or x['o']['both'] for x in bgever]) if bgever else None, nA=len(A))
    per = {w: {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in d.items()} for w, d in per.items()}
    C = collapse(per); cl = sorted(C)
    R['per_rule'] = {str(w): v for w, v in per.items()}; R['per_class'] = {str(c): v for c, v in C.items()}
    col = lambda k: np.array([C[c][k] for c in cl], float)
    e, o, b = col('e'), col('order'), col('bg')

    # ---------------- T2
    T2 = {}
    T2['n_classes'] = len(cl)
    T2['rho_order'], T2['perm_p_order'] = perm_p(e, o, rng)
    T2['rho_bg'], T2['perm_p_bg'] = perm_p(e, b, rng)
    T2['loo_max_p_order'] = max(float(spearmanr(np.delete(e, i), np.delete(o, i))[1]) for i in range(len(cl)))
    lo = e < 0.5
    T2['n_inelastic'] = int(lo.sum()); T2['rho_inelastic'] = float(spearmanr(e[lo], o[lo])[0]) if lo.sum() >= 3 else None
    T2['kill'] = T2['perm_p_order'] >= 0.01
    T2['narrow_split'] = T2['loo_max_p_order'] > 0.05 or T2['rho_inelastic'] is None or np.isnan(T2['rho_inelastic']) or T2['rho_inelastic'] > -0.3
    R['tests']['T2'] = T2

    # ---------------- T1
    T1 = dict(valid=V['V_C_T1'])
    ok = [c for c in cl if C[c]['O'] and C[c]['S'] is not None]
    T1['median_S_over_O'] = float(np.median([C[c]['S'] / C[c]['O'] for c in ok])) if ok else None
    okb = [c for c in cl if C[c]['Obg'] and C[c]['Sbg'] is not None]
    T1['median_Sbg_over_Obg'] = float(np.median([C[c]['Sbg'] / C[c]['Obg'] for c in okb])) if okb else None
    T1['K1_reframe'] = T1['median_S_over_O'] is not None and T1['median_S_over_O'] >= 0.8
    T1['K1bg_reframe'] = T1['median_Sbg_over_Obg'] is not None and T1['median_Sbg_over_Obg'] >= 0.8
    if T1['K1_reframe']: T1['history_rho'], T1['history_perm_p'] = perm_p(e, col('S'), rng)
    D = col('D')
    T1['partial_order_given_D'] = partial_spearman(e, o, D); T1['partial_order_CI'], _ = boot_partial(e, o, D, rng)
    T1['partial_bg_given_D'] = partial_spearman(e, b, D); T1['partial_bg_CI'], _ = boot_partial(e, b, D, rng)
    inc0 = lambda ci: ci[0] <= 0 <= ci[1]
    T1['K2_kill'] = T1['valid'] and inc0(T1['partial_order_CI']); T1['K2bg_kill'] = T1['valid'] and inc0(T1['partial_bg_CI'])
    # descriptive: sham in the shadow pairs
    T1['shadow_pairs'] = {}
    for lab in ELIG:
        A = [x for x in orows[lab] if x['valid'] and x['s'] is not None and x['tABs']]
        T1['shadow_pairs'][lab] = dict(n=len(A), O=float(np.mean([x['o']['16']['order'] for x in A])) if A else None,
                                       S=float(np.mean([x['s']['16']['order'] for x in A])) if A else None,
                                       O_bg_only=float(np.mean([x['o']['16']['bg_only'] for x in A])) if A else None,
                                       S_bg_only=float(np.mean([x['s']['16']['bg_only'] for x in A])) if A else None)
    R['tests']['T1'] = T1

    # ---------------- T3
    T3 = {}
    T3['rho_esp_bg'], T3['perm_p_esp_bg'] = perm_p(col('e_sp'), b, rng)
    T3['narrow_bg_half'] = T3['rho_esp_bg'] > -0.5 or T3['perm_p_esp_bg'] >= 0.01
    cb = col('cbs'); m = ~np.isnan(cb)
    T3['rho_e_cond_bg_share'] = float(spearmanr(e[m], cb[m])[0]) if m.sum() >= 3 else None
    T3['valid_Q'] = V['V_Q']; Q = col('Q'); pos, zero = o[Q > 0], o[Q == 0]
    T3['n_Q_pos'], T3['n_Q_zero'] = int((Q > 0).sum()), int((Q == 0).sum())
    T3['Q_test_run'] = bool(V['V_Q'] and T3['n_Q_pos'] >= 4 and T3['n_Q_zero'] >= 4)
    if T3['Q_test_run']:
        T3['p_Qpos_more_order'] = float(mannwhitneyu(pos, zero, alternative='greater').pvalue)
        T3['p_Qpos_less_order'] = float(mannwhitneyu(pos, zero, alternative='less').pvalue)
    T3['kill_integrability_framing'] = T3['Q_test_run'] and T3['p_Qpos_more_order'] < 0.05
    R['tests']['T3'] = T3

    # ---------------- T4
    T4 = {}
    cnt = {}; vvar = {}
    for wm in ('12', '16', '24', '32'):
        cnt[wm] = sum(x['o'][wm]['bg_only'] for lab in ELIG for x in orows[lab] if x['valid'] and x['tAB'] and x['tBA'])
        vvar[wm] = all(not x['o'][wm]['order_any'] and not x['o'][wm]['bg_ever'] for lab in ('250c', '5') for x in orows[lab] if x['valid'])
    T4['bg_only_counts'] = cnt; T4['variant_valid'] = vvar
    T4['kill_C3_C4'] = any(vvar[wm] and cnt[wm] < 0.5 * cnt['16'] for wm in ('24', '32'))
    # coarser background readouts, from stored ORDER-002 rows (descriptive)
    J = json.load(open(OM / 'MIR-REVERSIBLE-ORDER-002/results.json')); coarse = dict(presence=0, count=0)
    import minimal_realization_reversible.order2 as O2
    for j in J['jobs']:
        if j['lab'] not in ELIG: continue
        for x in j['rows'] or []:
            if not (x['valid'] and O2.classify(x)['touched']): continue
            mv_eq = all(a[0] == bb[0] for a, bb in zip(x['AB'], x['BA']))
            coarse['presence'] += mv_eq and all(bool(a[1]) != bool(bb[1]) for a, bb in zip(x['AB'], x['BA']))
            coarse['count'] += mv_eq and all(len(a[1]) != len(bb[1]) for a, bb in zip(x['AB'], x['BA']))
    T4['bg_only_coarser'] = coarse
    # ring and time: the 588 ORDER-003 cases
    key = lambda lab, x: (lab, x['X'], x['al'], x['be'], x['tauX'], x['d'], x['Delta'], x['side'])
    k588 = set()
    for f in glob.glob(str(OM / 'MIR-REVERSIBLE-ORDER-003/jobs/*.json')):
        r = json.loads(Path(f).read_text()); lab = r['lab']
        for x in r['rows']:
            if x.get('valid') and x['timing_ok'] and any(g['readback'] for g in x['R']): k588.add(key(lab, x))
    T4['n_588'] = len(k588)
    brow = {}
    for j in big:
        for x in j['rows']: brow[key(j['lab'], x)] = x
    def holds(x, wm, n):
        t = all(x['tdir'][wm][:n]) and agg_time(x['rtime'][wm][:n]) == 'equal'
        rb = any(g['touched'] and all(g['diff'][wm][:n]) for g in x['R'])
        return t and rb
    have = [k for k in k588 if k in brow and brow[k]['valid']]
    T4['n_588_rerun_valid'] = len(have)
    T4['lost_ext'] = sum(not holds(brow[k], '16', 5) for k in have) + (len(k588) - len(have))
    T4['lost_big_ring_orig_times'] = sum(not holds(brow[k], '16', 3) for k in have)
    T4['repro_diff_big_ring'] = sum(not brow[k]['repro'] for k in have)
    T4['lost_by_wm_orig_times'] = {wm: sum(not holds(brow[k], wm, 3) for k in have) for wm in ('12', '24', '32')}
    ctl = [x for (lab, *_), x in brow.items() if lab == '250c' and x['valid']]
    T4['big_V_C'] = all(all(x['tdir']['16']) and not any(g['touched'] and all(g['diff']['16']) for g in x['R']) for x in ctl) and len(ctl) == 100
    T4['narrow_C4'] = T4['big_V_C'] and T4['lost_ext'] > 0.2 * len(k588)
    R['tests']['T4'] = T4

    # ---------------- verdicts
    VD = R['verdicts']
    if not V['valid_run']:
        VD['all'] = 'INVALID RUN: reproduction of the stored parent results failed'
    else:
        c2_reasons = [r for r, f in (('T2 two-regime split', T2['narrow_split']), ('T1 K1: order not special (history)', T1['K1_reframe']),
                                     ('T1 K1: background records history', T1['K1bg_reframe']), ('T1 K2: background part is general chaos', T1['K2bg_kill']),
                                     ('T3 background half follows from elasticity definition', T3['narrow_bg_half']),
                                     ('T3 integrability framing killed (Q)', T3['kill_integrability_framing'])) if f]
        VD['C1'] = 'pending T5'
        VD['C2'] = 'KILLED' if (T2['kill'] or T1['K2_kill']) else ('NARROWED: ' + '; '.join(c2_reasons) if c2_reasons else 'STANDS')
        VD['C3'] = 'KILLED' if T4['kill_C3_C4'] else 'STANDS'
        VD['C4'] = 'KILLED' if T4['kill_C3_C4'] else ('NARROWED: persistence limit' if T4['narrow_C4'] else 'STANDS')
        VD['C2_kill_reasons'] = [r for r, f in (('T2 permutation p >= 0.01', T2['kill']), ('T1 K2 partial CI includes 0', T1['K2_kill'])) if f]
    (OUT / 'RESULT.json').write_text(json.dumps(R, indent=1, default=str) + '\n')
    print(json.dumps(dict(validity=V, verdicts=VD), indent=1, default=str))


if __name__ == '__main__':
    main()
