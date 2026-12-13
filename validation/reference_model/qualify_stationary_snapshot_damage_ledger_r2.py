"""Qualify an exact no-load repeat using its existing static damage-force gate.

Preserve the original relative-ledger failure. Only the first source-free
interval may inherit equilibrium qualification; every loaded interval must
pass the original relative criterion. No force floor or new tolerance is used.
"""
from pathlib import Path
from closed_history_input import input_deck
from accepted_history_snapshot import require_closed_history_data
import argparse
import copy
import json
import re

import numpy as np
from netCDF4 import Dataset
from wilson_landis.verify_kgd_bracket_prefix import checked, sha


def stationary_check(row, projected, *, exact_repeat, source_free, effective_Gc, static_gate):
    cone = row['constraint_ledger']
    assert exact_repeat and source_free and row['saved_state_index'] == 1
    assert cone['maximum_primal_violation'] <= cone['primal_tolerance']
    assert cone['relative_complementarity_defect'] < cone['relative_force_gate']
    assert cone['free_nodes'] == cone['upper_nodes'] == 0
    assert cone['endpoint_normal_cone_work'] == row['assembled_damage_row_power'] == 0.
    assert effective_Gc > 0 and static_gate > 0
    value = float(np.max(np.abs(projected), initial=0.))/effective_Gc
    assert value < static_gate, 'The existing static force gate remains mandatory.'
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case'); p.add_argument('--ledger', required=True)
    p.add_argument('--equilibrium', required=True); p.add_argument('--transfer', required=True)
    p.add_argument('--name', required=True); a = p.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(a.name+'.json')
    assert not output.exists()
    paths = [E/(n+'.json') for n in [a.case,a.ledger,a.equilibrium,a.transfer]]
    run, original, equilibrium, transfer = [checked(v) for v in paths]
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    assert equilibrium['passed'] and transfer['passed']
    assert transfer['case'] == original['case'] == a.case
    assert equilibrium['case'] == transfer['prepared_from']
    assert transfer['source_free_states_checked'] == 2
    assert equilibrium['gates']['damage_KKT'] == 1e-4
    assert equilibrium['damage_bounds_passed'] and equilibrium['fixed_seed_error'] == 0.
    assert all(transfer['errors'][key] == 0. for key in ['source_free_ux','source_free_uy',
        'source_free_d','source_free_pressure','source_free_saturation','source_free_fluid_velocity'])
    deck = input_deck(run); content = deck.read_text()
    assert run['input_sha256'] == sha(deck) if 'input_sha256' in run else run['bindings'][str(deck)] == sha(deck)
    threshold = transfer['source_free_last_step']
    # These are the only time-dependent source functions in this recipe.
    expressions = re.findall(r'^    expression = (.+)$',content,re.M)
    timed = [s for s in expressions if re.search(r'\bt\b',s)]
    assert len(timed) == 2
    for expression in timed:
        marker = re.search(r'if\(t>([0-9.eE+-]+),',expression)
        assert marker and float(marker[1]) > threshold and expression.endswith(",0)'")
    field = Path('build/reference-model')/(a.case+'.e')
    arrays = []
    with Dataset(field) as ds:
        assert float(ds['time_whole'][1]) == threshold
        for key,var in ds.variables.items():
            if key.startswith('vals_') and 'time_step' in var.dimensions:
                axis = var.dimensions.index('time_step')
                left,right = [np.take(var[:],i,axis=axis) for i in [0,1]]
                np.testing.assert_array_equal(np.ma.getmaskarray(left),np.ma.getmaskarray(right))
                np.testing.assert_array_equal(np.ma.filled(left,0),np.ma.filled(right,0))
                arrays.append(key)
    assert arrays
    vectors = Path(original['nodal_ledger_vectors']); data = np.load(vectors)
    assert np.array_equal(data['damage'][0],data['previous'][0])
    material = run['parameters']['material']
    Gc = material['reference_solid_fraction']*material['toughness']
    records = copy.deepcopy(original['records']); inherited = []
    for i,row in enumerate(records):
        if row['constraint_ledger']['passed']:
            row['qualification_basis'] = 'original relative normal-cone criterion'
            continue
        assert i == 0 and len(inherited) == 0, 'No loaded-state failure can inherit the static gate.'
        metric = stationary_check(row,data['normal_cone_equation_residual'][i],
            exact_repeat=True,source_free=True,effective_Gc=Gc,
            static_gate=equilibrium['gates']['damage_KKT'])
        inherited.append(dict(saved_state_index=1,existing_static_force_metric=metric,
            existing_static_force_gate=equilibrium['gates']['damage_KKT']))
        row['constraint_ledger']['original_relative_criterion_passed'] = False
        row['constraint_ledger']['passed'] = True
        row['qualification_basis'] = 'exact source-free equilibrium repeat with existing static damage-force gate'
    assert len(inherited) == 1
    # Reject changed fields, a loaded interval, and a force above the old static gate.
    first = original['records'][0]; rejected = []
    for kind in ['changed_fields','loaded_interval','static_force_violation']:
        try:
            force = data['normal_cone_equation_residual'][0].copy()
            if kind == 'static_force_violation': force[0] = 2*Gc*equilibrium['gates']['damage_KKT']
            stationary_check(first,force,exact_repeat=kind!='changed_fields',
                source_free=kind!='loaded_interval',effective_Gc=Gc,
                static_gate=equilibrium['gates']['damage_KKT'])
        except AssertionError: rejected.append(kind)
    assert len(rejected) == 3
    paths += [Path(__file__),Path('validation/reference_model/closed_history_input.py'),deck,field,vectors]
    result = dict(original,scope=__doc__,records=records,normal_cone_ledger_passed=True,
        original_normal_cone_ledger_passed=original['normal_cone_ledger_passed'],
        original_relative_failure_preserved_in=a.ledger,
        exact_repeated_field_arrays=arrays,stationary_interval_qualification=inherited,
        negative_controls_rejected=rejected,new_tolerances_introduced=False,
        loaded_interval_force_gates_unchanged=True,
        physical_acceptance_established=False,physical_opening_resolution_verified=False,
        bindings={**original['bindings'],**{str(q):sha(q) for q in paths}})
    output.write_text(json.dumps(result,indent=2)+'\n'); print(output)


if __name__ == '__main__': main()
