"""MIR-REVERSIBLE-ARROW-001 design pilot (plan step 2). Spec: docs/ICP_MIR_REVERSIBLE_ARROW_001_PILOT_SPEC.md.

Outcome-free: simulates only RCA54 (250), RCA201 (5) and radius-1 classes outside the 15 STRESS-001 test classes.
Self-contained (numpy only). Usage: arrow_pilot.py [outdir]   (default output/minimal_realization/EXPLORE-ARROW-PILOT)
"""
import json, os, sys, time
import numpy as np

SEED = 20261217
N, BL = 20480, 5                 # ring, block length in cells (10 bits)
TIMES = (0, 8, 16, 32, 64, 128, 256)
TFIN = 256
W = 6                            # reader window, cells
NS, NTR = 32, 16                 # starts per ensemble, of which training
NSHUF = 50
TECHO = 128
CONTROLS = {250: 'RCA54', 5: 'RCA201'}
TEST_RULES = [26, 50, 58, 82, 91, 94, 114, 122, 123, 126, 127, 146, 154, 171, 178, 179, 186, 210, 218, 222, 233, 241,
              242, 254]          # STRESS-001 per_rule; closed under the symmetry group below


def mirror(w): return sum(((w >> (4 * l + 2 * c + r)) & 1) << (4 * r + 2 * c + l) for l in (0, 1) for c in (0, 1) for r in (0, 1))
def comp(w): return sum(((w >> i) & 1) << (7 - i) for i in range(8))
def orbit(w): return {w, mirror(w), comp(w), mirror(comp(w))}
def rep(w): return min(orbit(w))


EXCLUDED = sorted(set().union(*[orbit(w) for w in TEST_RULES]))
AFFINE = {sum(((((x >> 2) & a2) ^ ((x >> 1) & a1) ^ (x & a0) ^ b) & 1) << x for x in range(8))
          for a2 in (0, 1) for a1 in (0, 1) for a0 in (0, 1) for b in (0, 1)}


def pilot_rules():
    ctrl = set().union(*[orbit(w) for w in CONTROLS])
    return sorted({rep(w) for w in range(256) if w not in EXCLUDED and w not in ctrl})


def table(w): return np.array([(w >> k) & 1 for k in range(8)], np.uint8)


def step(tab, p, c):
    idx = (np.roll(c, 1, -1) << 2) | (c << 1) | np.roll(c, -1, -1)
    return c, tab[idx] ^ p


def back(tab, p, c):
    idx = (np.roll(p, 1, -1) << 2) | (p << 1) | np.roll(p, -1, -1)
    return tab[idx] ^ c, p


