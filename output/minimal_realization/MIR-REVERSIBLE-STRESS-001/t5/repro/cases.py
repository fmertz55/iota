"""Case runner for ORDER (AB/BA), ORDER-003 timing + read-back, and elasticity v2."""
import json
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, "/home/claude/t5/repro")
from core import Rule, X0, N_RING, compare, mover_ms  # noqa: E402

INPUTS = json.load(open("/home/claude/t5/inputs.json"))
_RULES = {}


def get_rule(lab):
    if lab not in _RULES:
        r = INPUTS["rules"][lab]
        _RULES[lab] = Rule(lab, r["wolfram"], r["species"])
    return _RULES[lab]


def sgn(x):
    return (x > 0) - (x < 0)


def slots(R, case, o_id, k):
    """Slot k (1, 2, 3) position for reader o: (tau, x)."""
    sp = R.species[o_id]
    X = R.species[case["X"]]
    side = case["side"]
    D = case["Delta"]
    gx = X["v"] * D
    assert gx.denominator == 1, (case, gx)
    gx = int(gx)
    x1 = X0 - side * case["d"]
    return (sp["phase"] + (k - 1) * D, x1 + (k - 1) * gx)


def obj(o_id, slot):
    return (o_id, slot[0], slot[1])


def species_key(R, sid):
    """Orbit key of a species (from its seeded state)."""
    sp = R.species[sid]
    p, c = R.seeded_state(sp, sp["phase"], 500, 1024)
    code = R.devcode(p, c, sp["phase"])
    nz = np.flatnonzero(code)
    orb = R.orbit_test(sp["phase"], code[nz[0]:nz[-1] + 1].tobytes())
    return orb["key"]


def reader_rel(R, C, F):
    """Spacetime displacement of reader cluster C relative to its free flight cluster F
    (same time, same species). Returns (j, delta) with j in [0,P): C = Phi_j(F) translated by delta;
    also the simple leftmost-cell difference."""
    orbF = F["orb"]
    for j, (pat, off) in enumerate(orbF["states"]):
        if j % R.pv == 0 and pat == C["pat"]:
            return (j, C["start"] - ((F["start"] + off) % N_RING)), C["start"] - F["start"]
    raise RuntimeError("reader cluster not on free orbit")


def norm_delta(x):
    x = x % N_RING
    return x - N_RING if x > N_RING // 2 else x


