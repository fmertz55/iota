
"""MIR-REVERSIBLE-RELAY-001 (docs/ICP_MIR_REVERSIBLE_RELAY_001_CONTRACT.md): does the fidelity with which a record is copied
into its successor predict how long the record keeps its role, whatever the record is made of, and does copy number matter?
Radius-2 family of FORM-002 (fam2.py). Engine relay_engine.cpp (bit-sliced; checked cell by cell against rad2.step and
rad2.Rule.readout). Usage: relay1.py digest | run | verdicts        (RELAY_WORKERS, IOTA_ROOT, RELAY_OUT honoured)
"""
import ctypes, hashlib, json, math, os, subprocess, sys, time
os.environ.setdefault('OMP_NUM_THREADS', '1'); sys.dont_write_bytecode = True
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction as Fr
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('IOTA_ROOT', HERE.parents[1])); sys.path.insert(0, str(ROOT / 'src'))
import minimal_realization_reversible.rad2 as R2
import minimal_realization_reversible.fam2 as FAM
OUT = Path(os.environ.get('RELAY_OUT', ROOT / 'output/minimal_realization/MIR-REVERSIBLE-RELAY-001'))
SEED, WORKERS = 20261227, int(os.environ.get('RELAY_WORKERS', '4'))
# ---- frozen design constants
NCASE, NDRAW, KMAX, NCAND = 192, 16, 24, 4000     # starting cases per class, draws per case, handovers, candidates screened
MINCASE = 96                                      # fewer usable starting cases: the class is not testable
W1, W2, TREC, DEMAX = 4000, 2400, 1600, 6000      # read run, write run, first-record age, largest Delta used
DEPTH, TREES = 8, 96                              # copy-number runs: depth, trees per class
MINSIG = 50                                       # differing chains needed for a fidelity or a lifetime
BAR1, BAR2, BAR3, MINCLS = 0.25, 0.10, 0.75, 8

def build():
    so = Path(os.environ.get('RELAY_BUILD', '/tmp')) / ('relay_engine_' + hashlib.sha256((HERE / 'relay_engine.cpp').read_bytes()).hexdigest()[:12] + '.so')
    if not so.exists():
        tmp = so.with_suffix(f'.{os.getpid()}.tmp')
        subprocess.run(['g++', '-O3', '-march=native', '-shared', '-fPIC', '-o', str(tmp), str(HERE / 'relay_engine.cpp')], check=True); os.replace(tmp, so)
    L = ctypes.CDLL(str(so)); u8 = np.ctypeslib.ndpointer(np.uint8, flags='C_CONTIGUOUS')
    L.evolve.argtypes = [u8, u8, ctypes.c_long, ctypes.c_long, ctypes.c_uint32]
    L.readout.argtypes = [u8, ctypes.c_long, ctypes.c_int, ctypes.c_int, ctypes.c_uint32, u8, ctypes.c_int] + [np.ctypeslib.ndpointer(t, flags='C_CONTIGUOUS') for t in (np.uint64, np.int32, np.int64, np.int64)]
    L.readout.restype = ctypes.c_int; return L
LIB = build()


class World:
    """One rule. A pattern is a uint8 array of two-layer deviations from the vacuum (bit 0: x[t-1], bit 1: x[t])."""
    def __init__(s, w, r, species):
        s.w, s.r = w, r; s.R = R2.Rule(w, r, species); s.pv = s.R.pv; s.tab = w if r == 2 else FAM.embed(w); s.dv = {}
        s.V = np.array(R2.vac_seq(s.R.tab, 2048), np.uint8); s.by = {o['id']: o for o in s.R.sp}
        s.mv = {q: sorted([o for o in s.R.sp if o['v'] * q > 0], key=lambda o: o['id']) for q in (1, -1)}
        LIB.reset_cache()

    def dev(s, o, tau, t):
        k = (o['id'], t - tau)
        if k not in s.dv:
            dp, dc, off = s.R.dev(o, tau, t); s.dv[k] = ((dp | (dc << 1)).astype(np.uint8), off)
        return s.dv[k]

    def evolve(s, code, t, n):
        """Evolve an isolated pattern n ticks in a window no signal can wrap. Returns (window code, window offset of cell 0)."""
        pad = s.r * n + 64; m = (len(code) + 2 * pad + 63) // 64 * 64; ph, p1 = t % s.pv, (t + n) % s.pv
        p = np.full(m, s.V[ph], np.uint8); c = np.full(m, s.V[ph + 1], np.uint8)
        p[pad:pad + len(code)] ^= code & 1; c[pad:pad + len(code)] ^= code >> 1
        LIB.evolve(p, c, m, n, s.tab); return (p ^ s.V[p1]) | ((c ^ s.V[p1 + 1]) << 1), pad

    def read(s, code, t):
        """(movers [(id, dir, a, b)], background pattern or None): rad2.Rule.readout."""
        M = 4096; i = np.zeros(M, np.uint64); d = np.zeros(M, np.int32); a = np.zeros(M, np.int64); b = np.zeros(M, np.int64)
        code = np.ascontiguousarray(code, np.uint8); k = LIB.readout(code, len(code), t % s.pv, s.r, s.tab, s.V, M, i, d, a, b)
        if k < 0: raise ValueError('too many movers')
        bg = code.copy(); m = 2 * s.r
        for j in range(k): bg[max(a[j] - m, 0):b[j] + m + 1] = 0
        return [(int(i[j]), int(d[j]), int(a[j]), int(b[j])) for j in range(k)], trim(bg)


