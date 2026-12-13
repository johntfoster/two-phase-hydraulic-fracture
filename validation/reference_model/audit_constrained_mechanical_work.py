"""Audit mechanical work with explicit normal-cone and boundary-test work.

Preserve the raw no-new-upper-bound audit and every recorded upper-node
count. Use independently assembled nodal reactions and the qualified test
lift. Constraint endpoint work remains separate from physical heating.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import numpy as np
from accepted_history_snapshot import require_closed_history_data
from verify_prepared_intrinsic_transfer import read
from batched_compliant_essential_work import Reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--raw-mechanical', required=True)
    parser.add_argument('--nodal-ledger', required=True); parser.add_argument('--domain-gate', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    os.sched_setaffinity(0, {6})
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    paths = [E/(n+'.json') for n in [args.case, args.raw_mechanical, args.nodal_ledger, args.domain_gate]]
    run, raw, nodal, domain = [json.loads(p.read_text()) for p in paths]
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    assert raw['case'] == nodal['case'] == domain['case'] == args.case
    assert domain['passed'] and nodal['normal_cone_ledger_passed']
    assert raw['relative_work_gate'] == 2e-6
    controls = [E/(n+'.json') for n in ['damage-bound-normal-cone-ledger-controls-r1',
        'batched-compliant-essential-work-controls-r1', 'batched-compliant-mechanical-ledger-controls-r1']]
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for path in paths+controls:
        result = json.loads(path.read_text())
        if path in controls: assert result['passed']
        for p, h in result['bindings'].items(): assert sha(p) == h, p
    assert raw['maximum_fixed_seed_damage_increment'] == 0.
    assert raw['maximum_face_normal_cofactor_jump'] < 1e-11
    assert raw['maximum_relative_velocity_trace_jump'] < 1e-11
    assert raw['maximum_fraction_root_consistency_defect'] < 1e-12
    field = Path('build/reference-model')/(args.case+'.e'); saved = read(field)
    conn = saved['conn']; X = saved['points'][conn]
    u = np.stack([saved['nod']['ux'][:, conn], saved['nod']['uy'][:, conn]], axis=-1)
    d = saved['nod']['d'][:, conn[:, :4]]
    pw = saved['nod']['pw'][:, conn[:, :4]]+saved['cell']['pressure_cell'][:, :, None]
    S = saved['nod']['sg'][:, conn[:, :4]]
    if 'saturation_cell' in saved['cell']: S += saved['cell']['saturation_cell'][:, :, None]
    parameters = run['parameters']; beta = parameters['beta_s']
    phases = ['g', 'w'] if parameters['gas'] else ['w']
    velocity = {f:np.stack([saved['nod']['v'+f+'x'][:, conn], saved['nod']['v'+f+'y'][:, conn]], axis=-1) for f in phases}
    boundary = np.any((abs(X) < 1e-12)|(abs(X-6) < 1e-12), axis=-1)
    assert all(np.all(v[:, boundary, :] == 0.) for v in velocity.values())
    reference = Reference(X, parameters, beta)
    assert len(raw['records']) == len(nodal['records']) == len(saved['times'])-1
    records = []
    for k, (original, reaction) in enumerate(zip(raw['records'], nodal['records']), 1):
        assert original['time'] == reaction['time'] == saved['times'][k]
        assert reaction['saved_state_index'] == k
        cone = reaction['constraint_ledger']; assert cone['passed']
        lift = reference.work(u[k], u[k-1], d[k], pw[k], S[k], {f:v[k] for f, v in velocity.items()},
                              saved['times'][k]-saved['times'][k-1])
        scale = max(abs(original['material_pressure_potential_direction_power']),
            abs(original['damage_dissipation']+original['darcy_heating']+original['intrinsic_shear_heating']),
            abs(original['pressure_volume_work']+original['centered_pressure_fraction_face_work']), 1e-20)
        constraint = cone['endpoint_normal_cone_work']
        corrected = original['absolute_weak_work_defect']+constraint-lift['essential_test_work']
        bound = sum(abs(lift[key]) for key in ['material_lift_work', 'pressure_volume_lift_work',
                                             'pressure_facet_lift_work', 'negative_drag_lift_work'])
        row_power_defect = abs(cone['damage_row_power_plus_constraint_work'])/scale
        records.append(dict(original, **lift,
            raw_unconstrained_absolute_weak_work_defect=original['absolute_weak_work_defect'],
            raw_unconstrained_relative_weak_work_defect=original['relative_weak_work_defect'],
            raw_no_new_upper_step_passed=original['passed'],
            damage_normal_cone_work=constraint, upper_damage_endpoint_work=cone['upper_endpoint_constraint_work'],
            lower_damage_endpoint_work=cone['lower_endpoint_constraint_work'],
            damage_constraint_ledger=cone, relative_nodal_damage_row_power_defect=row_power_defect,
            absolute_weak_work_defect=corrected, relative_weak_work_defect=abs(corrected)/scale,
            essential_work_absolute_sum_bound=bound, relative_essential_work_bound=bound/scale,
            passed=bool(abs(corrected)/scale < raw['relative_work_gate']
                        and bound/scale < raw['relative_work_gate'] and row_power_defect < raw['relative_work_gate'])))
    paths += [Path(__file__), field, *controls,
              Path(__file__).with_name('batched_compliant_essential_work.py'),
              Path(__file__).with_name('damage_bound_ledger.py')]
    result = dict(raw, scope=__doc__, records=records, passed=all(r['passed'] for r in records),
        raw_mechanical_audit=str(E/(args.raw_mechanical+'.json')),
        nodal_constraint_audit=str(E/(args.nodal_ledger+'.json')),
        raw_homogeneous_essential_test_passed=raw['homogeneous_essential_test_passed'],
        homogeneous_test_constructed=True, essential_work_accounted=True,
        exact_zero_phase_boundary_verified=True, damage_normal_cone_work_accounted=True,
        constraint_work_is_not_physical_heating=True, time_step_convergence_verified=False,
        physical_opening_resolution_verified=False, energy_stability_or_propagation_established=False)
    result['bindings'].update({str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], flush=True)
    assert result['passed'], 'Preserve failed constraint/boundary work; do not weaken the gates.'


if __name__ == '__main__':
    main()
