"""Measure an affine-in-time damage predictor on an audited KGD history.

This checks the data needed by an extrapolated-damage solver candidate. It
does not implement the Lee--Wheeler algorithm, modify a constitutive state,
clip a field or advance a simulation. Damage is one minus their intact field.
"""
from pathlib import Path
import argparse
import json

import numpy as np
from netCDF4 import Dataset, chartostring

from verify_kgd_bracket_prefix import checked, sha


def predictor(previous, older, step, previous_step):
    assert step > 0 and previous_step > 0
    return previous + (step / previous_step) * (previous - older)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--qualification', required=True)
    parser.add_argument('--next-normalized-step', type=float, required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (args.name + '.json')
    assert not output.exists()
    qualification = evidence / (args.qualification + '.json')
    suite = checked(qualification)
    assert suite['passed'] and suite['case'] == args.case
    stages = {r['label']: r for r in suite['stages']}
    assert set(stages) == {'common-damage', 'damage-history', 'mass',
                           'admissibility', 'work', 'matrix-storage'}
    paths = [Path(__file__), qualification]
    for row in stages.values():
        check = checked(row['receipt'])
        assert row['exit_code'] == 0 and check['passed']
        assert check['case'] == args.case
        paths.append(Path(row['receipt']))
    receipt_path = evidence / (args.case + '.json')
    receipt = checked(receipt_path)
    assert receipt['exit_code'] == 0 and receipt['all_ranks_library_verified']
    assert receipt['library_unchanged']
    field = Path('build/reference-model/wilson-landis') / (args.case + '.e')
    paths += [receipt_path, field]
    with Dataset(field) as f:
        assert f['connect1'].elem_type == 'QUAD9'
        corners = np.unique(np.asarray(f['connect1'][:, :4], int) - 1)
        names = list(chartostring(f['name_nod_var'][:]))
        damage = np.asarray(f['vals_nod_var' + str(names.index('d') + 1)][-2:])
        times = np.asarray(f['time_whole'][-2:])
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
    assert len(times) == 2 and times[1] > times[0]
    prior_step = float(times[1] - times[0])
    next_step = args.next_normalized_step * receipt['parameters']['time_scale']
    assert next_step > 0
    tolerance = 32 * np.finfo(float).eps
    assert damage[:, corners].min() >= -tolerance
    assert damage[:, corners].max() <= 1 + tolerance

    # Independent affine-history and complementary intact-field identities.
    old_time, previous_time, future_time = .2, .7, 1.1
    intercept, slope = np.array([.1, .3]), np.array([.2, -.1])
    older = intercept + slope * old_time
    previous = intercept + slope * previous_time
    predicted = predictor(previous, older, future_time - previous_time,
                          previous_time - old_time)
    np.testing.assert_allclose(predicted, intercept + slope * future_time,
                               rtol=0, atol=8 * np.finfo(float).eps)
    np.testing.assert_allclose(predictor(1 - previous, 1 - older,
        future_time - previous_time, previous_time - old_time),
        1 - predicted, rtol=0, atol=8 * np.finfo(float).eps)

    records = []
    for label, step in [('repeat_previous_step', prior_step),
                        ('requested_loaded_comparison_step', next_step)]:
        predicted = predictor(damage[1], damage[0], step, prior_step)
        values = predicted[corners]
        bad = corners[(values < -tolerance) | (values > 1 + tolerance)]
        records.append(dict(label=label, physical_solver_step=float(step),
            normalized_step=float(step / receipt['parameters']['time_scale']),
            ratio_to_previous_step=float(step / prior_step),
            raw_prediction_range=[float(values.min()), float(values.max())],
            outside_material_damage_domain=int(len(bad)),
            material_damage_domain_passed=not len(bad),
            violations=[dict(exodus_node_one_based=int(i + 1),
                reference_position=points[i].tolist(), older=float(damage[0, i]),
                previous=float(damage[1, i]), prediction=float(predicted[i]))
                for i in bad]))
    result = dict(scope=__doc__, case=args.case, measured=True,
        accepted_source_times=times.tolist(), independent_Q1_damage_nodes=len(corners),
        predictor='d_previous + dt_next/dt_previous * (d_previous - d_older)',
        affine_history_and_intact_complement_checks_passed=True,
        material_damage_roundoff_tolerance=tolerance, records=records,
        raw_predictor_admissible_for_requested_step=records[1]['material_damage_domain_passed'],
        fields_clipped=False, simulation_advanced=False,
        full_Lee_Wheeler_algorithm_implemented=False,
        production_adoption_verified=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, records, flush=True)


if __name__ == '__main__':
    main()
