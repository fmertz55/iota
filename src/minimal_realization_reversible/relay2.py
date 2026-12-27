"""MIR-REVERSIBLE-RELAY-002 (docs/ICP_MIR_REVERSIBLE_RELAY_002_CONTRACT.md): how long can a reader who does NOT know the random
draws still read a one-traveller message, does the record's own fidelity predict it, and does copy number count as its square root?
Imports the sealed relay1.py (engine, readout) unchanged. Usage: relay2.py digest | screen | run | verdicts
"""
import hashlib, json, math, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from itertools import combinations
from pathlib import Path
from statistics import NormalDist
import numpy as np, relay1 as M
HERE = Path(__file__).resolve().parent; ROOT = M.ROOT
OUT = Path(os.environ.get('RELAY2_OUT', ROOT / 'output/minimal_realization/MIR-REVERSIBLE-RELAY-002')); WORKERS = int(os.environ.get('RELAY_WORKERS', '4'))
SEED, NSCREEN, NCLASS, NCAL, TVMIN = 20261228, 100, 30, 100, 0.12     # screening: rules tried, classes used, draws per state, separation at handover 3
NFID, KFID, NLIFE, KLIFE = 12000, 4, 8000, 10                         # chains per history and handovers: fidelity half, lifetime half
COPIES = {2: (5, 1000), 3: (4, 400)}                                 # copies: (depth, trees per history)
S2MIN, SMIN, BAR1, SKILL, MINCLS, NBOOT = 0.08, 0.04, 0.25, 0.30, 8, 10000
W1, W2 = 4000, 2400
def h64(b): return int.from_bytes(hashlib.blake2b(b, digest_size=8).digest(), 'little') >> 1
def fresh(Wd, o, k): return Wd.dev(o, o['phase'] + ((0 - o['phase']) // Wd.pv) * Wd.pv - k * Wd.pv, 0)[0]
def put(pat, x, s, d):
    if pat is None: return x
    g = np.zeros(d, np.uint8); return np.concatenate([x, g, pat] if s > 0 else [pat, g, x])
def pick(L, rng): return L[int(rng.integers(len(L)))]
def lead(code, mv, side):
    """the one traveller passed on: the foremost of those leaving onward, else of those reflected; (state, pattern, direction)"""
    for q in (side, -side):
        c = [m for m in mv if m[1] == q]
        if c: m = max(c, key=lambda m: q * m[2]); return (m[0], q), code[m[2]:m[3] + 1].copy()
    return None, None
def write(Wd, msg, st, rng):
    """the message, aged 0-7 vacuum periods, meets a random fresh target in an empty world; the record it leaves"""
    if msg is None: return None
    q = st[1]; j, d, k = int(rng.integers(8)), int(rng.integers(24, 88)), int(rng.integers(8)); X = pick(Wd.mv[-q], rng)
    if j: msg = M.trim(Wd.evolve(msg, 0, j * Wd.pv)[0])
    return Wd.read(Wd.evolve(put(msg, fresh(Wd, X, k), -q, d), 0, W2)[0], 0)[1]
def read(Wd, rec, side, rng):
    """a random fresh traveller crosses the record: (what came out, state and pattern of the one passed on)"""
    g = pick(Wd.mv[side], rng); code = Wd.evolve(put(rec, fresh(Wd, g, int(rng.integers(8))), side, int(rng.integers(24, 88))), 0, W1)[0]
    mv, _ = Wd.read(code, 0); st, p = lead(code, mv, side); return h64(repr(sorted((i, s) for i, s, _, _ in mv)).encode()), st, p
def start(Wd, o, side): 
    p = fresh(Wd, o, 0); mv, _ = Wd.read(p, 0); return lead(p, mv, side)
NF, EDGE = 5, 32                                   # columns: role, then the record: exact shape, width, left edge, right edge
def features(r): return (0,) * 4 if r is None else (h64(r.tobytes()), len(r), h64(b'L' + r[:EDGE].tobytes()), h64(b'R' + r[-EDGE:].tobytes()))
def chain(Wd, s0, side, K, rng):
    st, p = s0; out = np.zeros((K, NF), np.int64)
    for k in range(K):
        r = write(Wd, p, st, rng); out[k, 1:] = features(r); out[k, 0], st, p = read(Wd, r, side, rng)
    return out
def tree(Wd, s0, side, b, depth, rng):
    """b readers per record, each passing on one message; the outcomes of all readers at each depth"""
    lev = [s0]; out = []
    for _ in range(depth):
        nx, roles = [], []
        for st, p in lev:
            r = write(Wd, p, st, rng)
            for _ in range(b): ro, s1, p1 = read(Wd, r, side, rng); roles.append(ro); nx.append((s1, p1))
        out.append(roles); lev = nx
    return out
def pair(Wd, side, nd, rng, cap=40):
    """the two starting messages (catalogued, same direction) most distinguishable after 3 handovers, from a calibration table"""
    pats = {None: None}; order = [None]
    for o in Wd.mv[side]:
        s, p = start(Wd, o, side)
        if s and s not in pats: pats[s] = p; order.append(s)
    n0 = len(order); C = {}; i = 0
    while i < len(order) and i < cap:
        s = order[i]; c = C.setdefault(i, {}); i += 1
        for _ in range(nd):
            _, u, p = read(Wd, write(Wd, pats[s], s, rng), side, rng)
            if u not in pats: pats[u] = p; order.append(u)
            k = order.index(u); c[k] = c.get(k, 0) + 1
    n = len(order); P = np.zeros((n, n))
    for a, c in C.items():
        for k, v in c.items(): P[a, k] = v / nd
    P[min(cap, n):, 0] = 1; Q = P @ P @ P; best = (0.0, None)
    for a in range(1, n0):
        for c in range(a + 1, n0):
            v = .5 * np.abs(Q[a] - Q[c]).sum()
            if v > best[0]: best = (float(v), (order[a], order[c]))
    return best[0], None if best[1] is None else [(s, pats[s]) for s in best[1]], n
# ---- signals
def scorer(a, b):
    """how much each outcome speaks for history a over b, learned on training chains: (pa - pb) / (pa + pb), smoothed; unseen = 0"""
    ua, ca = np.unique(a, return_counts=True); ub, cb = np.unique(b, return_counts=True); d = {}
    for u, c in zip(ua, ca): d[int(u)] = [c / len(a), 0.0]
    for u, c in zip(ub, cb): d.setdefault(int(u), [0.0, 0.0])[1] = c / len(b)
    e = 2 / len(a); return {u: (x - y) / (x + y + e) for u, (x, y) in d.items()}
def auc(x, y):
    z = np.concatenate([x, y]); _, inv, cnt = np.unique(z, return_inverse=True, return_counts=True); r = (np.cumsum(cnt) - (cnt - 1) / 2)[inv]
    return (r[:len(x)].sum() - len(x) * (len(x) + 1) / 2) / (len(x) * len(y))
def rec_signal(A, B, A2, B2):
    """readable signal in the record alone: scores of its four features, learned on (A, B), added up, tested on (A2, B2)"""
    x, y = np.zeros(len(A2)), np.zeros(len(B2))
    for j in range(1, NF):
        sc = scorer(A[:, j], B[:, j]); x += [sc.get(int(u), 0.0) for u in A2[:, j]]; y += [sc.get(int(u), 0.0) for u in B2[:, j]]
    return 2 * auc(x, y) - 1
def signal(sc, a, b): f = lambda v: np.array([sc.get(int(u), 0.0) for u in v]); return 2 * auc(f(a), f(b)) - 1
def votes(sc, T): return np.array([sum(sc.get(u, 0.0) for u in t) for t in T])

# ---- jobs
def candidates():
    """unused double flips of embedded RCA54, one per symmetry class, in seeded order; classes met in FORM-002/RELAY-001 left out"""
    used = {M.FAM.sym_class(w) for w in M.FAM.family()} | {M.FAM.sym_class(M.FAM.BASE)}; P = list(combinations(range(32), 2)); out = []
    for i in np.random.default_rng(SEED).permutation(len(P)):
        w = M.FAM.BASE ^ (1 << P[i][0]) ^ (1 << P[i][1]); c = M.FAM.sym_class(w)
        if c not in used: used.add(c); out.append(int(w))
    return out
def screen(w):
    t0 = time.time(); sp = M.R2.species(w, 2); Wd = M.World(w, 2, sp); o = dict(w=w, n=[len(Wd.mv[1]), len(Wd.mv[-1])], ok=False)
    if min(o['n']) >= 1 and o['n'][0] >= 2:
        v, s2, n = pair(Wd, 1, NCAL, np.random.default_rng([SEED, w, 0])); o.update(tv3=v, states=n)
        if s2: o.update(ok=v >= TVMIN, start=[[[str(st[0]), st[1]], p.tolist()] for st, p in s2])
    return dict(o, species=sp, secs=time.time() - t0)
def unpack(o): return [((int(a[0]), a[1]), np.array(p, np.uint8)) for a, p in o['start']]
def slow_same(Wd, code, n):
    """the fast engine against the repository's rad2.step, one pattern, n ticks"""
    f, _ = Wd.evolve(code, 0, n); pad = Wd.r * n + 64; m = len(f); p = np.full(m, Wd.V[0], np.uint8); c = np.full(m, Wd.V[1], np.uint8)
    p[pad:pad + len(code)] ^= code & 1; c[pad:pad + len(code)] ^= code >> 1
    p, c = Wd.R.run(p, c, n); ph = n % Wd.pv; return bool(np.array_equal(f, (p ^ Wd.V[ph]) | ((c ^ Wd.V[ph + 1]) << 1)))
def job(a):
    kind, o = a; t0 = time.time()
    if kind == 'control':
        Wd = M.World(M.FAM.BASE, 2, M.R2.species(M.FAM.BASE, 2)); rng = np.random.default_rng([SEED, 1]); L = Wd.mv[1]
        return dict(kind=kind, w=0, left=sum(write(Wd, *(lambda z: (z[1], z[0]))(start(Wd, pick(L, rng), 1)), rng) is not None for _ in range(2000)), n=2000, secs=time.time() - t0)
    w = o['w']; Wd = M.World(w, 2, o['species']); s2 = unpack(o); r = dict(kind=kind, w=w); G = lambda *k: np.random.default_rng([SEED, w, *k])
    run = lambda n, K, tag, h, s: np.array([chain(Wd, s, 1, K, g) for g in [G(tag, h)] for _ in range(n)])
    if kind == 'fid':
        C = [run(NFID, KFID, 1, h, s2[h]) for h in (0, 1)]; m = NFID // 2; r['record'] = [float(rec_signal(C[0][:m, k], C[1][:m, k], C[0][m:, k], C[1][m:, k])) for k in range(KFID)]
        N_ = [run(2000, 2, 5, h, s2[0]) for h in (0, 1)]; r['null'] = float(signal(scorer(N_[0][:1000, 1, 0], N_[1][:1000, 1, 0]), N_[0][1000:, 1, 0], N_[1][1000:, 1, 0]))
        x = put(s2[0][1], fresh(Wd, Wd.mv[-1][0], 1), -1, 40); r['replay'] = all(slow_same(Wd, x, n) for n in (300, 1100)); r['width'] = float(np.median(C[0][:, 1, 2]))
    if kind == 'life':
        C = [run(NLIFE, KLIFE, 2, h, s2[h])[:, :, 0] for h in (0, 1)]; m = NLIFE // 2; r['role'] = [float(signal(scorer(C[0][:m, k], C[1][:m, k]), C[0][m:, k], C[1][m:, k])) for k in range(KLIFE)]
    if kind in ('b2', 'b3'):
        b = int(kind[1]); D, n = COPIES[b]; C = [run(4000, D, 3 + b, h, s2[h])[:, :, 0] for h in (0, 1)]; T = [[tree(Wd, s2[h], 1, b, D, g) for g in [G(10 + b, h)] for _ in range(n)] for h in (0, 1)]; r['vote'] = []
        for k in range(D): sc = scorer(C[0][:, k], C[1][:, k]); r['vote'].append(float(2 * auc(votes(sc, [t[k] for t in T[0]]), votes(sc, [t[k] for t in T[1]])) - 1))
    return dict(r, secs=time.time() - t0)
# ---- scoring
def dprime(s): return math.sqrt(2) * NormalDist().inv_cdf((1 + min(max(s, 0.01), 0.998)) / 2)
def score(res):
    S = dict(contract='v0.1'); by = {}
    for r in res: by.setdefault(r['w'], {})[r['kind']] = r
    ctl = by.pop(0)['control']; F = [v['fid'] for v in by.values()]
    S['validity'] = dict(V_control=ctl['left'] == 0, V_null=float(np.mean([abs(f['null']) > 0.052 for f in F])) <= 0.2, V_replay=all(f['replay'] for f in F))
    T = []; ok = all(S['validity'].values())
    for w, v in by.items():
        a, b = v['fid']['record'], v['life']['role']; x = dict(w=w, record=a, role=b, vote2=v['b2']['vote'], vote3=v['b3']['vote'], width=v['fid']['width'])
        x['measurable'] = a[1] >= S2MIN and a[2] >= SMIN and a[3] > 0 and b[1] >= S2MIN
        if min(a[1:4]) > 0:                                   # fidelity: weighted slope of log signal over handovers 2-4 (weights = signal^2)
            k, z = np.arange(2, 5), np.array(a[1:4]); u = z ** 2 / (z ** 2).sum(); lk, lz = k - (u * k).sum(), np.log(z) - (u * np.log(z)).sum()
            x['g'] = float(np.exp((u * lk * lz).sum() / (u * lk ** 2).sum())); x['pred'] = -1 / math.log(x['g']) if x['g'] < 1 else math.inf
        y = np.array(b[1:]) / b[1] if b[1] > 0 else np.zeros(9); x['obs'], x['undecided'] = float(KLIFE - 2), True
        for i in range(1, len(y)):
            if y[i] < math.exp(-1): x['obs'] = i - 1 + (math.log(y[i - 1]) + 1) / (math.log(y[i - 1]) - math.log(max(y[i], 1e-3))); x['undecided'] = False; break
        if b[1] >= S2MIN and b[4] >= SMIN:
            x['single_rate'] = (dprime(b[4]) / dprime(b[1])) ** (1 / 3); x['R2'] = (dprime(x['vote2'][4]) / dprime(x['vote2'][1])) ** (1 / 3) / x['single_rate']
            x['R3'] = (dprime(x['vote3'][3]) / dprime(x['vote3'][1])) ** (1 / 2) / (dprime(b[3]) / dprime(b[1])) ** (1 / 2)
        T.append(x)
    v = lambda c, n: 'invalid' if not ok else 'inconclusive' if n < MINCLS else 'supported' if c else 'not_supported'
    U = [x for x in T if x['measurable'] and not (x['undecided'] and x['pred'] >= KLIFE - 2)]; S.update(n_classes=len(T), n_measurable=sum(x['measurable'] for x in T), n_scored=len(U), n_undecided=sum(x['undecided'] for x in U))
    if len(U) >= 3:                                           # an undecided class is never a hit: it is scored against the last handover
        e = [abs(x['pred'] - x['obs']) / x['obs'] if not (x['undecided'] and abs(x['pred'] - x['obs']) / x['obs'] <= BAR1) else 1.0 for x in U]
        lo = np.log([x['obs'] for x in U]); lp = np.log([min(x['pred'], 99) for x in U]); base = np.mean([abs(lo[i] - np.delete(lo, i).mean()) for i in range(len(lo))])
        S['H1_median_miss'] = float(np.median(e)); S['H1_skill'] = float(1 - np.mean(np.abs(lp - lo)) / base); S['H1_bias'] = float(np.median(lo - lp)); S['H1_range'] = [float(np.exp(lo.min())), float(np.exp(lo.max()))]
        S['H1'] = v(S['H1_median_miss'] <= BAR1 and S['H1_skill'] >= SKILL, len(U))
    else: S['H1'] = v(False, len(U))
    Z = np.array([x['R2'] for x in T if 'R2' in x]); S['H2_n'] = len(Z)
    if len(Z) >= 3:
        bs = np.median(np.random.default_rng(SEED).choice(Z, (NBOOT, len(Z))), axis=1); S['H2_median_R'] = float(np.median(Z)); S['H2_CI'] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
        S['R3_median'] = float(np.median([x['R3'] for x in T if 'R3' in x])); S['H2'] = v(2 ** .25 <= S['H2_median_R'] <= 2 ** .75 and S['H2_CI'][0] > 1 and S['H2_CI'][1] < 2, len(Z))
    else: S['H2'] = v(False, len(Z))
    S['classes'] = T; return S
# ---- driver
CON = 'ICP_MIR_REVERSIBLE_RELAY_002_CONTRACT.md'
def dig():
    con = HERE / CON if (HERE / CON).exists() else ROOT / 'docs' / CON
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE / 'relay2.py', HERE / 'relay1.py', HERE / 'relay_engine.cpp', con, ROOT / 'src/minimal_realization_reversible/rad2.py', ROOT / 'src/minimal_realization_reversible/fam2.py')}
def sealed():
    p = next(p for p in (HERE / 'relay2_seal.json', ROOT / 'specs/icp_minimal_realization_reversible/relay2_seal.json') if p.exists()); assert json.loads(p.read_text()) == dig(), 'seal mismatch'
