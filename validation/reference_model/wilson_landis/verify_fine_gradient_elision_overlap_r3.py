"""Require original physical gates and matched fine fields before adoption.

The original timestepper and executioner are unchanged. Verify the baseline's
actual accepted times. This verifies one advance and its exact inherited prefix,
not general speedup, full KGD recovery or physical opening resolution.
"""
from pathlib import Path
import argparse
import json

import numpy as np

from verify_kgd_bracket_prefix import checked, sha, compare_prefix
from verify_unused_gradient_coupled_parity import read
from kgd_prescribed_seed_equivalence import compare_equation_sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--candidate', required=True)
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E / (a.name + '.json')
    assert not out.exists()
    paths = [Path(__file__), Path(__file__).with_name('verify_kgd_bracket_prefix.py'),
             Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),
             Path(__file__).with_name('kgd_prescribed_seed_equivalence.py')]
    runs, fields = [], []
    for case in (a.baseline, a.candidate):
        receipt = E / (case + '.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
        summary = E / (case + '-constraint-audits-r3-execution.json')
        audit = checked(summary)
        assert audit['passed'] and audit['physical_tolerances_unchanged']
        assert {r['label'] for r in audit['stages']} == {
            'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
        for row in audit['stages']:
            gate = checked(row['receipt'])
            assert row['exit_code'] == 0 and gate['passed'] and gate['case'] == case
            if row['label'] == 'work':
                assert gate['relative_work_gate'] == 2e-6
            if row['label'] == 'common-damage':
                assert gate['gates']['common_scaled_inactive_damage_l2'] == 1e-12
            paths.append(Path(row['receipt']))
        data, field = read(case)
        fields.append(data)
        runs.append(run)
        paths += [receipt, summary, field]
    base, candidate = runs
    assert base['library_sha256'] == 'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    assert candidate['library_sha256'] == 'c9da357938612ff358132c3dc45de695a745f98daf73c3b662e35a6c8ddc1358'
    assert candidate['exact_matched_history_verified']
    plan_path = E / (a.candidate + '-input.json')
    plan = checked(plan_path)
    assert plan['comparison_baseline'] == a.baseline
    assert plan['original_physical_and_nonlinear_tolerances_retained']
    assert plan['original_time_stepper_and_executioner_retained']
    assert base['parameters']['time_stepper'] == candidate['parameters']['time_stepper']
    paths.append(plan_path)
    assert base['parameters']['native_recovery_from'] == plan['source_execution']
    for key in ('G', 'K', 'K_s', 'Gc', 'ell_s', 'reference_solid_fraction', 'beta_s',
                'water_bulk', 'viscosity', 'permeability', 'opening_scale', 'time_scale',
                'Q_full_per_unit_height', 'spacing', 'core_half_width', 'core_height',
                'radius', 'modes', 'nl_abs_tol', 'nl_rel_tol', 'residual_row_scaling'):
        assert base['parameters'][key] == candidate['parameters'][key], key
    texts = []
    for run in runs:
        deck = Path(run['command'][run['command'].index('-i') + 1])
        text = deck.read_text().replace('    compute_fraction_gradients = false\n', '')
        text = text.replace('    fraction_gradient_property = fracture_water_fraction_gradient\n', '')
        texts.append(text)
        paths.append(deck)
    sections = ['Kernels', 'DGKernels', 'ScalarKernels', 'BCs', 'Bounds', 'Materials', 'Variables']
    equation_comparison = compare_equation_sections(*texts, sections)
    left, right = fields
    assert len(left['time']) == len(right['time']) == 3
    np.testing.assert_allclose(left['time']/base['parameters']['time_scale'],
        right['time']/candidate['parameters']['time_scale'], rtol=0, atol=1e-12)
    np.testing.assert_array_equal(left['points'], right['points'])
    for kind in ('conn', 'masks'):
        assert left[kind].keys() == right[kind].keys()
        for key in left[kind]:
            np.testing.assert_array_equal(left[kind][key], right[kind][key])
    metrics = {}
    for kind in ('nodal', 'cell', 'glob'):
        assert left[kind].keys() == right[kind].keys()
        for key, expected in left[kind].items():
            if kind == 'glob' and key in ('nonlinear_iterations', 'linear_iterations'):
                continue
            error = float(np.max(abs(expected-right[kind][key])))
            scale = float(np.max(abs(expected)))
            assert error <= 5e-11, (kind, key, error)
            relative = error/scale if scale else None
            if kind == 'nodal' and key in ('qx', 'qy'):
                assert scale > 0 and relative <= 1e-7, (key, relative)
            metrics[kind+'/'+key] = dict(maximum_absolute_difference=error,
                reference_maximum=scale, relative_maximum_difference=relative)
    source = Path(plan['inherited_source_fields'])
    prefix = compare_prefix(source, Path('build/reference-model/wilson-landis')/(a.candidate+'.e'))
    assert prefix['variables'] == 47
    paths.append(source)
    record = dict(scope=__doc__, passed=True, baseline=a.baseline, candidate=a.candidate,
        all_six_physical_audits_passed=True, equation_comparison=equation_comparison,
        metrics=metrics, maximum_absolute_field_difference=max(v['maximum_absolute_difference'] for v in metrics.values()),
        absolute_field_gate=5e-11, relative_flux_coefficient_gate=1e-7,
        normalized_time_matching_tolerance=1e-12, complete_inherited_prefix=prefix,
        matched_saved_fields_without_interpolation=True,
        performance_speedup_verified=False, production_adoption_verified=False,
        full_KGD_agreement_verified=False, physical_opening_range_verified=False,
        bindings={str(p): sha(p) for p in paths})
    out.write_text(json.dumps(record, indent=2)+'\n')
    print(out)


if __name__ == '__main__':
    main()