def run_case(case):
    R = get_rule(case["rule"])
    side = case["side"]
    D = case["Delta"]
    X = R.species[case["X"]]
    A = R.species[case["alpha"]]
    B = R.species[case["beta"]]
    res = dict(case=case["case"], rule=case["rule"], kind=case["kind"])
    try:
        assert sgn(X["v"]) == -side, "X direction"
        assert sgn(A["v"]) == side and sgn(B["v"]) == side, "reader direction"
        assert case["alpha"] != case["beta"]
        assert (case["tauX"] - X["phase"]) % R.pv == 0
        Xo = (case["X"], case["tauX"], X0)
        sA1, sA2 = slots(R, case, case["alpha"], 1), slots(R, case, case["alpha"], 2)
        sB1, sB2 = slots(R, case, case["beta"], 1), slots(R, case, case["beta"], 2)
        AB = [Xo, obj(case["alpha"], sA1), obj(case["beta"], sB2)]
        BA = [Xo, obj(case["beta"], sB1), obj(case["alpha"], sA2)]
        T1 = [D + 1600, D + 2400, D + 3200]
        readback = case["kind"] == "order+readback"
        T2 = [2 * D + 1600, 2 * D + 2400, 2 * D + 3200]
        tAB = T1 + ([T2[0]] if readback else [])
        wAB, okAB, mdAB = R.run(AB, tAB)
        wBA, okBA, mdBA = R.run(BA, tAB)
        res["min_dist"] = min(mdAB, mdBA)
        if not (okAB and okBA):
            res.update(valid=False, err="placement")
            return res
        res["valid"] = True
        # touched
        wS1A, _, _ = R.run([Xo, obj(case["alpha"], sA1)], [T1[0]])
        wS1B, _, _ = R.run([Xo, obj(case["beta"], sB1)], [T1[0]])
        fA1, _, _ = R.run([obj(case["alpha"], sA1)], T1)
        fA2, _, _ = R.run([obj(case["alpha"], sA2)], T1)
        fB1, _, _ = R.run([obj(case["beta"], sB1)], T1)
        fB2, _, _ = R.run([obj(case["beta"], sB2)], T1)
        t0 = T1[0]
        touched_AB = not np.array_equal(wAB[t0], wS1A[t0] ^ fB2[t0])
        touched_BA = not np.array_equal(wBA[t0], wS1B[t0] ^ fA2[t0])
        res["touched_AB"] = bool(touched_AB)
        res["touched_BA"] = bool(touched_BA)
        res["touched"] = bool(touched_AB and touched_BA)
        # classes at the readouts
        cmp = []
        anAB, anBA = {}, {}
        for T in T1:
            anAB[T] = R.analyze(wAB[T], T)
            anBA[T] = R.analyze(wBA[T], T)
            cmp.append(compare(anAB[T], anBA[T]))
        res["differ"] = [c["differ"] for c in cmp]
        res["bg_only"] = [c["bg_only"] for c in cmp]
        res["movers_eq"] = [c["movers_eq"] for c in cmp]
        res["bg_present"] = [[c["bg1"], c["bg2"]] for c in cmp]
        res["order_persistent"] = all(res["differ"])
        res["bg_only_persistent"] = all(res["bg_only"])
        res["order_any"] = any(res["differ"])
        res["written_persistent"] = all(c["bg1"] and c["bg2"] and not c["bg_eq"] for c in cmp)
        res["gate_persistent"] = all(c["bg1"] != c["bg2"] for c in cmp)
        res["n_movers"] = [[len(anAB[T]["movers"]), len(anBA[T]["movers"])] for T in T1]
        res["info"] = [[anAB[T]["info"], anBA[T]["info"]] for T in T1]
        # ---------------- Part T timing (computed for every case)
        kA = species_key(R, case["alpha"])
        kB = species_key(R, case["beta"])
        tdir_ok, rstat, rstat_simple = [], [], []
        tdir_strict = []
        for T in T1:
            a, b = anAB[T], anBA[T]
            ta = sorted((m["key"], m["start"]) for m in a["movers"] if m["dir"] == -side)
            tb = sorted((m["key"], m["start"]) for m in b["movers"] if m["dir"] == -side)
            tdir_ok.append(ta == tb)
            tas = sorted((m["key"], m["start"], m["pat"]) for m in a["movers"] if m["dir"] == -side)
            tbs = sorted((m["key"], m["start"], m["pat"]) for m in b["movers"] if m["dir"] == -side)
            tdir_strict.append(tas == tbs)
            ra = [m for m in a["movers"] if m["dir"] == side]
            rb = [m for m in b["movers"] if m["dir"] == side]
            if len(ra) == 0 and len(rb) == 0:
                rstat.append("none"); rstat_simple.append("none"); continue
            okset = lambda L: len(L) == 2 and sorted(m["key"] for m in L) == sorted([kA, kB])
            if not (okset(ra) and okset(rb)):
                rstat.append("unassessable"); rstat_simple.append("unassessable"); continue
            def free_cluster(fw):
                an = R.analyze(fw[T], T)
                assert len(an["movers"]) == 1 and not np.any(an["bg"]), "free flight not a single mover"
                return an["movers"][0]
            FA1, FA2, FB1, FB2 = (free_cluster(fA1), free_cluster(fA2), free_cluster(fB1), free_cluster(fB2))
            assert FA1["key"] == kA and FB1["key"] == kB
            CA_ab = [m for m in ra if m["key"] == kA][0]
            CB_ab = [m for m in ra if m["key"] == kB][0]
            CA_ba = [m for m in rb if m["key"] == kA][0]
            CB_ba = [m for m in rb if m["key"] == kB][0]
            dA_ab, sA_ab = reader_rel(R, CA_ab, FA1)   # alpha in slot 1 in AB
            dA_ba, sA_ba = reader_rel(R, CA_ba, FA2)   # alpha in slot 2 in BA
            dB_ab, sB_ab = reader_rel(R, CB_ab, FB2)   # beta in slot 2 in AB
            dB_ba, sB_ba = reader_rel(R, CB_ba, FB1)   # beta in slot 1 in BA
            nd = lambda t: (t[0], norm_delta(t[1]))
            eq = nd(dA_ab) == nd(dA_ba) and nd(dB_ab) == nd(dB_ba)
            eqs = norm_delta(sA_ab) == norm_delta(sA_ba) and norm_delta(sB_ab) == norm_delta(sB_ba)
            rstat.append("equal" if eq else "differ")
            rstat_simple.append("equal" if eqs else "differ")
        res["tdir_ok"] = tdir_ok
        res["tdir_strict_ok"] = tdir_strict
        res["reader_timing"] = rstat
        res["reader_timing_simple"] = rstat_simple
        res["timing_ok"] = all(tdir_ok) and all(s == "equal" for s in rstat)
        res["timing_ok_none_counts"] = all(tdir_ok) and all(s in ("equal", "none") for s in rstat)
        res["timing_ok_simple"] = all(tdir_ok) and all(s == "equal" for s in rstat_simple)
        # ---------------- Part R read-back
        if readback:
            rb = {}
            rbd = {}
            for gid, g in R.species.items():
                if sgn(g["v"]) != side:
                    continue
                sG3 = slots(R, case, gid, 3)
                ABg = AB + [obj(gid, sG3)]
                BAg = BA + [obj(gid, sG3)]
                wABg, ok1, md1 = R.run(ABg, T2)
                wBAg, ok2, md2 = R.run(BAg, T2)
                if not (ok1 and ok2):
                    rb[gid] = False
                    rbd[gid] = dict(valid=False, err="placement", min_dist=min(md1, md2))
                    continue
                fG, _, _ = R.run([obj(gid, sG3)], [T2[0]])
                tg_ab = not np.array_equal(wABg[T2[0]], wAB[T2[0]] ^ fG[T2[0]])
                tg_ba = not np.array_equal(wBAg[T2[0]], wBA[T2[0]] ^ fG[T2[0]])
                mdiff = []
                for T in T2:
                    a = R.analyze(wABg[T], T)
                    b = R.analyze(wBAg[T], T)
                    mdiff.append(mover_ms(a) != mover_ms(b))
                rb[gid] = bool(tg_ab and tg_ba and all(mdiff))
                rbd[gid] = dict(valid=True, touched_AB=bool(tg_ab), touched_BA=bool(tg_ba), mover_differ=mdiff)
            res["readback_by_gamma"] = rb
            res["readback_detail"] = rbd
            res["readback_any"] = any(rb.values())
    except Exception as e:  # report, never hide
        import traceback
        res.update(valid=False, err="exception: %r" % (e,), tb=traceback.format_exc())
    return res


