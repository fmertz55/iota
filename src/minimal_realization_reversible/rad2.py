"""Radius-r second-order reversible CA engine for FORM-002 (and its r = 1 validation).

x_{t+1}[i] = F(x_t[i-r..i+r]) XOR x_{t-1}[i]; F = bit idx of the rule number w, idx = sum_j x[i+j] << (r - j),
j = -r..r (leftmost cell most significant; r = 1 gives Wolfram's 4l + 2c + r). State (p, c) = (x_{t-1}, x_t).

Definitions follow the frozen radius-1 pipeline, generalized only where the radius enters:
- species: SPECIES-001 / break2.species acceptance (seeds of width <= 8 on both layers at every vacuum phase, ring 256,
  horizon 120, layer-t deviation width <= 8r at every tick; active vacuum (pv > 1): sub-light drift 2 < |d| < 120r - 4;
  exact orbit within 240 ticks on a 1024 ring, v != 0, |v| >= 1/8; distinct by orbit; narrowest seed kept);
- worlds, slots, touched, readout times: order2 (ring 32768, X0 16384, Delta >= 400 / 800, readouts +1600/2400/3200);
- readout: T5's exact version (clusters merge across gaps < 2r + 1, movers = exact-orbit clusters of width <= 16r,
  erased with a 2r margin; background = the remaining deviation, compared up to translation).
"""
import hashlib, math
from collections import Counter
from fractions import Fraction as Fr
import numpy as np

K, NS, TS, C0 = 8, 256, 120, 128
PMAX, VMIN, NORB, X0ORB = 240, Fr(1, 8), 1024, 400
N, X0 = 32768, 16384
DS = range(24, 88)
DMIN = (400, 800)
RT = (1600, 2400, 3200)


# ----------------------------------------------------------------------------- dynamics

def table(w, r):
    return np.array([(w >> k) & 1 for k in range(2 ** (2 * r + 1))], np.uint8)


def nidx(c, r):
    i = np.zeros(c.shape, np.uint16)
    for j in range(-r, r + 1):
        i = (i << 1) | np.roll(c, -j, axis=-1).astype(np.uint16)
    return i


def step(tab, r, p, c):
    return c, tab[nidx(c, r)] ^ p


def back(tab, r, p, c):
    return tab[nidx(p, r)] ^ c, p


def vac_seq(tab, n):
    top = len(tab) - 1; v = [0, 0]
    while len(v) < n + 2:
        v.append(int(tab[top if v[-1] else 0]) ^ v[-2])
    return v


def vperiod(tab):
    V = vac_seq(tab, 64); return next(k for k in range(1, 50) if (V[k], V[k + 1]) == (V[0], V[1]))


# ----------------------------------------------------------------------------- species

def seed_width(s):
    m = (s & ((1 << K) - 1)) | (s >> K); return m.bit_length() - ((m & -m).bit_length() - 1)


def accept(tab, r, k):
    V = vac_seq(tab, k + TS + 4); s = np.arange(1, 2 ** (2 * K), dtype=np.int64); WS = 8 * r
    p = np.full((s.size, NS), V[k], np.uint8); c = np.full((s.size, NS), V[k + 1], np.uint8)
    for j in range(K):
        p[:, C0 + j] ^= ((s >> j) & 1).astype(np.uint8); c[:, C0 + j] ^= ((s >> (K + j)) & 1).astype(np.uint8)
    ok = np.ones(s.size, bool); idx = np.arange(NS, dtype=np.int16)
    for t in range(TS + 1):
        d = c ^ V[k + t + 1]
        big = np.where(d, idx, -1).max(1); sm = np.where(d, idx, NS).min(1)
        ok &= d.any(1) & (big - sm + 1 <= WS)
        if t == 0: lo0 = sm.copy()
        if t < TS:
            p, c = p[ok], c[ok]; s, sm, big, lo0, ok = s[ok], sm[ok], big[ok], lo0[ok], ok[ok]
            p, c = step(tab, r, p, c)
    out = []
    for i in np.flatnonzero(ok):
        dp, dc = p[i] ^ V[k + TS], c[i] ^ V[k + TS + 1]
        on = np.flatnonzero(dp | dc); a, b = int(on.min()), int(on.max())
        out.append((int(s[i]), int(sm[i] - lo0[i]), (tuple(dp[a:b + 1].tolist()), tuple(dc[a:b + 1].tolist()))))
    return out


