import json
from collections import Counter, defaultdict
R = json.load(open('raw_cases.json'))
E = json.load(open('raw_elastic.json'))
sc = json.load(open('selfcheck.json'))
cases = []
for r in R:
    o = dict(case=r['case'], rule=r['rule'], kind=r['kind'], valid=r['valid'])
    if not r['valid']:
        o['err'] = r.get('err'); cases.append(o); continue
    for k in ['touched_AB', 'touched_BA', 'touched', 'order_persistent', 'bg_only_persistent', 'order_any',
              'written_persistent', 'gate_persistent', 'differ', 'bg_only', 'bg_present', 'n_movers', 'min_dist',
              'tdir_ok', 'reader_timing']:
        o[k] = r[k]
    if r['kind'] == 'order+readback':
        o['timing_ok'] = r['timing_ok_none_counts']
        o['timing_ok_literal_equal_only'] = r['timing_ok']
        o['readback_by_gamma'] = r['readback_by_gamma']
        o['readback_detail'] = r['readback_detail']
    cases.append(o)
el = defaultdict(lambda: dict(elastic=0, n_el=0, n_total=0, elastic_union_variant=0, with_background=0))
for e in E:
    a = el[e['rule']]; a['n_total'] += 1
    if e.get('valid'):
        a['n_el'] += 1; a['elastic'] += e['elastic']; a['elastic_union_variant'] += e['elastic_union']; a['with_background'] += e['bg']
summ = defaultdict(Counter)
for o in cases:
    s = summ[o['rule']]; s['n'] += 1; s['valid'] += o['valid']
    if not o['valid']: continue
    for k in ['touched', 'order_persistent', 'bg_only_persistent', 'order_any', 'written_persistent', 'gate_persistent']:
        s[k] += bool(o[k])
    if o['kind'] == 'order+readback':
        s['readback_cases'] += 1; s['timing_ok'] += o['timing_ok']; s['timing_ok_literal'] += o['timing_ok_literal_equal_only']
        s['any_readback'] += any(o['readback_by_gamma'].values())
        s['gamma_pairs'] += len(o['readback_by_gamma']); s['gamma_readback_pairs'] += sum(o['readback_by_gamma'].values())
        s['gamma_touched_pairs'] += sum(1 for d in o['readback_detail'].values() if d.get('touched_AB') and d.get('touched_BA'))
        s['timing_ok_and_readback'] += o['timing_ok'] and any(o['readback_by_gamma'].values())
summary = {k: dict(v) for k, v in summ.items()}
notes = ("Independent T5 reproduction (own C stepper + numpy). Species self-check: %d species, %d failures. "
         "timing_ok counts reader timing 'none' (no reader-direction movers in either order) as passing; the literal "
         "'equal'-only variant is in timing_ok_literal_equal_only (0 in every read-back case, because in all 40 read-back "
         "cases no reader-direction mover survives at any readout). Background compared as exact two-layer deviation up to "
         "cyclic translation (definition 7), not as coarse INVENTORY words. Elasticity mass = sum of set bits over both "
         "layers; the union-count variant is reported separately (differs for b250 and b123). See NOTES.md."
         % (sum(v['n'] for v in sc['rules'].values()), len(sc['bad'])))
json.dump(dict(cases=cases, elasticity=dict(el), summary=summary, notes=notes),
          open('results.json', 'w'), indent=1)
for k, v in summary.items(): print(k, v)
for k, v in el.items(): print(k, v)
