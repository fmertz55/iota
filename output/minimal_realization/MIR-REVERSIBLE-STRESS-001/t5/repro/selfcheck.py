import json, sys, numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/t5/repro')
from core import Rule
d = json.load(open('/home/claude/t5/inputs.json'))
out = {}
bad = []
for lab, r in d['rules'].items():
    R = Rule(lab, r['wolfram'], r['species'])
    keys = {}
    for sid, sp in R.species.items():
        p, c = R.seeded_state(sp, sp['phase'], 500, 1024)
        code = R.devcode(p, c, sp['phase'])
        nz = np.flatnonzero(code)
        pat = code[nz[0]:nz[-1]+1].tobytes()
        orb = R.orbit_test(sp['phase'], pat)
        if orb is None:
            bad.append((lab, sid, 'not orbit')); continue
        v = Fraction(orb['shift'], orb['P'])
        ok = (v == sp['v'] and orb['P'] == sp['P'])
        if not ok: bad.append((lab, sid, 'v', str(v), 'P', orb['P'], 'stated', str(sp['v']), sp['P']))
        keys.setdefault(orb['key'], []).append(sid)
    dup = {k: v for k, v in keys.items() if len(v) > 1}
    out[lab] = dict(w=R.w, pv=R.pv, V=R.V[:R.pv+2], n=len(R.species), distinct_orbits=len(keys), dup=dup)
    print(lab, out[lab])
print('BAD', len(bad)); [print(b) for b in bad]
json.dump(dict(rules=out, bad=bad), open('/home/claude/t5/repro/selfcheck.json', 'w'), indent=1)