def run_elastic(col):
    R = get_rule(col["rule"])
    side = col["side"]
    X = R.species[col["X"]]
    A = R.species[col["alpha"]]
    T = col["T"]
    out = dict(rule=col["rule"])
    try:
        assert sgn(X["v"]) == -side and sgn(A["v"]) == side
        Xo = (col["X"], col["tauX"], X0)
        Ao = (col["alpha"], A["phase"], X0 - side * col["d"])
        w, ok, md = R.run([Xo, Ao], [T])
        out["min_dist"] = md
        if not ok:
            out.update(valid=False, err="placement")
            return out
        out["valid"] = True
        fx, _, _ = R.run([Xo], [T])
        fa, _, _ = R.run([Ao], [T])
        mass = lambda code: int(np.sum(code & 1) + np.sum((code >> 1) & 1))
        massU = lambda code: int(np.count_nonzero(code))
        an = R.analyze(w[T], T)
        bg = bool(np.any(an["bg"]))
        mX = sum(m["mass"] for m in an["movers"] if m["dir"] == -side)
        mA = sum(m["mass"] for m in an["movers"] if m["dir"] == side)
        # union-count variant (cells deviating in either layer)
        def umass(d):
            s = 0
            for m in an["movers"]:
                if m["dir"] == d:
                    s += int(np.count_nonzero(np.frombuffer(m["pat"], dtype=np.uint8)))
            return s
        out["elastic"] = (not bg) and mX == mass(fx[T]) and mA == mass(fa[T])
        out["elastic_union"] = (not bg) and umass(-side) == massU(fx[T]) and umass(side) == massU(fa[T])
        out["bg"] = bg
    except Exception as e:
        import traceback
        out.update(valid=False, err="exception: %r" % (e,), tb=traceback.format_exc())
    return out