def orbit(tab, r, p, c, t0, V):
    def key(p, c, t):
        dp, dc = p ^ V[t], c ^ V[t + 1]
        on = [(i, 0) for i in np.flatnonzero(dp)] + [(i, 1) for i in np.flatnonzero(dc)]
        if not on: return None, None
        m = min(i for i, _ in on)
        return (V[t], V[t + 1], tuple(sorted((i - m, l) for i, l in on))), m
    k0, m0 = key(p, c, t0); seen = {k0}
    if k0 is None: return None
    for k in range(1, PMAX + 1):
        p, c = step(tab, r, p, c); kk, m = key(p, c, t0 + k)
        if kk is None: return None
        if kk == k0: return k, int(m - m0), frozenset(seen)
        seen.add(kk)
    return None


def orbit_of(tab, r, pat, t0):
    V = vac_seq(tab, t0 + PMAX + 8)
    p = np.full(NORB, V[t0], np.uint8); c = np.full(NORB, V[t0 + 1], np.uint8)
    p[X0ORB:X0ORB + len(pat[0])] ^= np.array(pat[0], np.uint8); c[X0ORB:X0ORB + len(pat[1])] ^= np.array(pat[1], np.uint8)
    return orbit(tab, r, p, c, t0, V)


def sid(sp): return hashlib.sha256(repr(sorted(sp)).encode()).hexdigest()[:16]


def species(w, r):
    """break2.species, generalized to radius r."""
    tab = table(w, r); pv = vperiod(tab); sp = {}; lim = 120 * r - 4
    for k in range(pv):
        orb = {}
        for s, dft, pat in accept(tab, r, k):
            if pv > 1 and not (2 < abs(dft) < lim): continue
            if pat not in orb: orb[pat] = orbit_of(tab, r, pat, k + TS)
            o = orb[pat]
            if o is None or o[1] == 0 or abs(Fr(o[1], o[0])) < VMIN: continue
            i = sid(o[2]); wd = seed_width(s)
            if i not in sp or (wd, k, s) < (sp[i]['width'], sp[i]['phase'], sp[i]['seed']):
                sp[i] = dict(id=i, v=str(Fr(o[1], o[0])), P=o[0], width=wd, phase=k, seed=s)
    return sorted(sp.values(), key=lambda x: (x['width'], x['phase'], x['seed']))


# ----------------------------------------------------------------------------- worlds