def trim(x):
    on = np.flatnonzero(x); return x[on[0]:on[-1] + 1].copy() if len(on) else None
def same(a, b): return (a is None and b is None) or (a is not None and b is not None and len(a) == len(b) and bool(np.array_equal(a, b)))


def join(Wd, pat, t, o, s, d, k):
    """Species o moving in direction s placed d cells outside pattern pat (None: alone), k vacuum periods into its cycle."""
    tau = o['phase'] + ((t - o['phase']) // Wd.pv) * Wd.pv - k * Wd.pv; x, _ = Wd.dev(o, tau, t)
    if pat is None: return x
    gap = np.zeros(d, np.uint8); return np.concatenate([x, gap, pat] if s > 0 else [pat, gap, x])


def draw(Wd, side, rng):
    j = tuple(int(rng.integers(24, 88)) for _ in range(2)) + tuple(int(rng.integers(0, 8)) for _ in range(2))
    g = Wd.mv[side][int(rng.integers(len(Wd.mv[side])))]; tg = {q: Wd.mv[-q][int(rng.integers(len(Wd.mv[-q])))] for q in (1, -1)}
    return j, g, tg


def handover(Wd, rec, t, side, dr):
    """Read rec with a fresh traveller, move only what comes out into an empty world, let it meet a fresh target.
    Returns (role = species and directions that came out, new record or None, time)."""
    j, g, tg = dr; code, _ = Wd.evolve(join(Wd, rec, t, g, side, j[0], j[2]), t, W1); t1 = t + W1
    mv, _ = Wd.read(code, t1); role = tuple(sorted((i, s) for i, s, _, _ in mv)); q = side if any(m[1] == side for m in mv) else -side
    out = [m for m in mv if m[1] == q]
    if not out: return role, None, t1 + W2
    msg = np.zeros_like(code)
    for _, _, a, b in out: msg[a:b + 1] = code[a:b + 1]
    code, _ = Wd.evolve(join(Wd, trim(msg), t1, tg[q], -q, j[1], j[3]), t1, W2); return role, Wd.read(code, t1 + W2)[1], t1 + W2


def first(Wd, c, side, order):
    """First record: X met by al, be (AB) or be, al (BA); travellers cleared at Delta + TREC."""
    X, al, be, tau, d, De = c; sh = int(X['v'] * De); f, g = (al, be) if order == 'AB' else (be, al)
    objs = [(X, tau, 0), (f, f['phase'], -side * d), (g, g['phase'] + De, -side * d + sh)]; parts = []
    for o, ta, x in objs: pat, off = Wd.dev(o, ta, 0); parts.append((x + off, pat))
    parts.sort(key=lambda z: z[0]); lo = parts[0][0]; hi = max(a + len(p) for a, p in parts); code = np.zeros(hi - lo, np.uint8); end = -10**9
    for a, p in parts:
        if a < end + 4: raise ValueError('placement')
        code[a - lo:a - lo + len(p)] ^= p; end = a + len(p)
    T = De + TREC; return Wd.read(Wd.evolve(code, 0, T)[0], T)[1], T


def starts(Wd, n, rng, want=None):
    """Usable starting cases: both orders leave a background and the two differ. Screens at most NCAND candidates."""
    G = {}
    for s in (1, -1):
        g, pairs = R2.grid(Wd.R, s)
        if pairs and len(g): G[s] = (g, pairs)
    out = []; seen = none = placed = 0
    if not G: return out, dict(screened=0, no_background=0, placed=0)
    while len(out) < n and seen < NCAND:
        s = sorted(G)[int(rng.integers(len(G)))]; g, pairs = G[s]; Xid, pi, tau, d, De = g[int(rng.integers(len(g)))]; seen += 1
        if De > DEMAX: continue
        al, be = pairs[pi]
        try: a, T = first(Wd, (Wd.by[Xid], al, be, tau, d, De), s, 'AB'); b, _ = first(Wd, (Wd.by[Xid], al, be, tau, d, De), s, 'BA')
        except ValueError: continue
        placed += 1; none += a is None and b is None
        if a is None or b is None or same(a, b): continue
        out.append((s, T, a, b))
    return out, dict(screened=seen, no_background=none, placed=placed)


def chain(Wd, st, rng, kmax, dr=draw):
    """One line of descent for each history under identical draws. Returns (rec differs, role differs) per handover."""
    s, t, a, b = st; rec = []; role = []
    for _ in range(kmax):
        if same(a, b): break
        x = dr(Wd, s, rng); ra, a, t1 = handover(Wd, a, t, s, x); rb, b, _ = handover(Wd, b, t, s, x); t = t1
        rec.append(not same(a, b)); role.append(ra != rb)
    return rec, role


def alive(Wd, st, key, copies, depth):
    """Does any line of descent still tell the histories apart after `depth` handovers, with `copies` successors per record?"""
    s, t, a, b = st
    if same(a, b): return False
    if depth == 0: return True
    for i in range(copies):
        x = draw(Wd, s, np.random.default_rng(key + [i + 1])); _, a1, t1 = handover(Wd, a, t, s, x); _, b1, _ = handover(Wd, b, t, s, x)
        if alive(Wd, (s, t1, a1, b1), key + [i + 1], copies, depth - 1): return True
    return False


def describe(Wd, st):
    """Carrier description of a first record: width, and growth speed (cells per tick, both edges) over TREC further ticks alone."""
    s, t, a, _ = st; n = len(trim(Wd.evolve(a, t, TREC)[0])); return len(a), (n - len(a)) / TREC


def classes():
    """One rule per symmetry class of FORM-002 in which a record formed (F > 0): the smallest rule number."""
    per = json.loads((ROOT / 'output/minimal_realization/MIR-REVERSIBLE-FORM-002/RESULT.json').read_text())['per_rule']; g = {}
    for w, v in per.items():
        if v['F'] > 0: g.setdefault(FAM.sym_class(int(w)), []).append(int(w))
    return {c: min(ws) for c, ws in sorted(g.items())}


def catalogue():
    return {x['w']: x['species'] for x in json.loads((ROOT / 'output/minimal_realization/MIR-REVERSIBLE-FORM-002-feasibility.json').read_text())['res']}


def job(a):
    kind, w, part = a; t0 = time.time(); out = dict(kind=kind, w=w, part=part)
    if kind == 'control':
        Wd = World(FAM.BASE, 2, R2.species(FAM.BASE, 2)); st, info = starts(Wd, 1, np.random.default_rng([SEED, 1])); return dict(out, info=info, found=len(st), secs=time.time() - t0)
    Wd = World(w, 2, catalogue()[w]); st, info = starts(Wd, NCASE, np.random.default_rng([SEED, w])); out.update(info=info, n=len(st))
    if len(st) < MINCASE: return dict(out, testable=False, secs=time.time() - t0)
    out['testable'] = True
    if kind == 'chain':                      # part 0: even cases (fidelity half); part 1: odd cases (lifetime half)
        out['rows'] = []; out['err'] = 0
        for i in range(part, len(st), 2):
            for m in range(NDRAW):
                try: out['rows'].append([i] + [[int(v) for v in z] for z in chain(Wd, st[i], np.random.default_rng([SEED, w, i, m]), KMAX)])
                except ValueError: out['err'] += 1
        if part == 0:
            out['desc'] = [describe(Wd, x) for x in st[0:64:2]]
            same_h = [chain(Wd, (x[0], x[1], x[2], x[2]), np.random.default_rng([SEED, w, 9]), 3) for x in st[:5]]; out['same_history_clean'] = all(not z[0] for z in same_h)
            unread = []                       # traveller moved without reading: both histories must give one identical record
            for i, x in enumerate(st[:5]):
                dr = draw(Wd, x[0], np.random.default_rng([SEED, w, 8, i])); u = handover(Wd, None, x[1], x[0], dr); v = handover(Wd, None, x[1], x[0], dr); unread.append(u[0] == v[0] and same(u[1], v[1]))
            out['unread_clean'] = all(unread)
    else:                                     # kind 'copies': part = 2 or 3 successors per record, odd cases only
        odd = st[1::2]; out['alive'] = []
        for i in range(min(TREES, len(odd))): out['alive'].append(int(alive(Wd, odd[i], [SEED, w, part, i], part, DEPTH)))
    return dict(out, secs=time.time() - t0)


def jobs():
    c = classes(); return [('control', 0, 0)] + [('chain', w, p) for w in c.values() for p in (0, 1)] + [('copies', w, b) for b in (2, 3) for w in c.values()]


# ------------------------------------------------------------------------------------------------- scoring
def curve(rows, j, n):
    return np.array([sum(len(r[j]) >= k and r[j][k - 1] for r in rows) / n for k in range(1, KMAX + 1)])
def fidelity(rows):
    D = curve(rows, 1, len(rows)); return D[0], ((D[3] / D[0]) ** (1 / 3) if D[0] > 0 else 0.0), int(round(D[0] * len(rows)))
def lifetime(rows):
    """Further handovers after the second until the role signal is 1/e of its value at the second (log-linear between
    handovers); (value, censored?, differing chains at handover 2)."""
    Q = curve(rows, 2, len(rows)); n = int(round(Q[1] * len(rows))); y = Q[1:] / Q[1] if Q[1] > 0 else np.zeros(KMAX - 1)
    for i in range(1, len(y)):
        if y[i] < math.exp(-1): return i - 1 + (math.log(y[i - 1]) + 1) / (math.log(y[i - 1]) - math.log(max(y[i], 1e-9))), False, n
    return float(KMAX - 2), True, n
def predict_life(g): return min(-1 / math.log(g), KMAX - 2) if 0 < g < 1 else (KMAX - 2 if g >= 1 else 0.0)
def survive(g1, g, b, depth):
    x = 1.0
    for _ in range(depth - 1): x = 1 - (1 - g * x) ** b
    return 1 - (1 - g1 * x) ** b
def loo_mae(X, y):
    e = []
    for i in range(len(y)):
        k = np.arange(len(y)) != i; b, *_ = np.linalg.lstsq(X[k], y[k], rcond=None); e.append(abs(y[i] - X[i] @ b))
    return float(np.mean(e))


def score(res):
    """All frozen verdicts from the list of job outputs."""
    S = dict(contract='v0.1'); ctl = next(r for r in res if r['kind'] == 'control'); ch = {}; cp = {}
    for r in res:
        if r['kind'] == 'chain' and r['testable']: ch.setdefault(r['w'], {})[r['part']] = r
        if r['kind'] == 'copies' and r['testable']: cp.setdefault(r['w'], {})[r['part']] = r
    S['validity'] = dict(V_control=ctl['found'] == 0 and ctl['info']['placed'] >= 1000 and ctl['info']['no_background'] == ctl['info']['placed'],
                         V_same=all(v[0]['same_history_clean'] for v in ch.values()), V_unread=all(v[0]['unread_clean'] for v in ch.values()),
                         V_err=sum(p['err'] for v in ch.values() for p in v.values()) <= 0.01 * sum(len(p['rows']) for v in ch.values() for p in v.values()))
    T = []
    for w, v in sorted(ch.items()):
        g1, g, n1 = fidelity(v[0]['rows']); L, cens, n2 = lifetime(v[1]['rows']); de = np.array(v[0]['desc'], float); sp = float(np.median(de[:, 1]))
        T.append(dict(w=w, g1=g1, g=g, n1=n1, n2=n2, pred=predict_life(g), obs=L, censored=cens, width=float(np.median(de[:, 0])), speed=sp, growing=sp > 0.01,
                      role1=float(curve(v[1]['rows'], 2, len(v[1]['rows']))[0]), **{f'alive{b}': float(np.mean(cp[w][b]['alive'])) for b in (2, 3) if w in cp and b in cp[w]}))
    U = [x for x in T if x['n1'] >= MINSIG and x['n2'] >= MINSIG and x['g'] > 0 and x['obs'] > 0]; ok = all(S['validity'].values()); S['n_testable'] = len(T); S['n_measurable'] = len(U)
    v = lambda c, n: 'invalid' if not ok else 'inconclusive' if n < MINCLS else 'supported' if c else 'not_supported'
    if len(U) >= 3:
        err = [abs(x['pred'] - x['obs']) / x['obs'] for x in U]; S['H1_median_error'] = float(np.median(err)); S['H1'] = v(S['H1_median_error'] <= BAR1, len(U))
    if len(U) >= MINCLS:
        y = np.log([x['obs'] for x in U]); x0 = np.log([x['pred'] for x in U]); one = np.ones(len(U)); A = np.c_[one, x0]
        B = np.c_[A, [float(x['growing']) for x in U], [x['speed'] for x in U], np.log([x['width'] for x in U])]
        a, b = loo_mae(A, y), loo_mae(B, y); S['H2_base_error'], S['H2_with_carrier'] = a, b; S['H2_cut'] = 1 - b / a; S['H2'] = v(S['H2_cut'] < BAR2, len(U))
        gr = np.array([x['growing'] for x in U]); S['H2_sensitivity'] = {}
        for f in (1.25, 1.5, 2.0):            # declared power check: would a carrier effect of this size on growing records be caught?
            z = y + np.log(f) * gr; S['H2_sensitivity'][str(f)] = 1 - loo_mae(B, z) / loo_mae(A, z)
        S['H2_n_growing'] = int(gr.sum())
    Z = [x for x in U if 0.5 <= x['g'] <= 0.9 and 'alive2' in x]
    for x in T:
        if 'alive2' in x:
            for b in (1, 2, 3): x[f'pred_alive{b}'] = survive(x['g1'], x['g'], b, DEPTH)
    if Z:
        near = [abs(x['alive2'] - x['pred_alive2']) < abs(x['alive2'] - x['pred_alive1']) for x in Z]; S['H3_share'] = float(np.mean(near)); S['H3_n'] = len(Z)
        S['H3_median_error_with_valence'] = float(np.median([abs(x['alive2'] - x['pred_alive2']) for x in Z])); S['H3_median_error_fidelity_only'] = float(np.median([abs(x['alive2'] - x['pred_alive1']) for x in Z]))
    S['H3'] = v(bool(Z) and S['H3_share'] >= BAR3, len(Z)); S['classes'] = T; return S


SEALED = [HERE / 'relay1.py', HERE / 'relay_engine.cpp', HERE / 'ICP_MIR_REVERSIBLE_RELAY_001_CONTRACT.md'] if (HERE / 'ICP_MIR_REVERSIBLE_RELAY_001_CONTRACT.md').exists() else [HERE / 'relay1.py', HERE / 'relay_engine.cpp', ROOT / 'docs/ICP_MIR_REVERSIBLE_RELAY_001_CONTRACT.md']
INPUTS = [ROOT / 'src/minimal_realization_reversible/rad2.py', ROOT / 'src/minimal_realization_reversible/fam2.py', ROOT / 'output/minimal_realization/MIR-REVERSIBLE-FORM-002/RESULT.json', ROOT / 'output/minimal_realization/MIR-REVERSIBLE-FORM-002-feasibility.json']
def dig(): return {p.name if p.name != 'RESULT.json' else 'FORM-002/RESULT.json': hashlib.sha256(p.read_bytes()).hexdigest() for p in SEALED + INPUTS}


def main():
    a = sys.argv[1:]
    if a == ['digest']: print(json.dumps(dig(), indent=1, sort_keys=True)); return
    CK = OUT / 'jobs'; key = lambda j: f'{j[0]}_{j[1]}_{j[2]}'
    if a == ['run']:
        seal = next(p for p in (HERE / 'relay1_seal.json', ROOT / 'specs/icp_minimal_realization_reversible/relay1_seal.json') if p.exists()); assert json.loads(seal.read_text()) == dig(), 'seal mismatch'
        CK.mkdir(parents=True, exist_ok=True); J = [j for j in jobs() if not (CK / f'{key(j)}.json').exists()]; print('jobs', len(jobs()), 'to do', len(J), flush=True)
        with ProcessPoolExecutor(WORKERS) as ex:
            F = {ex.submit(job, j): j for j in J}
            for f in as_completed(F):
                j = F[f]; tmp = CK / f'{key(j)}.tmp'; tmp.write_text(json.dumps(f.result())); tmp.rename(CK / f'{key(j)}.json'); print(key(j), round(f.result()['secs'], 1), flush=True)
        return
    if a == ['verdicts']:
        J = jobs(); res = [json.loads((CK / f'{key(j)}.json').read_text()) for j in J]; S = score(res); (OUT / 'RESULT.json').write_text(json.dumps(S, indent=1) + '\n')
        print(json.dumps({k: v for k, v in S.items() if k != 'classes'}, indent=1)); return
    print(__doc__)


if __name__ == '__main__': main()
