"""Independent reproduction core (T5). Written from the definitions only.

Second-order reversible CA: x_{t+1}[i] = f(x_t[i-1], x_t[i], x_t[i+1]) XOR x_{t-1}[i],
f(l,c,r) = bit (4l+2c+r) of the Wolfram number. State (p, c) = (x_{t-1}, x_t).
"""
import ctypes
import hashlib
import os
from collections import Counter
from fractions import Fraction

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_LIB = ctypes.CDLL(os.path.join(_HERE, "libca.so"))
_LIB.evolve.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int,
                        ctypes.c_int, ctypes.c_int]
_LIB.evolve.restype = None

N_RING = 32768
X0 = 16384
ORBIT_RING = 1024
ORBIT_HORIZON = 240
WMOV = 16
MERGE_GAP = 3        # runs separated by fewer than 3 vacuum cells are merged
MARGIN = 2           # erase margin around movers
PLACE_MIN = 4        # extents "within 4 cells" -> invalid (see NOTES: distance <= 4)


def evolve(p, c, steps, w, backward=False):
    """In place evolution of contiguous uint8 arrays p, c."""
    if steps <= 0:
        return
    assert p.dtype == np.uint8 and c.dtype == np.uint8
    assert p.flags.c_contiguous and c.flags.c_contiguous
    _LIB.evolve(p.ctypes.data, c.ctypes.data, len(p), int(steps), int(w), 1 if backward else 0)


def frac(s):
    return Fraction(s)