def starts(kind, sset):
    rng = np.random.default_rng([SEED, sset, {'even': 0, 'odd': 1, 'unif': 2}[kind]])
    b = rng.integers(0, 2, (NS, N // BL, 2 * BL), dtype=np.uint8)
    if kind != 'unif':
        b[:, :, -1] = (b[:, :, :-1].sum(-1) & 1) ^ (kind == 'odd')
    b = b.reshape(NS, 2 * N)
    return b[:, 0::2].copy(), b[:, 1::2].copy()


def codes(p, c, w, ph):
    """Pattern code of each w-cell window starting at cells 5k + ph: bits p[i..i+w-1], c[i..i+w-1]."""
    k = np.zeros(p.shape, np.int64)
    for j in range(w):
        k = (k << 2) | (np.roll(p, -j, -1).astype(np.int64) << 1) | np.roll(c, -j, -1)
    return k[:, ph::BL]


def accuracy(ka, kb, tra, trb, nb):
    """Held-out accuracy of the plug-in likelihood-ratio classifier; ka, kb: (starts, windows) codes."""
    ca = np.bincount(ka[tra].ravel(), minlength=nb) + 0.5
    cb = np.bincount(kb[trb].ravel(), minlength=nb) + 0.5
    llr = np.log(ca / ca.sum()) - np.log(cb / cb.sum())
    ta, tb = ka[~tra], kb[~trb]
    acc_a = np.mean(llr[ta] > 0) + 0.5 * np.mean(llr[ta] == 0)
    acc_b = np.mean(llr[tb] < 0) + 0.5 * np.mean(llr[tb] == 0)
    return 0.5 * (acc_a + acc_b)


def memory(ke, ko):
    tr = np.zeros(NS, bool); tr[:NTR] = True
    return max(accuracy(ke[ph], ko[ph], tr, tr, 4 ** W) - 0.5 for ph in range(BL))


def null_band(ke, ko, rng):
    allk = [np.concatenate([ke[ph], ko[ph]]) for ph in range(BL)]
    out = []
    for _ in range(NSHUF):
        lab = rng.permutation(2 * NS) < NS; ia, ib = np.flatnonzero(lab), np.flatnonzero(~lab)
        tra = np.zeros(NS, bool); tra[:NTR] = True
        out.append(max(accuracy(allk[ph][ia], allk[ph][ib], tra, tra, 4 ** W) - 0.5 for ph in range(BL)))
    return float(np.percentile(out, 99))


def entropy(k, nb):
    q = np.bincount(k.ravel(), minlength=nb).astype(float); q = q[q > 0] / q.sum()
    return float(-(q * np.log2(q)).sum())


def deficit(pe, ce, pu, cu):
    return max(entropy(codes(pu, cu, BL, ph), 4 ** BL) - entropy(codes(pe, ce, BL, ph), 4 ** BL) for ph in range(BL))


def echo(tab, p0, c0):
    p, c = p0.copy(), c0.copy()
    for _ in range(TECHO): p, c = step(tab, p, c)
    c[:, N // 2] ^= 1
    for _ in range(TECHO): p, c = back(tab, p, c)
    blk = lambda p, c: (p + c).reshape(p.shape[0], N // BL, BL).sum(-1)
    return float(np.mean(blk(p, c) != blk(p0, c0)))


def damage(w, n=4096, T=512, seeds=32):
    tab = table(w); rng = np.random.default_rng([SEED, 99, w])
    p = rng.integers(0, 2, (seeds, n), dtype=np.uint8); c = rng.integers(0, 2, (seeds, n), dtype=np.uint8)
    q, e = p.copy(), c.copy(); e[:, n // 2] ^= 1
    for _ in range(T): p, c = step(tab, p, c); q, e = step(tab, q, e)
    return float(np.mean(c != e))


def measure(w, sset, S):
    tab = table(w); t0 = time.time()
    (pe, ce), (po, co), (pu, cu) = S
    m, d0 = {}, deficit(pe, ce, pu, cu)
    for t in range(TFIN + 1):
        if t in TIMES:
            ke = [codes(pe, ce, W, ph) for ph in range(BL)]; ko = [codes(po, co, W, ph) for ph in range(BL)]
            m[t] = memory(ke, ko)
        if t == TFIN: break
        pe, ce = step(tab, pe, ce); po, co = step(tab, po, co); pu, cu = step(tab, pu, cu)
    dT = deficit(pe, ce, pu, cu)
    out = dict(m={str(k): float(v) for k, v in m.items()}, A1=1 - 2 * m[TFIN], A3=1 - dT / d0, d0=d0, dT=dT,
               A2=echo(tab, *S[0]))
    if sset == 0:
        out['null99'] = null_band(ke, ko, np.random.default_rng([SEED, 7, w]))
    out['sec'] = time.time() - t0
    return out


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    rules = sorted(CONTROLS) + pilot_rules()
    S = {s: (starts('even', s), starts('odd', s), starts('unif', s)) for s in (0, 1)}
    res = {}
    path = os.path.join(outdir, 'pilot_rules.json')
    if os.path.exists(path): res = {int(k): v for k, v in json.load(open(path)).items()}
    for i, w in enumerate(rules):
        if w in res: continue
        r = dict(w=w, label=CONTROLS.get(w, 'pilot'), members=sorted(orbit(w)), linear=w in AFFINE, D=damage(w))
        r['setA'] = measure(w, 0, S[0]); r['setB'] = measure(w, 1, S[1])
        res[w] = r
        json.dump(res, open(path, 'w'))
        print(f'{i + 1}/{len(rules)} rule {w}: A1 {r["setA"]["A1"]:.3f} A2 {r["setA"]["A2"]:.3f} '
              f'A3 {r["setA"]["A3"]:.3f} D {r["D"]:.4f} ({r["setA"]["sec"] + r["setB"]["sec"]:.1f} s)', flush=True)
    return res


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'output/minimal_realization/EXPLORE-ARROW-PILOT')
