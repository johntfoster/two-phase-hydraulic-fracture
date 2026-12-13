"""Compare an audited three-block fixture with its original direct solution.

Require identical original sources and physical input rows across the added
initialization-only Problem. Keep the previous field gates and additionally
check relative flux coefficients. This qualifies a fixture, not propagation.
"""
from pathlib import Path
import argparse
import json
import sys
import numpy as np

from verify_kgd_bracket_prefix import checked, sha
from verify_unused_gradient_coupled_parity import read
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_intrinsic_pressure_input import read_parts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--direct', default='accelerated-flow-mechanics-split-small-direct-r1')
    parser.add_argument('--split', default='three-block-split-small-r2')
    parser.add_argument('--name', default='three-block-split-small-field-comparison-r2')
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (args.name + '.json')
    assert not output.exists()
    paths = [Path(__file__), Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),
             Path(__file__).resolve().parents[1] / 'verify_intrinsic_pressure_input.py']
    runs, fields, texts = [], [], []
    for case, suffix in [(args.direct, '-original-audits-r2-execution'),
                         (args.split, '-constraint-audits-r3-execution')]:
        receipt = evidence / (case + '.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
        summary_path = evidence / (case + suffix + '.json')
        summary = checked(summary_path)
        assert summary['passed'] and summary['case'] == case
        assert {r['label'] for r in summary['stages']} == {
            'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
        for row in summary['stages']:
            gate = checked(row['receipt'])
            assert row['exit_code'] == 0 and gate['passed'] and gate['case'] == case
            paths.append(Path(row['receipt']))
        deck = Path(run['command'][run['command'].index('-i') + 1])
        data, field = read(case)
        runs.append(run); fields.append(data); texts.append(deck.read_text())
        paths += [receipt, summary_path, deck, field]
    assert not runs[0]['parameters']['split_solver'] and runs[1]['parameters']['split_solver']
    assert runs[1]['original_coupled_residual_gate_passed']
    assert all(runs[1]['runtime_system_solver_types_verified'].values())
    old_app, new_app = [Path(r['parameters']['app']).parent for r in runs]
    original_files = [p for folder in ('src', 'include') for p in (old_app / folder).rglob('*')
                      if p.is_file() and p.suffix in ('.h', '.C')]
    assert len(original_files) >= 81
    for old in original_files:
        new = new_app / old.relative_to(old_app)
        assert sha(old) == sha(new), old
        paths += [old, new]
    left, right = [read_parts(t) for t in texts]
    for values in right['Variables'].values():
        values.pop('solver_sys')
    for var in ('pw', 'pressure_cell'):
        assert right['Kernels'].pop('split_' + var)['type'] == 'ADFlowMechanicsSplitStabilization'
    assert right['Materials'].pop('split_iteration_weight')['expression'] == 'd*d+1e-6'
    assert left == right
    initial_errors = {}
    metrics = {}
    for key in ('time', 'points'):
        np.testing.assert_array_equal(fields[0][key], fields[1][key])
    for kind in ('conn', 'masks'):
        assert fields[0][kind].keys() == fields[1][kind].keys()
        for key in fields[0][kind]:
            np.testing.assert_array_equal(fields[0][kind][key], fields[1][kind][key])
    for kind in ('nodal', 'cell', 'glob'):
        assert fields[0][kind].keys() == fields[1][kind].keys()
        for key, value in fields[0][kind].items():
            if kind == 'glob' and key in ('linear_iterations', 'nonlinear_iterations'):
                continue
            other = fields[1][kind][key]
            error = float(np.max(abs(value - other)))
            scale = float(np.max(abs(value)))
            passed = error <= 1e-13 + 1e-6 * scale
            relative = None if scale == 0 else error / scale
            if kind == 'nodal' and key in ('qx', 'qy'):
                passed = passed and scale > 0 and relative <= 1e-6
            if kind != 'glob' or key.startswith('modal_'):
                initial = float(np.max(abs(value[0] - other[0])))
                initial_errors[kind + '/' + key] = initial
                assert initial == 0
            metrics[kind + '/' + key] = dict(maximum_absolute_difference=error,
                relative_maximum_difference=relative, passed=bool(passed))
    result = dict(scope=__doc__, passed=all(v['passed'] for v in metrics.values()),
        direct=args.direct, split=args.split, original_source_files_identical=len(original_files),
        physical_input_rows_identical=True, all_six_physical_audits_passed=True,
        initial_fields_and_modes_exact=True, initial_field_differences=initial_errors,
        metrics=metrics, absolute_floor=1e-13, relative_field_gate=1e-6,
        additional_relative_flux_coefficient_gate=1e-6,
        same_mesh_and_saved_times=True, source_libraries_differ=True,
        production_adoption_verified=False, loaded_propagation_verified=False,
        full_KGD_agreement_verified=False, bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, result['passed'])
    assert result['passed']


if __name__ == '__main__':
    main()