class Rule:
    def __init__(self, label, w, species):
        self.label = label
        self.w = int(w)
        f0 = self.w & 1           # f(0,0,0)
        f1 = (self.w >> 7) & 1    # f(1,1,1)
        V = [0, 0]
        while True:
            V.append((f1 if V[-1] else f0) ^ V[-2])
            # period = smallest k>=1 with (V[k], V[k+1]) == (0, 0)
            n = len(V)
            if n >= 3 and V[n - 2] == 0 and V[n - 1] == 0 and n - 2 >= 1:
                self.pv = n - 2
                break
        # extend V so V[k+1] always exists for k < pv (and a bit more)
        while len(V) < 3 * self.pv + 4:
            V.append((f1 if V[-1] else f0) ^ V[-2])
        self.V = V
        self.species = {}
        for s in species:
            self.species[s["id"]] = dict(id=s["id"], seed=int(s["seed"]), phase=int(s["phase"]),
                                         v=frac(s["v"]), P=int(s["P"]))
        self.orbit_cache = {}
        self.obj_cache = {}

    # ------------------------------------------------------------------ vacuum
    def vac(self, t):
        k = t % self.pv
        return self.V[k], self.V[k + 1]

    def devcode(self, p, c, t):
        vp, vc = self.vac(t)
        return ((p ^ vp) | ((c ^ vc) << 1)).astype(np.uint8)

    # ------------------------------------------------------------ objects
    def seeded_state(self, sp, tau, x, N):
        assert (tau - sp["phase"]) % self.pv == 0, (tau, sp)
        k = sp["phase"]
        # vacuum at time tau: V[tau mod pv]; species phase k: (V[k], V[k+1]); equal since tau = k mod pv
        vp, vc = self.V[k], self.V[k + 1]
        assert (vp, vc) == self.vac(tau)
        p = np.full(N, vp, dtype=np.uint8)
        c = np.full(N, vc, dtype=np.uint8)
        s = sp["seed"]
        for j in range(8):
            if (s >> j) & 1:
                p[(x + j) % N] ^= 1
            if (s >> (8 + j)) & 1:
                c[(x + j) % N] ^= 1
        return p, c

    def object_dev0(self, sp_id, tau, x, N=N_RING):
        """Deviation (code array) at time 0 of species sp_id seeded at time tau at position x."""
        key = (sp_id, tau, N)
        if key not in self.obj_cache:
            sp = self.species[sp_id]
            ref = N // 2
            p, c = self.seeded_state(sp, tau, ref, N)
            evolve(p, c, tau, self.w, backward=True)
            code = self.devcode(p, c, 0)
            self.obj_cache[key] = code
            if len(self.obj_cache) > 400:
                self.obj_cache.pop(next(iter(self.obj_cache)))
        code = self.obj_cache[key]
        return np.roll(code, x - N // 2)

    def build_world(self, objects, N=N_RING):
        """objects: list of (sp_id, tau, x). Returns (p, c, ok, min_dist)."""
        devs = []
        exts = []
        for (sid, tau, x) in objects:
            code = self.object_dev0(sid, tau, x, N)
            nz = np.flatnonzero(code)
            assert len(nz) > 0
            lo, hi = int(nz[0]), int(nz[-1])
            if hi - lo > N // 2:
                raise RuntimeError("object deviation wraps the ring")
            devs.append(code)
            exts.append((lo, hi))
        min_dist = None
        for i in range(len(exts)):
            for j in range(i + 1, len(exts)):
                a, b = exts[i], exts[j]
                if a[1] < b[0]:
                    dd = b[0] - a[1]
                elif b[1] < a[0]:
                    dd = a[0] - b[1]
                else:
                    dd = 0
                min_dist = dd if min_dist is None else min(min_dist, dd)
        ok = (min_dist is None) or (min_dist > PLACE_MIN)
        tot = np.zeros(N, dtype=np.uint8)
        for code in devs:
            tot ^= code
        p = (tot & 1) ^ np.uint8(self.V[0])
        c = ((tot >> 1) & 1) ^ np.uint8(self.V[1])
        return np.ascontiguousarray(p, dtype=np.uint8), np.ascontiguousarray(c, dtype=np.uint8), ok, min_dist

    def run(self, objects, times, N=N_RING):
        """Build world at time 0, evolve forward, return dict t -> code array, plus validity."""
        p, c, ok, md = self.build_world(objects, N)
        out = {}
        t = 0
        for T in sorted(set(times)):
            evolve(p, c, T - t, self.w)
            t = T
            out[T] = self.devcode(p, c, T)
        return out, ok, md

    # ------------------------------------------------------------ orbits
    def orbit_test(self, phase, pat):
        """pat: bytes of code values (trimmed: first and last are nonzero), at vacuum phase `phase`.
        Returns None if not an exact orbit within 240 ticks, else dict(shift, P, key, states)
        where states[t] = (pattern bytes, start offset relative to initial start) for t in 0..P-1."""
        key = (phase % self.pv, pat)
        if key in self.orbit_cache:
            return self.orbit_cache[key]
        M = ORBIT_RING
        arr = np.frombuffer(pat, dtype=np.uint8)
        L = len(arr)
        o = M // 2 - L // 2
        vp, vc = self.vac(phase)
        p = np.full(M, vp, dtype=np.uint8)
        c = np.full(M, vc, dtype=np.uint8)
        p[o:o + L] ^= (arr & 1)
        c[o:o + L] ^= ((arr >> 1) & 1)
        npat = int(np.count_nonzero(arr))
        states = [(pat, 0)]
        res = None
        for t in range(1, ORBIT_HORIZON + 1):
            evolve(p, c, 1, self.w)
            code = self.devcode(p, c, phase + t)
            nz = np.flatnonzero(code)
            if len(nz) == 0:
                st = (b"", None)
            else:
                st = (code[nz[0]:nz[-1] + 1].tobytes(), int(nz[0]) - o)
            if t % self.pv == 0 and len(nz) == npat and st[0] == pat:
                shift = st[1]
                okey_set = sorted(set(((phase + tt) % self.pv, s[0]) for tt, s in enumerate(states)))
                h = hashlib.sha1(repr(okey_set).encode()).hexdigest()[:16]
                res = dict(shift=shift, P=t, key=h, states=states)
                break
            states.append(st)
            if len(nz) and (nz[0] < 4 or nz[-1] > M - 5):
                break
        self.orbit_cache[key] = res
        return res

    # ------------------------------------------------------------ readout
    def analyze(self, code, T):
        """Clusters, movers, background. Returns dict."""
        N = len(code)
        nz = np.flatnonzero(code)
        movers = []
        bg = code.copy()
        info = dict(n_clusters=0, n_osc=0, n_wide=0, n_nonorbit=0)
        if len(nz) == 0:
            return dict(movers=movers, bg=bg, info=info)
        gaps = np.diff(nz) - 1
        wrapgap = int(nz[0]) + N - int(nz[-1]) - 1
        splits = np.flatnonzero(gaps >= MERGE_GAP)
        segs = []
        starts = [0] + list(splits + 1)
        ends = list(splits) + [len(nz) - 1]
        for s_i, e_i in zip(starts, ends):
            segs.append([int(nz[s_i]), int(nz[e_i])])
        if wrapgap < MERGE_GAP and len(segs) > 1:
            last = segs.pop()
            segs[0] = [last[0], segs[0][1] + N]
        elif wrapgap < MERGE_GAP and len(segs) == 1:
            segs[0] = [0, N - 1]  # degenerate: fills ring
        info["n_clusters"] = len(segs)
        for (a, b) in segs:
            width = b - a + 1
            if width > WMOV:
                info["n_wide"] += 1
                continue
            idx = np.arange(a, b + 1) % N
            pat = code[idx].tobytes()
            orb = self.orbit_test(T, pat)
            if orb is None:
                info["n_nonorbit"] += 1
                continue
            if orb["shift"] == 0:
                info["n_osc"] += 1
                continue
            mass = int(np.sum(code[idx] & 1) + np.sum((code[idx] >> 1) & 1))
            movers.append(dict(key=orb["key"], dir=1 if orb["shift"] > 0 else -1, start=a % N,
                               pat=pat, mass=mass, orb=orb))
            er = np.arange(a - MARGIN, b + MARGIN + 1) % N
            bg[er] = 0
        return dict(movers=movers, bg=bg, info=info)


def mover_ms(an):
    return Counter((m["key"], m["dir"]) for m in an["movers"])


def bg_equal(b1, b2):
    n1 = np.count_nonzero(b1)
    n2 = np.count_nonzero(b2)
    if n1 != n2:
        return False
    if n1 == 0:
        return True
    a = b1.tobytes()
    bb = b2.tobytes()
    return a in (bb + bb)


def compare(an1, an2):
    meq = mover_ms(an1) == mover_ms(an2)
    beq = bg_equal(an1["bg"], an2["bg"])
    return dict(movers_eq=meq, bg_eq=beq, differ=(not meq) or (not beq), bg_only=meq and not beq,
                bg1=bool(np.any(an1["bg"])), bg2=bool(np.any(an2["bg"])))