class Rule:
    def __init__(s, w, r, species):
        s.w, s.r = w, r; s.tab = table(w, r); s.V = vac_seq(s.tab, PMAX + 64); s.pv = vperiod(s.tab)
        s.sp = [dict(x, v=Fr(x['v'])) for x in species]; s.orb = {}
        s.gap, s.wmov, s.margin = 2 * r + 1, 16 * r, 2 * r

    def dev(s, o, tau, t, M=8192):
        assert (tau - o['phase']) % s.pv == 0
        V, k = s.V, o['phase']; p = np.full(M, V[k], np.uint8); c = np.full(M, V[k + 1], np.uint8); sd = o['seed']
        for j in range(K):
            p[M // 2 + j] ^= (sd >> j) & 1; c[M // 2 + j] ^= (sd >> (K + j)) & 1
        n = t - tau
        for _ in range(abs(n)): p, c = step(s.tab, s.r, p, c) if n > 0 else back(s.tab, s.r, p, c)
        ph = (k + n) % s.pv; dp = p ^ V[ph]; dc = c ^ V[ph + 1]
        on = np.flatnonzero(dp | dc); a, b = int(on.min()), int(on.max())
        if a < 50 or b > M - 50: raise ValueError('dev edge')
        return dp[a:b + 1].copy(), dc[a:b + 1].copy(), a - M // 2

    def world(s, objs, n=N):
        V = s.V; p = np.full(n, V[0], np.uint8); c = np.full(n, V[1], np.uint8); occ = np.zeros(n, bool)
        for o, tau, x in objs:
            dp, dc, off = s.dev(o, tau, 0); a = x + off
            if a < 64 or a + len(dp) > n - 64 or occ[a - 4:a + len(dp) + 4].any(): raise ValueError('placement')
            occ[a:a + len(dp)] = True; p[a:a + len(dp)] ^= dp; c[a:a + len(dc)] ^= dc
        return p, c

    def run(s, p, c, k):
        for _ in range(k): p, c = step(s.tab, s.r, p, c)
        return p, c

    def code(s, p, c, t):
        ph = t % s.pv; return ((p ^ s.V[ph]) | ((c ^ s.V[ph + 1]) << 1)).astype(np.uint8)

    def orbit_key(s, t, pat):
        """Exact orbit of an isolated two-layer pattern (code bytes) at time t: (key, shift) or None."""
        kk = (t % s.pv, pat)
        if kk not in s.orb:
            arr = np.frombuffer(pat, np.uint8); ph = t % s.pv
            o = orbit_of(s.tab, s.r, (tuple((arr & 1).tolist()), tuple(((arr >> 1) & 1).tolist())), ph)
            s.orb[kk] = None if o is None else (sid(o[2]), o[1])
        return s.orb[kk]

    def readout(s, p, c, t):
        """T5's exact readout: (mover multiset, background code array, mover list)."""
        code = s.code(p, c, t); n = len(code); nz = np.flatnonzero(code); bg = code.copy(); mv = []
        if len(nz):
            splits = np.flatnonzero(np.diff(nz) - 1 >= s.gap)
            segs = [[int(nz[a]), int(nz[b])] for a, b in zip([0] + list(splits + 1), list(splits) + [len(nz) - 1])]
            wrap = int(nz[0]) + n - int(nz[-1]) - 1
            if wrap < s.gap and len(segs) > 1: last = segs.pop(); segs[0] = [last[0], segs[0][1] + n]
            for a, b in segs:
                if b - a + 1 > s.wmov: continue
                ix = np.arange(a, b + 1) % n; o = s.orbit_key(t, code[ix].tobytes())
                if o is None or o[1] == 0: continue
                mass = int(np.sum(code[ix] & 1) + np.sum((code[ix] >> 1) & 1))
                mv.append((o[0], 1 if o[1] > 0 else -1, a % n, b % n, mass))
                bg[np.arange(a - s.margin, b + s.margin + 1) % n] = 0
        return Counter((m[0], m[1]) for m in mv), bg, mv

    def species_key(s, o):
        """Orbit key of a catalogued species (its seeded pattern at its phase)."""
        k = ('sp', o['id'])
        if k not in s.orb:
            p, c = s.world([(o, o['phase'], 4096)], n=8192)
            _, _, mv = s.readout(p, c, 0)
            s.orb[k] = mv[0][0] if len(mv) == 1 else None
        return s.orb[k]


def bg_equal(b1, b2):
    n1, n2 = np.count_nonzero(b1), np.count_nonzero(b2)
    if n1 != n2: return False
    if n1 == 0: return True
    return b1.tobytes() in (b2.tobytes() * 2)


def L_of(R, X):
    L0 = math.lcm(R.pv, X['P']); L = L0
    while (X['v'] * L).denominator != 1: L += L0
    return L


def grid(R, side):
    """order2.grid / Grid, unchanged enumeration order, materialized lazily."""
    Rd = sorted([o for o in R.sp if o['v'] * side > 0], key=lambda o: o['id'])
    pairs = [(Rd[i], Rd[j]) for i in range(len(Rd)) for j in range(i + 1, len(Rd))]
    blocks = []; off = 0
    for X in sorted([o for o in R.sp if o['v'] * side < 0], key=lambda o: o['id']):
        L = L_of(R, X); Ds = [L * math.ceil(m / L) for m in DMIN]; taus = [X['phase'] + m * R.pv for m in range(X['P'] // R.pv)]
        nn = len(pairs) * len(taus) * len(DS) * len(Ds); blocks.append((off, nn, X['id'], taus, Ds)); off += nn

    class G:
        def __len__(self): return off
        def __getitem__(self, g):
            for o_, n_, Xid, taus, Ds in blocks:
                if g < o_ + n_:
                    q = g - o_; De = Ds[q % len(Ds)]; q //= len(Ds); d = DS[q % len(DS)]; q //= len(DS)
                    return (Xid, q // len(taus), taus[q % len(taus)], d, De)
            raise IndexError(g)
    return G(), pairs


def case(R, X, tauX, al, be, d, Delta, side, slot_check=True):
    """order2.case with the exact readout. Returns readouts per order and touched flags."""
    sh = int(X['v'] * Delta); TT = [Delta + q for q in RT]
    s1 = lambda o: (o, o['phase'], X0 - side * d); s2 = lambda o: (o, o['phase'] + Delta, X0 - side * d + sh); tg = (X, tauX, X0)
    try:
        out = dict(d=d, Delta=Delta, tauX=tauX); fin = {}; reads = {}
        for nm, objs in (('AB', [tg, s1(al), s2(be)]), ('BA', [tg, s1(be), s2(al)])):
            p, c = R.world(objs); t = 0; reads[nm] = []
            for T in TT:
                p, c = R.run(p, c, T - t); t = T; reads[nm].append(R.readout(p, c, T)[:2])
                if T == TT[0]: fin[nm] = (p, c)
        ok = True
        if slot_check:
            for o in (al, be):
                pa, ca = R.run(*R.world([tg, s1(o)]), TT[0] - Delta); pb, cb = R.run(*R.world([tg, s2(o)]), TT[0])
                ok &= bool(np.array_equal(np.roll(pa, sh), pb) and np.array_equal(np.roll(ca, sh), cb))
        tch = {}
        for nm, (f, s_) in (('AB', (al, be)), ('BA', (be, al))):
            ps, cs = R.run(*R.world([tg, s1(f)]), TT[0]); dp, dc, off = R.dev(s_, s_['phase'] + Delta, TT[0])
            a = X0 - side * d + sh + off; ps = ps.copy(); cs = cs.copy(); ps[a:a + len(dp)] ^= dp; cs[a:a + len(dc)] ^= dc
            P, C = fin[nm]; tch[nm] = not (np.array_equal(ps, P) and np.array_equal(cs, C))
        per = []
        for (ma, ba), (mb, bb) in zip(reads['AB'], reads['BA']):
            mvd = ma != mb; bgd = not bg_equal(ba, bb)
            per.append(dict(order=mvd or bgd, bg_only=bgd and not mvd, both=bgd and mvd, mov_only=mvd and not bgd,
                            bg_any=bool(ba.any() or bb.any())))
        cl = {k: all(q[k] for q in per) for k in ('order', 'bg_only', 'both', 'mov_only')}
        cl['order_any'] = any(q['order'] for q in per); cl['bg_ever'] = any(q['bg_any'] for q in per)
        out.update(valid=ok, slot_ok=ok, touched=tch, c=cl)
    except ValueError as e:
        out = dict(d=d, Delta=Delta, tauX=tauX, valid=False, slot_ok=True, err=str(e))
    return out


def single(R, X, tau, al, d, side, T):
    """Single collision X + alpha at T: (e_sp, e_v2) as BREAK-001/002 define them, exact readout."""
    p, c = R.run(*R.world([(X, tau, X0), (al, al['phase'], X0 - side * d)]), T)
    mvc, bg, mv = R.readout(p, c, T)
    want = Counter([(R.species_key(X), 1 if X['v'] > 0 else -1), (R.species_key(al), 1 if al['v'] > 0 else -1)])
    e_sp = mvc == want
    if bg.any(): return e_sp, False
    m = {1: 0, -1: 0}
    for _, dr, _, _, mass in mv: m[dr] += mass
    ref = {1: 0, -1: 0}
    for o, x, t0 in ((X, X0, tau), (al, X0 - side * d, al['phase'])):
        pf, cf = R.run(*R.world([(o, t0, x)]), T); _, _, mvf = R.readout(pf, cf, T)
        for _, dr, _, _, mass in mvf: ref[dr] += mass
    return e_sp, m == ref
