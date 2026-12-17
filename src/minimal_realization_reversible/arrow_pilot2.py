"""MIR-REVERSIBLE-ARROW-001 design pilot 2: drift (handedness) memory. Spec:
docs/ICP_MIR_REVERSIBLE_ARROW_001_PILOT2_SPEC.md. Imports pilot 1's engine (arrow_pilot.py) unchanged.
Usage: arrow_pilot2.py [outdir]   (default output/minimal_realization/EXPLORE-ARROW-PILOT; reads pilot_rules.json for D)
"""
import itertools, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arrow_pilot import (SEED, N, TIMES, TFIN, W, NS, NTR, NSHUF, CONTROLS, AFFINE, orbit, pilot_rules, table, step,
                         accuracy)

EPS = 0.25
KQ = 4                                   # window size for handed-charge diagnostic


def drift_starts(side, sset):
    rng = np.random.default_rng([SEED, 20, sset, side == 'L'])
    p = rng.integers(0, 2, (NS, N), dtype=np.uint8)
    n = (rng.random((NS, N)) < EPS).astype(np.uint8)
    c = np.roll(p, 1 if side == 'R' else -1, -1) ^ n      # R: c[i] = p[i-1] ^ n;  L: c[i] = p[i+1] ^ n
    return p, c


def codes_all(p, c, w):
    k = np.zeros(p.shape, np.int64)
    for j in range(w):
        k = (k << 2) | (np.roll(p, -j, -1).astype(np.int64) << 1) | np.roll(c, -j, -1)
    return k


def memory_all(kr, kl):
    tr = np.zeros(NS, bool); tr[:NTR] = True
    return accuracy(kr, kl, tr, tr, 4 ** W) - 0.5


def null_band_all(kr, kl, rng):
    allk = np.concatenate([kr, kl]); out = []
    tra = np.zeros(NS, bool); tra[:NTR] = True
    for _ in range(NSHUF):
        lab = rng.permutation(2 * NS) < NS
        out.append(accuracy(allk[lab], allk[~lab], tra, tra, 4 ** W) - 0.5)
    return float(np.percentile(out, 99))


def measure2(w, sset, S):
    tab = table(w); t0 = time.time(); (pr, cr), (pl, cl) = S; m = {}
    for t in range(TFIN + 1):
        if t in TIMES:
            kr, kl = codes_all(pr, cr, W), codes_all(pl, cl, W); m[t] = memory_all(kr, kl)
        if t == TFIN: break
        pr, cr = step(tab, pr, cr); pl, cl = step(tab, pl, cl)
    out = dict(m={str(k): float(v) for k, v in m.items()}, A4=1 - m[TFIN] / m[0])
    if sset == 0: out['null99'] = null_band_all(kr, kl, np.random.default_rng([SEED, 21, w]))
    out['sec'] = time.time() - t0
    return out


def window_freq(side, k=KQ):
    """Exact frequency of the k-cell two-layer pattern (code = code*4 + 2p + c, left to right) under E_R or E_L."""
    f = np.zeros(4 ** k); off = 1 if side == 'R' else -1
    for pb in itertools.product((0, 1), repeat=k + 2):          # p[i-1 .. i+k]
        P = {i - 1: pb[i] for i in range(k + 2)}
        for nb in itertools.product((0, 1), repeat=k):
            pr = np.prod([EPS if b else 1 - EPS for b in nb]) / 2 ** (k + 2)
            code = 0
            for j in range(k):
                code = code * 4 + 2 * P[j] + (P[j - off] ^ nb[j])
            f[code] += pr
    return f


def conserved_basis(w, k=KQ, seed=0):
    tab = table(w); rng = np.random.default_rng([SEED, 22, w, seed]); rows = []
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
    _, s, vt = np.linalg.svd(np.array(rows, float))
    rank = int(np.sum(s > 1e-8 * s[0]))
    return vt[rank:]                                            # rows span the conserved densities (trivial ones too)


def handed_charge(w, dvec):
    B = conserved_basis(w)
    proj = float(np.linalg.norm(B @ dvec)) if len(B) else 0.0
    return dict(n_conserved=int(len(B)), handed_proj=proj, handed=proj > 1e-8)


def main(outdir):
    rules = sorted(CONTROLS) + pilot_rules()
    p1 = {int(k): v for k, v in json.load(open(os.path.join(outdir, 'pilot_rules.json'))).items()}
    S = {s: (drift_starts('R', s), drift_starts('L', s)) for s in (0, 1)}
    dvec = window_freq('R') - window_freq('L')
    path = os.path.join(outdir, 'pilot2_rules.json'); res = {}
    if os.path.exists(path): res = {int(k): v for k, v in json.load(open(path)).items()}
    for i, w in enumerate(rules):
        if w in res: continue
        r = dict(w=w, label=CONTROLS.get(w, 'pilot'), members=sorted(orbit(w)), linear=w in AFFINE, D=p1[w]['D'])
        r.update(handed_charge(w, dvec))
        r['setA'] = measure2(w, 0, S[0]); r['setB'] = measure2(w, 1, S[1])
        res[w] = r; json.dump(res, open(path, 'w'), default=float)
        print(f'{i + 1}/{len(rules)} rule {w}: A4 {r["setA"]["A4"]:.3f}/{r["setB"]["A4"]:.3f} handed {r["handed"]} '
              f'D {r["D"]:.4f}', flush=True)
    return res


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'output/minimal_realization/EXPLORE-ARROW-PILOT')
