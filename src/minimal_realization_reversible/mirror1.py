"""MIR-REVERSIBLE-MIRROR-001 (docs/ICP_MIR_REVERSIBLE_MIRROR_001_CONTRACT.md): where does the left/right asymmetry of
FORM-001's 15 late misses come from?
For each miss (FORM-001 Part L: valid, no late read-back, rules other than 250c):
  (a) exact reflection: every world of the case (AB, BA, with and without the late reader) is built as in FORM-001,
      reflected cell by cell (i -> N - 1 - i) and run under the mirror rule; the late read-back test is applied to the
      reflected runs. Reflection symmetry of the dynamics requires the same outcome (a miss): a check of the code.
  (b) design-built mirror: the case the design builds for the mirror situation: mirror rule, side -> -side, each
      species replaced by the catalogue species whose orbit is its mirror image, same d and Delta, tauX shifted by
      the change of phase, catalogue seeds placed by the usual leftmost-cell anchoring; late reader as FORM-001.
Usage: mirror1.py digest | smoke | run | verdicts
"""
import glob, hashlib, json, math, os, subprocess, sys, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
ROOT = Path(os.environ.get('IOTA_ROOT', Path(__file__).resolve().parents[2])); sys.path.insert(0, str(ROOT / 'src'))
import minimal_realization_reversible.order2 as O2
import minimal_realization_reversible.species1 as SPc
import minimal_realization_reversible.stress1 as S1
import minimal_realization_reversible.form1 as F1
from minimal_realization_reversible.vacuum_collide import table
from minimal_realization_reversible import collide2 as C2

TAG = 'mir-reversible-mirror-001-v0.1-frozen'
P_ = 'src/minimal_realization_reversible/'
OM = ROOT / 'output/minimal_realization'; OUT = OM / 'MIR-REVERSIBLE-MIRROR-001'; FOUT = OM / 'MIR-REVERSIBLE-FORM-001'
SEALED = ['docs/ICP_MIR_REVERSIBLE_MIRROR_001_CONTRACT.md', P_ + 'mirror1.py', P_ + 'form1.py', P_ + 'order2.py', P_ + 'order3.py',
          P_ + 'stress1.py', P_ + 'species1.py', P_ + 'inventory1.py', P_ + 'collide2.py', P_ + 'vacuum_collide.py',
          'output/minimal_realization/MIR-REVERSIBLE-SPECIES-001/results.json']
SEAL = ROOT / 'specs/icp_minimal_realization_reversible/mirror1_seal.json'
dig = lambda: {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in SEALED}
MIRLAB = {'26s': '82s', '82s': '26s', '58s': '114s', '114s': '58s', '147': '147', '201': '201', '22s': '22s'}


def mirror_w(w): return sum(((w >> (4 * l + 2 * c + r)) & 1) << (4 * r + 2 * c + l) for l in (0, 1) for c in (0, 1) for r in (0, 1))


def rules():
    import minimal_realization_reversible.order3 as O3
    return {lab: (w, sp) for lab, w, sp, _ in O3.load_cases()}


def misses():
    out = []
    for f in sorted(glob.glob(str(FOUT / 'L' / '*.json'))):
        j = json.loads(Path(f).read_text())
        if j['lab'] == '250c': continue
        out += [(j['lab'], x) for x in j['rows'] if x['valid'] and not x['readback_any']]
    return out


def late_worlds(R, x, by, g):
    """FORM-001 Part L worlds for one reader g: dict name -> object list, plus k and readout times."""
    X, al, be = by[x['X']], by[x['al']], by[x['be']]; tau, d, De, side = x['tauX'], x['d'], x['Delta'], x['side']
    x0 = O2.X0; sh = int(X['v'] * De); tg = (X, tau, x0)
    slot = lambda o, k: (o, o['phase'] + k * De, x0 - side * d + k * sh)
    k = math.ceil((6400 + De) / De); TL = [k * De + r for r in O2.RT]
    W = {'AB': [tg, slot(al, 0), slot(be, 1)], 'BA': [tg, slot(be, 0), slot(al, 1)]}
    return W, {nm: v + [slot(g, k)] for nm, v in W.items()}, k, TL, (g, k * De, x0 - side * d + k * sh)


def readback(R, W, Wg, TL, gobj, reflect=None, Rrun=None):
    """FORM-001's late read-back test for one reader; with reflect=N the worlds are reflected and run under Rrun."""
    Rr = Rrun or R
    def build(objs):
        p, c = O2.world(R, objs)
        return (p[::-1].copy(), c[::-1].copy()) if reflect else (p, c)
    res = {}
    for nm in ('AB', 'BA'):
        p, c = build(Wg[nm]); t = 0; mv = []; fin = None
        for T in TL:
            p, c = O2.run(Rr, p, c, T - t); t = T; mv.append(O2.readout(Rr, p, c, T)[0])
            if fin is None: fin = (p.copy(), c.copy())
        pb, cb = O2.run(Rr, *build(W[nm]), TL[0])
        g, tg, xg = gobj; dp, dc, off = R.dev(g, g['phase'] + tg, TL[0]); a = xg + off
        if reflect:
            n = len(pb); dp, dc = dp[::-1], dc[::-1]; a = n - (a + len(dp))
        pb, cb = pb.copy(), cb.copy(); pb[a:a + len(dp)] ^= dp; cb[a:a + len(dc)] ^= dc
        res[nm] = (mv, not (np.array_equal(pb, fin[0]) and np.array_equal(cb, fin[1])))
    touched = res['AB'][1] and res['BA'][1]
    return bool(touched), bool(touched and all(a != b for a, b in zip(res['AB'][0], res['BA'][0])))


