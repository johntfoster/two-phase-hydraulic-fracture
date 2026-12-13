"""Enforce the prescribed unit damage as the seed's lower and upper bound.

The old-value bound on the remaining damage degrees of freedom is unchanged.
On the prescribed starter boundary d=1, a constant unit lower bound removes
the few-ulp overshoot inherited through initialization. No material, mass,
momentum, timestep, nonlinear or acceptance parameter changes.
"""
from pathlib import Path
import copy
import json
import re
from compare_joint_startup_scales import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    source = 'KGD-h0p2-monitored-large-start-r1'
    case = 'KGD-h0p2-prescribed-seed-start-r1'
    receipt = E/(source+'.json')
    run = checked(receipt)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    failure = E/(source+'-original-audits-r2-common-damage.json')
    gate = checked(failure)
    assert not gate['passed'] and 0 < gate['fixed_seed_error'] <= gate['gates']['maximum_bound_violation']
    assert gate['common_scaled_inactive_damage_l2'] < gate['gates']['common_scaled_inactive_damage_l2']
    assert gate['damage_KKT_divided_by_Gc'] < gate['gates']['damage_KKT_divided_by_Gc']
    original = Path(run['command'][run['command'].index('-i')+1])
    assert sha(original) == run['input_sha256']
    old = original.read_text()
    assert '    boundary = starter\n    value = 1\n' in old
    bound = re.search(r'^\[Bounds\]\n.*?^\[\]\n', old, re.M|re.S)
    assert bound
    extra = ('  [prescribed_seed_lower]\n    type = ConstantBounds\n'
        '    variable = bounds_dummy\n    bounded_variable = d\n'
        '    boundary = starter\n    bound_type = lower\n    bound_value = 1\n  []\n')
    new_bound = bound[0][:-3]+extra+'[]\n'
    text = old[:bound.start()]+new_bound+old[bound.end():]
    assert text.replace(new_bound, bound[0]) == old
    p = copy.deepcopy(run['parameters'])
    p.update(name=case, prescribed_seed_lower_bound_explicit=True,
        prescribed_seed_bound_value=1., seed_bound_control_source=source,
        requested_benchmark_scope='Correct prescribed seed-bound consistency; own full original physics audits remain required.')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/case
    assert not runtime.exists()
    runtime.mkdir()
    deck = runtime/'flow.i'
    deck.write_text(text)
    paths = [Path(__file__), receipt, failure, original, deck]
    out = E/(case+'-input.json')
    assert not out.exists()
    out.write_text(json.dumps(dict(scope=__doc__, input_only_verified=True,
        application_executed=False, source_execution=source, parameters=p, deck=str(deck),
        coarse_solution_used=False, own_six_physical_audits_required=True,
        same_prepared_state_and_load=True, original_input_exactly_restored=True,
        only_input_changes=['Constant unit lower bound on prescribed starter damage; unchanged old-value lower bound elsewhere.'],
        physical_acceptance_tolerances_unchanged=True,
        bindings={str(q):sha(q) for q in paths}), indent=2)+'\n')
    print(out)


if __name__ == '__main__':
    main()
