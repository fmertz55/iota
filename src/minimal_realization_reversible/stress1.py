"""MIR-REVERSIBLE-STRESS-001: pre-registered attempts to kill the ORDER/BREAK/REACH paper's claims C1-C4.

Parts (each writes per-job checkpoints to output/minimal_realization/MIR-REVERSIBLE-STRESS-001/<part>/):
  rule   T3 Q_k (additive conserved quantities, k = 2, 3, 4) and T1 D_r (damage spreading) for every rule used.
  break  T1 sham world AB* and T3 elasticities (v2 and species-only) on exactly BREAK-002's cases.
  order  T1 sham and T4 mover-detector widths (WMOV 12, 16, 24, 32) on every valid touched ORDER-002 case in the
         7 shadow pairs and the two integrable controls (250c = RCA54, 5 = RCA201).
  big    T4 ring and time: ORDER-003's cases (823 background-only + 100 RCA54) on N = 65536 with readouts to +6400.
Then `verdicts` applies the frozen rules of docs/ICP_MIR_REVERSIBLE_STRESS_001_CONTRACT.md and writes RESULT.json.

The frozen engines (order2, order3, break2, elastic2, inventory1, species1, collide2, vacuum_collide) are imported
unchanged; only module globals WMOV, N and X0 of order2 are set per worker, as the contract states.
Usage: stress1.py digest | smoke | run [rule break order big] | verdicts
"""
import hashlib, json, math, os, subprocess, sys, time
os.environ.setdefault('OMP_NUM_THREADS', '1')
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
from pathlib import Path
import numpy as np
ROOT = Path(os.environ.get('IOTA_ROOT', Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(ROOT / 'src'))
import minimal_realization_reversible.order2 as O2
import minimal_realization_reversible.break2 as B2
import minimal_realization_reversible.elastic2 as E2
from minimal_realization_reversible.vacuum_collide import table, step

TAG = 'mir-reversible-stress-001-v0.1-frozen'
P_ = 'src/minimal_realization_reversible/'
OM = ROOT / 'output/minimal_realization'; OUT = OM / 'MIR-REVERSIBLE-STRESS-001'
SEALED = ['docs/ICP_MIR_REVERSIBLE_STRESS_001_CONTRACT.md', P_ + 'stress1.py'] + [P_ + f for f in (
    'order2.py', 'order3.py', 'break2.py', 'break1.py', 'elastic2.py', 'species1.py', 'inventory1.py', 'collide2.py',
    'vacuum_collide.py', 'shadow.py', 'shadow3.py', 'shadow4.py', 'shadow6.py', 'shadow7.py')] + [
    'output/minimal_realization/MIR-REVERSIBLE-SPECIES-001/results.json',
    'output/minimal_realization/MIR-REVERSIBLE-BREAK-002/results.json',
    'output/minimal_realization/MIR-REVERSIBLE-ORDER-002/results.json', P_ + 'stress1_verdicts.py',
    'output/minimal_realization/MIR-REVERSIBLE-ORDER-003/RESULT.md']
SEAL = ROOT / 'specs/icp_minimal_realization_reversible/stress1_seal.json'
dig = lambda: {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in SEALED}

SEED = 20261215
WMS = (12, 16, 24, 32)               # T4 mover-detector widths; 16 is the frozen value
RT5 = (1600, 2400, 3200, 4800, 6400)  # T4 big-ring readouts after the relevant event
NBIG, X0BIG = 65536, 32768
WORKERS = int(os.environ.get('STRESS_WORKERS', '4'))
CHUNK = 50
CONTROLS = ('250c', '5')


# ----------------------------------------------------------------------------- shared helpers

def set_engine(n=None, x0=None):
    if n: O2.N = n
    if x0: O2.X0 = x0


def read_multi(R, p, c, t, wms):
    out = {}
    for w in wms:
        O2.WMOV = w
        out[w] = O2.readout(R, p, c, t)
    O2.WMOV = 16
    return out


def touched_one(R, X, tauX, first, second, d, De, side, fin, T0):
    """The slot-2 reader interacted: world != {slot-1 world + free slot-2 reader} at T0 (order2.case's rule)."""
    sh = int(X['v'] * De); x0 = O2.X0
    ps, cs = O2.run(R, *O2.world(R, [(X, tauX, x0), (first, first['phase'], x0 - side * d)]), T0)
    dp, dc, off = R.dev(second, second['phase'] + De, T0); a = x0 - side * d + sh + off
    ps = ps.copy(); cs = cs.copy(); ps[a:a + len(dp)] ^= dp; cs[a:a + len(dc)] ^= dc
    P, C = fin
    return not (np.array_equal(ps, P) and np.array_equal(cs, C))


def worlds3(R, X, tauX, al, be, d, De, side, wms):
    """AB, BA and the sham AB* (slot 2 later by L). Readouts at (second event) + RT, at every width in wms."""
    L = O2.L_of(R, X); x0 = O2.X0; tg = (X, tauX, x0)
    s1 = lambda o: (o, o['phase'], x0 - side * d)
    s2 = lambda o, D: (o, o['phase'] + D, x0 - side * d + int(X['v'] * D))
    spec = {'AB': ([tg, s1(al), s2(be, De)], De, al, be), 'BA': ([tg, s1(be), s2(al, De)], De, be, al),
            'ABs': ([tg, s1(al), s2(be, De + L)], De + L, al, be)}
    out = {}
    for nm, (objs, D, f, s) in spec.items():
        try:
            p, c = O2.world(R, objs); t = 0; reads = []; fin = None
            for r in O2.RT:
                T = D + r; p, c = O2.run(R, p, c, T - t); t = T; reads.append(read_multi(R, p, c, T, wms))
                if fin is None: fin = (p.copy(), c.copy())
            out[nm] = dict(reads=reads, touched=touched_one(R, X, tauX, f, s, d, D, side, fin, D + O2.RT[0]))
        except ValueError:
            if nm != 'ABs': raise          # AB/BA failures make the case invalid, exactly as in order2.case
            out[nm] = None                 # a sham placement failure only removes the case from the sham comparison
    return out


def cls(A, B):
    """Persistent classes between two worlds' coarse readouts (order2.classify1 at every readout)."""
    per = [O2.classify1(a[:2], b[:2]) for a, b in zip(A, B)]
    o = {k: all(q[k] for q in per) for k in ('order', 'mov_only', 'bg_only', 'both', 'written', 'gate')}
    o['order_any'] = any(q['order'] for q in per); o['bg_ever'] = any(q['bg_any'] for q in per)
    return o


def norm(x): return json.loads(json.dumps(x, default=str))


# ----------------------------------------------------------------------------- part rule (T1 D_r, T3 Q_k)

def nontrivial_Q(w, k, rng):
    """Dimension of local densities on k-cell windows (both layers) with conserved ring sum, minus the trivial ones
    (constants and telescoping terms: 4^(k-1) dimensions). Constraints from random rings of 2k..2k+11 cells."""
    tab = table(w); rows = []
    for M in range(2 * k, 2 * k + 12):
        for _ in range(200):
            p = rng.integers(0, 2, M).astype(np.uint8); c = rng.integers(0, 2, M).astype(np.uint8)
            p2, c2 = step(tab, p, c)
            def counts(p, c):
                code = np.zeros(M, np.int64)
                for j in range(k):
                    code = code * 4 + 2 * np.roll(p, -j).astype(np.int64) + np.roll(c, -j)
                return np.bincount(code, minlength=4 ** k)
            rows.append(counts(p2, c2) - counts(p, c))
    rank = np.linalg.matrix_rank(np.array(rows, float))
    return int(4 ** k - rank - 4 ** (k - 1))


def damage(w, rng, vac=False, n=4096, T=512, seeds=32):
    tab = table(w); V = O2.C2.vac_seq(tab, 4); out = []
    for _ in range(seeds if not vac else 1):
        if vac: p = np.full(n, V[0], np.uint8); c = np.full(n, V[1], np.uint8)
        else: p = rng.integers(0, 2, n).astype(np.uint8); c = rng.integers(0, 2, n).astype(np.uint8)
        q, e = p.copy(), c.copy(); e[n // 2] ^= 1
        for _ in range(T): p, c = step(tab, p, c); q, e = step(tab, q, e)
        out.append(float(np.mean(c != e)))
    return float(np.mean(out))


def rule_job(w):
    rng = np.random.default_rng([SEED, w])
    return dict(w=w, Q={k: nontrivial_Q(w, k, rng) for k in (2, 3, 4)}, D=damage(w, rng), D_vac=damage(w, rng, vac=True))


def rule_list():
    S = species001()
    return sorted(set(B2.RULES) | {S[l]['wolfram'] for l in O2.ELIGIBLE} | {5})


# ----------------------------------------------------------------------------- part break (T1 sham, T3 elasticities)

def break_job(a):
    w, side, stored = a
    sp = B2.species(w); R = O2.Rule(w, sp); G, pairs = O2.grid(R, side)
    if not pairs or len(G) == 0: return dict(w=w, side=side, testable=False)
    by = {o['id']: o for o in R.sp}; rng = np.random.default_rng([20261119, w, side + 1]); rows = []; o2rows = []
    el2 = []; elsp = []; t0 = time.time()
    for gi in sorted(rng.choice(len(G), size=min(B2.N, len(G)), replace=False)):
        X, pi, tau, d, De = G[gi]; al, be = pairs[pi]; Xo = by[X]; row = dict(X=X, al=al['id'], be=be['id'], tau=tau, d=d, De=De)
        try:
            W = worlds3(R, Xo, tau, al, be, d, De, side, (16,))
            rd = {nm: [r[16] for r in W[nm]['reads']] for nm in W if W[nm]}
            row.update(valid=True, tAB=W['AB']['touched'], tBA=W['BA']['touched'], o=cls(rd['AB'], rd['BA']),
                       tABs=W['ABs']['touched'] if W['ABs'] else None, s=cls(rd['AB'], rd['ABs']) if W['ABs'] else None)
            o2rows.append(dict(AB=[r[:2] for r in rd['AB']], BA=[r[:2] for r in rd['BA']], touched=dict(AB=row['tAB'], BA=row['tBA']),
                               valid=True, slot_ok=True))
        except ValueError as e:
            row.update(valid=False, err=str(e)); o2rows.append(dict(valid=False, slot_ok=True, err=str(e)))
        try:                                   # single collision X + alpha, as BREAK-002
            T = De + O2.RT[0]
            el2.append(E2.elastic(R, Xo, tau, al, d, side, T))
            p, c = O2.run(R, *O2.world(R, [(Xo, tau, O2.X0), (al, al['phase'], O2.X0 - side * d)]), T)
            mv, bg, _ = O2.readout(R, p, c, T)
            elsp.append(sorted(mv) == sorted([(X, 1 if Xo['v'] > 0 else -1), (al['id'], 1 if Fr(al['v']) > 0 else -1)]))
            row.update(el2=el2[-1], elsp=elsp[-1], bg1=bool(bg))
        except ValueError: pass
        rows.append(row)
    s = O2.summary(o2rows)
    re = dict(touched=s['touched'], valid=s['valid'], order=s['bits_order'], bg=s['bits_bg'], mov=s['bits_mov'],
              bg_only=s['bits_bg_only'], n_el=len(el2), elastic=sum(el2))
    V_re = all(stored.get(k) == v for k, v in re.items())
    return dict(w=w, side=side, testable=True, V_re=V_re, re=re, rows=rows, secs=time.time() - t0)


def break_jobs():
    st = {(r['w'], r['side']): r for r in json.load(open(OM / 'MIR-REVERSIBLE-BREAK-002/results.json'))['jobs']}
    return [(w, s, st[(w, s)]) for w in B2.RULES for s in (1, -1) if st[(w, s)].get('testable')]


# ----------------------------------------------------------------------------- part order (T1 sham, T4 widths)

def species001():
    return {f"{r['wolfram']}{'s' if r['role'].endswith('silent') else ''}": r for r in
            json.load(open(OM / 'MIR-REVERSIBLE-SPECIES-001/results.json'))['rules']}


def order_cases():
    S = species001(); J = json.load(open(OM / 'MIR-REVERSIBLE-ORDER-002/results.json')); out = []
    for lab in list(O2.ELIGIBLE) + list(CONTROLS):
        w, sp = (O2.CONTROL, O2.control_species()) if lab == '250c' else (S[lab]['wolfram'], S[lab]['species'])
        cs = [dict(X=x['X'], al=x['al'], be=x['be'], tauX=x['tauX'], d=x['d'], Delta=x['Delta'], side=x['side'],
                   ref=[x['AB'], x['BA']]) for j in J['jobs'] if j['lab'] == lab for x in (j['rows'] or [])
              if x['valid'] and O2.classify(x)['touched']]
        for i in range(0, len(cs), CHUNK): out.append((lab, w, sp, cs[i:i + CHUNK], i))
    return out


def order_job(a):
    lab, w, sp, cases, i0 = a
    R = O2.Rule(w, sp); by = {o['id']: o for o in R.sp}; rows = []; t0 = time.time()
    for x in cases:
        row = {k: x[k] for k in ('X', 'al', 'be', 'tauX', 'd', 'Delta', 'side')}
        try:
            W = worlds3(R, by[x['X']], x['tauX'], by[x['al']], by[x['be']], x['d'], x['Delta'], x['side'], WMS)
            rd = lambda nm, wm: [r[wm] for r in W[nm]['reads']]
            row.update(valid=True, tAB=W['AB']['touched'], tBA=W['BA']['touched'],
                       V_re=norm([[list(r[:2]) for r in rd('AB', 16)], [list(r[:2]) for r in rd('BA', 16)]]) == norm(x['ref']),
                       o={wm: cls(rd('AB', wm), rd('BA', wm)) for wm in WMS},
                       tABs=W['ABs']['touched'] if W['ABs'] else None,
                       s={wm: cls(rd('AB', wm), rd('ABs', wm)) for wm in WMS} if W['ABs'] else None)
        except ValueError as e:
            row.update(valid=False, err=str(e))
        rows.append(row)
    return dict(lab=lab, i0=i0, rows=rows, secs=time.time() - t0)


# ----------------------------------------------------------------------------- part big (T4 ring and time)

def big_cases():
    import minimal_realization_reversible.order3 as O3
    out = []
    for lab, w, sp, cs in O3.load_cases():
        cs = [{k: x[k] for k in ('X', 'al', 'be', 'tauX', 'd', 'Delta', 'side')} | dict(ref=x['ref']) for x in cs]
        for i in range(0, len(cs), 10): out.append((lab, w, sp, cs[i:i + 10], i))
    return out


def readouts_at(R, objs, times, wms_at):
    p, c = O2.world(R, objs); t = 0; out = []; first = None
    for i, T in enumerate(times):
        p, c = O2.run(R, p, c, T - t); t = T; out.append(read_multi(R, p, c, T, wms_at(i)))
        if first is None: first = (p.copy(), c.copy())
    return out, first


def big_one(R, x, by, readers):
    X, al, be = by[x['X']], by[x['al']], by[x['be']]; tau, d, De, side = x['tauX'], x['d'], x['Delta'], x['side']
    x0 = O2.X0; sh = int(X['v'] * De); tg = (X, tau, x0)
    slot = lambda o, k: (o, o['phase'] + k * De, x0 - side * d + k * sh)
    TT = [De + r for r in RT5]; T3 = [2 * De + r for r in RT5]
    wat = lambda i: WMS if i < 3 else (16,)
    W = {'AB': [tg, slot(al, 0), slot(be, 1)], 'BA': [tg, slot(be, 0), slot(al, 1)]}
    ro = {k: readouts_at(R, v, TT, wat)[0] for k, v in W.items()}
    out = dict(repro=norm([[list(r[16][:2]) for r in ro['AB'][:3]], [list(r[16][:2]) for r in ro['BA'][:3]]]) == norm(x['ref']))
    rd = 1 if side == 1 else -1
    free = {(o['id'], k): readouts_at(R, [slot(o, k)], TT, wat)[0] for o in (al, be) for k in (0, 1)}
    tdir, rt = {}, {}
    for wm in WMS:
        n = 5 if wm == 16 else 3; tdir[wm] = []; rt[wm] = []
        for i in range(n):
            a, b = ro['AB'][i][wm], ro['BA'][i][wm]
            tdir[wm].append(sorted(q for q in a[2] if q[1] == -rd) == sorted(q for q in b[2] if q[1] == -rd))
            def shift(r, first, second):
                rdm = [q for q in r[2] if q[1] == rd]
                if not rdm: return 'none'
                if sorted(q[0] for q in rdm) != sorted([al['id'], be['id']]): return None
                pos = {q[0]: q[2] for q in rdm}
                f0 = [q[2] for q in free[(first['id'], 0)][i][wm][2] if q[0] == first['id']]
                f1 = [q[2] for q in free[(second['id'], 1)][i][wm][2] if q[0] == second['id']]
                if not f0 or not f1: return None
                return (pos[first['id']] - f0[0], pos[second['id']] - f1[0])
            sa, sb = shift(a, al, be), shift(b, be, al)
            if sa is None or sb is None: rt[wm].append('unassessable')
            elif (sa == 'none' and sb == 'none') or (sa != 'none' and sb != 'none' and sa[0] == sb[1] and sa[1] == sb[0]):
                rt[wm].append('equal')
            else: rt[wm].append('differ')
    out.update(tdir=tdir, rtime=rt)
    base = {k: O2.run(R, *O2.world(R, v), T3[0]) for k, v in W.items()}; rb = []
    for g in readers:
        res = {}
        for k, v in W.items():
            r3, (P3, C3) = readouts_at(R, v + [slot(g, 2)], T3, wat)
            dp, dc, off = R.dev(g, g['phase'] + 2 * De, T3[0]); a = x0 - side * d + 2 * sh + off
            ps, cs = base[k][0].copy(), base[k][1].copy(); ps[a:a + len(dp)] ^= dp; cs[a:a + len(dc)] ^= dc
            res[k] = (r3, not (np.array_equal(ps, P3) and np.array_equal(cs, C3)))
        diff = {wm: [res['AB'][0][i][wm][0] != res['BA'][0][i][wm][0] for i in range(5 if wm == 16 else 3)] for wm in WMS}
        rb.append(dict(g=g['id'], touched=bool(res['AB'][1] and res['BA'][1]), diff=diff))
    out['R'] = rb
    return out


def big_job(a):
    lab, w, sp, cases, i0 = a
    set_engine(NBIG, X0BIG)
    R = O2.Rule(w, sp); by = {o['id']: o for o in R.sp}; rows = []; t0 = time.time()
    for x in cases:
        row = {k: x[k] for k in ('X', 'al', 'be', 'tauX', 'd', 'Delta', 'side')}
        readers = sorted([o for o in R.sp if o['v'] * x['side'] > 0], key=lambda o: o['id'])
        try: row.update(valid=True, **big_one(R, x, by, readers))
        except ValueError as e: row.update(valid=False, err=str(e))
        rows.append(row)
    return dict(lab=lab, i0=i0, rows=rows, secs=time.time() - t0)


# ----------------------------------------------------------------------------- runner

PARTS = {'rule': (rule_list, rule_job, lambda j: f'{j}'),
         'break': (break_jobs, break_job, lambda j: f'{j[0]}_{j[1]}'),
         'order': (order_cases, order_job, lambda j: f'{j[0]}_{j[4]}'),
         'big': (big_cases, big_job, lambda j: f'{j[0]}_{j[4]}')}


def run_part(name, jobs=None, ck=True):
    mk, fn, key = PARTS[name]; J = jobs if jobs is not None else mk()
    CK = OUT / name; CK.mkdir(parents=True, exist_ok=True)
    todo = [j for j in J if not (ck and (CK / f'{key(j)}.json').exists())]
    print(name, 'jobs', len(J), 'todo', len(todo), flush=True)
    with ProcessPoolExecutor(WORKERS) as ex:
        for j, r in zip(todo, ex.map(fn, todo)):
            if ck: (CK / f'{key(j)}.json').write_text(json.dumps(r, default=str))
            print(name, key(j), 'done', round(r.get('secs', 0), 1) if isinstance(r, dict) else '', flush=True)


def smoke():
    """Timing and validity only; prints no outcome of any test (V_re compares with already-known stored values)."""
    t = time.time(); r = rule_job(250); print('rule 250: V_Q', r['Q'][4] >= 1, 'secs', round(time.time() - t, 1))
    J = break_jobs(); j = [x for x in J if x[0] == 242][0]
    t = time.time(); b = break_job((j[0], j[1], j[2]))
    print('break 242 (100 cases): V_re', b['V_re'], 'valid', sum(x['valid'] for x in b['rows']), 'secs', round(time.time() - t, 1))
    for lab in ('147', '250c'):
        jj = [x for x in order_cases() if x[0] == lab][0]; jj = (jj[0], jj[1], jj[2], jj[3][:4], jj[4])
        t = time.time(); o = order_job(jj)
        print('order', lab, '4 cases: V_re', [x.get('V_re') for x in o['rows']], 'secs', round(time.time() - t, 1))
    jj = [x for x in big_cases() if x[0] == '26s'][0]; jj = (jj[0], jj[1], jj[2], jj[3][:1], jj[4])
    t = time.time(); g = big_job(jj); print('big 26s 1 case: repro', [x.get('repro') for x in g['rows']], 'secs', round(time.time() - t, 1))
    print('job counts:', {k: len(v[0]()) for k, v in PARTS.items()})


def main():
    a = sys.argv[1:]
    if a == ['digest']: print(json.dumps(dig(), indent=1, sort_keys=True)); return
    if a == ['smoke']: smoke(); return
    if a[:1] == ['verdicts']:
        import minimal_realization_reversible.stress1_verdicts as SV; SV.main(); return
    if a[:1] == ['run']:
        subprocess.run(['git', '-C', str(ROOT), 'rev-parse', TAG], check=True, capture_output=True)
        assert json.loads(SEAL.read_text()) == dig(), 'seal mismatch'
        for p in (a[1:] or list(PARTS)): run_part(p)
        return
    print(__doc__)


if __name__ == '__main__':
    main()