def mirror_species(R, Rm, o):
    """The catalogue species of Rm whose orbit is the mirror image of species o of R (None if absent)."""
    dp, dc, _ = R.dev(o, o['phase'], o['phase'])
    pat = (tuple(dp[::-1].tolist()), tuple(dc[::-1].tolist()))
    r = SPc.orbit_of(Rm.tab, pat, o['phase'])
    if r is None: return None
    i = SPc.sid(r[2]); return next((q for q in Rm.sp if q['id'] == i), None)


def job(a):
    lab, cases = a
    S1.set_engine(F1.NBIG, F1.X0BIG); RU = rules()
    w, sp = RU[lab]; mlab = MIRLAB[lab]; wm, spm = RU[mlab]; assert mirror_w(w) == wm
    R = O2.Rule(w, sp); Rm = O2.Rule(wm, spm); by = {o['id']: o for o in R.sp}; out = []; t0 = time.time()
    for x in cases:
        row = {k: x[k] for k in ('X', 'al', 'be', 'tauX', 'd', 'Delta', 'side')}; row['lab'] = lab
        readers = sorted([o for o in R.sp if o['v'] * x['side'] > 0], key=lambda o: o['id'])
        try:
            # (a) exact reflection of every FORM-001 world, run under the mirror rule
            ra = []
            for g in readers:
                W, Wg, k, TL, gobj = late_worlds(R, x, by, g)
                ra.append(readback(R, W, Wg, TL, gobj, reflect=True, Rrun=Rm))
            row['a_touched'] = [t for t, _ in ra]; row['a_readback_any'] = any(b for _, b in ra)
            # (b) design-built mirror case
            mp = {i: mirror_species(R, Rm, by[i]) for i in (x['X'], x['al'], x['be'])}
            if any(v is None for v in mp.values()): row['b_status'] = 'no mirror species in catalogue'
            else:
                Xm = mp[x['X']]; taum = Xm['phase'] + (x['tauX'] - by[x['X']]['phase'])
                xm = dict(X=Xm['id'], al=mp[x['al']]['id'], be=mp[x['be']]['id'], tauX=taum, d=x['d'], Delta=x['Delta'], side=-x['side'])
                bym = {o['id']: o for o in Rm.sp}
                rd = sorted([o for o in Rm.sp if o['v'] * xm['side'] > 0], key=lambda o: o['id'])
                y = F1.l_one(Rm, xm, bym, rd); row.update(b_status='run', b_case=xm, b_readback_any=y['readback_any'], b_R=y['R'])
            row['valid'] = True
        except ValueError as e:
            row.update(valid=False, err=str(e))
        out.append(row)
    return dict(lab=lab, rows=out, secs=time.time() - t0)


def jobs():
    by = {}
    for lab, x in misses(): by.setdefault(lab, []).append(x)
    return sorted(by.items())


def verdicts():
    rows = [x for f in glob.glob(str(OUT / 'jobs' / '*.json')) for x in json.loads(Path(f).read_text())['rows']]
    n = len(rows); a_miss = sum(x.get('valid') and not x['a_readback_any'] for x in rows)
    b_run = [x for x in rows if x.get('b_status') == 'run']; b_read = sum(x['b_readback_any'] for x in b_run)
    S = dict(n_misses=n, a_miss=a_miss, b_run=len(b_run), b_readback=b_read,
             b_not_run=[(x['lab'], x.get('b_status')) for x in rows if x.get('b_status') != 'run'])
    S['V_code'] = a_miss == n
    S['H_P'] = ('supported' if b_read >= 12 else 'not_supported') if S['V_code'] and n == 15 else 'invalid'
    (OUT / 'RESULT.json').write_text(json.dumps(dict(summary=S, rows=rows), indent=1, default=str) + '\n')
    print(json.dumps(S, indent=1, default=str))


def main():
    a = sys.argv[1:]
    if a == ['digest']: print(json.dumps(dig(), indent=1, sort_keys=True)); return
    if a == ['smoke']:
        J = jobs(); print('miss cases by rule', {lab: len(cs) for lab, cs in J}, 'total', sum(len(cs) for _, cs in J))
        t = time.time(); r = job((J[0][0], J[0][1][:1])); print('one case secs', round(time.time() - t, 1), 'valid', r['rows'][0].get('valid'),
                                                               'b_status', r['rows'][0].get('b_status')); return
    if a == ['verdicts']: verdicts(); return
    if a == ['run']:
        subprocess.run(['git', '-C', str(ROOT), 'rev-parse', TAG], check=True, capture_output=True)
        assert json.loads(SEAL.read_text()) == dig(), 'seal mismatch'
        CK = OUT / 'jobs'; CK.mkdir(parents=True, exist_ok=True); J = [j for j in jobs() if not (CK / f'{j[0]}.json').exists()]
        with ProcessPoolExecutor(4) as ex:
            for j, r in zip(J, ex.map(job, J)): (CK / f'{j[0]}.json').write_text(json.dumps(r, default=str)); print(j[0], 'done', round(r['secs'], 1), flush=True)
        return
    print(__doc__)


if __name__ == '__main__':
    main()
