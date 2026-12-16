"""FORM-002 rule family: RCA54 (second-order 250) embedded at radius 2, with 1 or 2 of its 32 table bits flipped.
All 32 single flips plus 96 double flips drawn with seed 20261216. Symmetry classes: mirror (reverse the 5-cell
neighbourhood) and complement (F(x) -> F(not x)). Usage: fam2.py feas  (testable count, outcome-free)"""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path
import numpy as np
ROOT = Path(os.environ.get('IOTA_ROOT', Path(__file__).resolve().parents[2])); sys.path.insert(0, str(ROOT / 'src'))
import minimal_realization_reversible.rad2 as R2
SEED, R = 20261216, 2
NB = 2 ** (2 * R + 1)


def embed(w1):
    return sum(((w1 >> ((i >> 1) & 7)) & 1) << i for i in range(NB))


BASE = embed(250)


def mirror(w): return sum(((w >> i) & 1) << int(format(i, '05b')[::-1], 2) for i in range(NB))
def comp(w): return sum(((w >> (NB - 1 - i)) & 1) << i for i in range(NB))
def sym_class(w): return min({w, mirror(w), comp(w), mirror(comp(w))})


def family():
    singles = [BASE ^ (1 << a) for a in range(NB)]
    pairs = list(combinations(range(NB), 2)); rng = np.random.default_rng(SEED)
    doubles = [BASE ^ (1 << pairs[i][0]) ^ (1 << pairs[i][1]) for i in sorted(rng.choice(len(pairs), 96, replace=False))]
    return singles + doubles


def probe(w):
    t = time.time(); sp = R2.species(w, R); Rr = R2.Rule(w, R, sp); out = {}
    for side in (1, -1):
        G, pairs = R2.grid(Rr, side); out[side] = (len(G) if pairs else 0, len(pairs))
    return dict(w=w, n_sp=len(sp), sides=out, pv=Rr.pv, secs=round(time.time() - t, 1), species=sp)


if __name__ == '__main__' and sys.argv[1:] == ['feas']:
    fam = family(); assert len(set(fam)) == 128
    with ProcessPoolExecutor(int(os.environ.get('W', '2'))) as ex: res = list(ex.map(probe, fam))
    T = [r for r in res if r['sides'][1][0] > 0 and r['sides'][-1][0] > 0]
    print(json.dumps(dict(n_rules=len(fam), n_classes=len({sym_class(w) for w in fam}), testable_rules=len(T),
                          testable_classes=len({sym_class(r['w']) for r in T}),
                          per_rule=[{k: r[k] for k in ('w', 'n_sp', 'sides', 'pv', 'secs')} for r in res])))
    out = ROOT / 'output/minimal_realization/MIR-REVERSIBLE-FORM-002-feasibility.json'
    out.write_text(json.dumps(dict(res=res), default=str))
