"""r = 1 validation of rad2 against T5's independent results (300 cases) and BREAK-002's stored elasticity counts.
Usage: rad2_validate.py cases | elastic   (writes JSON to stdout)"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT = Path(os.environ.get('IOTA_ROOT', Path(__file__).resolve().parents[2])); sys.path.insert(0, str(ROOT / 'src'))
import minimal_realization_reversible.rad2 as R2
T5 = ROOT / 'output/minimal_realization/MIR-REVERSIBLE-STRESS-001/t5'


def one_case(a):
    lab, rule, x = a
    R = R2.Rule(rule['wolfram'], 1, rule['species']); by = {o['id']: o for o in R.sp}
    y = R2.case(R, by[x['X']], x['tauX'], by[x['alpha']], by[x['beta']], x['d'], x['Delta'], x['side'], slot_check=False)
    if not y['valid']: return dict(case=x['case'], valid=False)
    return dict(case=x['case'], valid=True, touched_AB=y['touched']['AB'], touched_BA=y['touched']['BA'],
                order_persistent=y['c']['order'], bg_only_persistent=y['c']['bg_only'], order_any=y['c']['order_any'])


def one_el(a):
    rule, cs = a
    R = R2.Rule(rule['wolfram'], 1, rule['species']); by = {o['id']: o for o in R.sp}; n = e2 = 0
    for x in cs:
        try: esp, ev2 = R2.single(R, by[x['X']], x['tauX'], by[x['alpha']], x['d'], x['side'], x['T'])
        except ValueError: continue
        n += 1; e2 += ev2
    return dict(elastic=e2, n_el=n)


if __name__ == '__main__':
    inp = json.load(open(T5 / 'inputs.json')); rules = inp['rules']
    if sys.argv[1] == 'cases':
        jobs = [(x['rule'], rules[x['rule']], x) for x in inp['cases']]
        with ProcessPoolExecutor(int(os.environ.get('W', '2'))) as ex: res = list(ex.map(one_case, jobs))
        print(json.dumps(res))
    else:
        labs = sys.argv[2:] or ['b242', 'b146']
        jobs = [(rules[l], [x for x in inp['elasticity_collisions'] if x['rule'] == l]) for l in labs]
        with ProcessPoolExecutor(2) as ex: res = list(ex.map(one_el, jobs))
        print(json.dumps(dict(zip(labs, res))))