def pool(fn, J, name, folder):
    folder.mkdir(parents=True, exist_ok=True); todo = [j for j in J if not (folder / f'{name(j)}.json').exists()]; print('jobs', len(J), 'to do', len(todo), flush=True)
    with ProcessPoolExecutor(WORKERS) as ex:
        F = {ex.submit(fn, j): j for j in todo}
        for f in as_completed(F): p = folder / f'{name(F[f])}.tmp'; p.write_text(json.dumps(f.result())); p.rename(p.with_suffix('.json')); print(name(F[f]), round(f.result()['secs'], 1), flush=True)
def chosen():
    S = [json.loads((OUT / 'screen' / f'{w}.json').read_text()) for w in candidates()[:NSCREEN]]; return [o for o in S if o['ok']][:NCLASS]
def alljobs(): c = chosen(); return [('control', None)] + [(k, o) for k in ('fid', 'life', 'b2', 'b3') for o in c]
jname = lambda j: f"{j[0]}_{j[1]['w'] if j[1] else 0}"
def main():
    a = sys.argv[1:]
    if a == ['digest']: print(json.dumps(dig(), indent=1, sort_keys=True))
    elif a == ['run']: sealed(); pool(screen, candidates()[:NSCREEN], str, OUT / 'screen'); print('classes', len(chosen()), flush=True); pool(job, alljobs(), jname, OUT / 'jobs')
    elif a == ['verdicts']:
        S = score([json.loads((OUT / 'jobs' / f'{jname(j)}.json').read_text()) for j in alljobs()]); (OUT / 'RESULT.json').write_text(json.dumps(S, indent=1) + '\n'); print(json.dumps({k: v for k, v in S.items() if k != 'classes'}, indent=1))
    else: print(__doc__)


if __name__ == '__main__': main()
