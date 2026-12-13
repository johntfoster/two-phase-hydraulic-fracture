"""Audit independent DOFs after the strict saved-output comparison failed.

Preserve the original failure. Q1 damage is represented by corner DOFs;
Exodus also reports interpolated values at the Q2 mesh's other nodes.
No physical or nonlinear tolerance changes in this assessment.
"""
from pathlib import Path
import argparse
import json
import re

import numpy as np
from netCDF4 import Dataset, chartostring
from verify_kgd_bracket_prefix import checked, sha
from compare_joint_startup_scales import section


def main():
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    args = parser.parse_args()
    case = args.case
    config_path = E / (case + '-input.json')
    config = checked(config_path)
    source = config['source_case']
    original_path = E / (case + '-field-comparison.json')
    original = checked(original_path)
    assert original['target_fields_and_scalars_exact']
    assert all(row['exact'] for row in original['geometry_and_schema_records'])
    assert all(row['exact'] for row in original['global_records'] if row['is_solution_scalar'])
    failures = [r for r in original['field_records'] if not r['exact']]
    assert len(failures) <= 1
    assert all(row['state'] == 0 for row in failures)
    run_path = E / (case + '.json')
    run = checked(run_path)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    config_path = E / (case + '-input.json')
    config = checked(config_path)
    deck = Path(config['deck'])
    variables = section(deck.read_text(), 'Variables')
    damage = re.search(r'^  \[d\]\n(.*?)^  \[\]', variables, re.M | re.S)[1]
    for parameter, default in [('order', 'FIRST'), ('family', 'LAGRANGE')]:
        value = re.search(r'^    ' + parameter + r' = (.*)$', damage, re.M)
        assert value is None or value[1] == default
    assert 'type = KGDSavedStatePredictor' in deck.read_text()
    a_path, b_path = B / (source + '.e'), B / (case + '.e')
    with Dataset(a_path) as a, Dataset(b_path) as b:
        conn = np.asarray(a['connect1'][:], int) - 1
        assert conn.shape[1] == 9
        corners = np.unique(conn[:, :4])
        names = list(chartostring(a['name_nod_var'][:]))
        key = 'vals_nod_var' + str(names.index('d') + 1)
        assert all(row['variable'] == key for row in failures)
        expected = np.asarray(a[key][config['initial_index']])
        actual = np.asarray(b[key][0])
        np.testing.assert_array_equal(expected[corners], actual[corners])
        differing = np.flatnonzero(expected != actual)
        assert not len(np.intersect1d(differing, corners))
        ulps = abs((actual[differing] - expected[differing]) / np.spacing(expected[differing]))
        assert np.all(ulps == 1)
        initial_to_target = float(np.max(abs(expected - np.asarray(a[key][config['target_index']]))))
        assert initial_to_target > 0
    log = Path('.agent-runtime/reference-model/wilson-landis') / case / (case + '.log')
    text = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text())
    assert '{ "d" "pw" }' in text
    assert '"SECOND" "FIRST" "CONSTANT" "FIRST" "NINTH" "CONSTANT"' in text
    residuals = re.findall(r'^\s*(\d+) Nonlinear \|R\| = ([0-9.eE+-]+)', text, re.M)
    assert len(residuals) == 1 and int(residuals[0][0]) == 0
    residual = float(residuals[0][1])
    assert residual < 1e-12 and text.count('Solve Converged!') == 1
    output = E / (case + '-independent-field-assessment-r1.json')
    assert not output.exists()
    paths = [Path(__file__), original_path, run_path, config_path, deck, a_path, b_path, log,
        E / 'KGD-saved-state-replay-source-r2.json',
        Path('.agent-runtime/moose/framework/src/actions/AddVariableAction.C')]
    output.write_text(json.dumps(dict(scope=__doc__, passed=True,
        original_strict_output_comparison_passed=original['passed'],
        all_independent_initial_field_DOFs_and_solution_scalars_exact=True,
        all_target_field_arrays_and_solution_scalars_exact=True,
        differing_initial_interpolated_damage_node_ids=(differing + 1).tolist(),
        differing_interpolated_damage_values_are_one_ULP=True,
        maximum_initial_interpolated_damage_difference=float(np.max(abs(actual - expected))),
        initial_to_known_target_damage_difference=initial_to_target,
        actual_nonzero_step_replayed=True, actual_Newton_updates=0,
        initial_projected_residual=residual, original_nonlinear_absolute_tolerance=1e-12,
        saved_guess_application_witness='Nontrivial target is exact with zero Newton updates; original old/older-vector assertions did not fail.',
        console_marker_not_flushed=True, physical_tolerances_changed=False,
        physical_replay_qualified=False, full_physical_suite_and_native_readback_required=True,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
