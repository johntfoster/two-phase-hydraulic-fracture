"""Compare independently audited native continuations of one frozen checkpoint.

Include the normal-flux multiplier and every physical saved field. Preserve
the inherited history exactly. Compatibility applies to this control; a long
benchmark needs its own checkpoint bindings, overlap and trajectory audits.
"""
from pathlib import Path
import argparse
import json
import numpy as np

from probe_unused_gradient_wl_native import SOURCE, DESTINATION, checked, sha
from verify_unused_gradient_coupled_parity import read


def maximum_difference(a, b):
    errors = {}
    np.testing.assert_array_equal(a['time'], b['time'])
    np.testing.assert_array_equal(a['points'], b['points'])
    for kind in ['conn', 'masks']:
        assert set(a[kind]) == set(b[kind])
        for key in a[kind]:
            np.testing.assert_array_equal(a[kind][key], b[kind][key])
    for kind in ['nodal', 'cell', 'glob']:
        assert set(a[kind]) == set(b[kind])
        for key in a[kind]:
            if kind == 'glob' and key in ['nonlinear_iterations', 'linear_iterations']:
                continue
            x, y = a[kind][key], b[kind][key]
            assert np.isfinite(x).all() and np.isfinite(y).all()
            errors[kind+'/'+key] = float(np.max(abs(x-y)))
    assert errors
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prefix')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    paths = [Path(__file__), Path(__file__).with_name('probe_unused_gradient_wl_native.py'),
        Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),
        Path('validation/unused_fraction_gradient_historical_native_traceability.yml')]
    runs, fields, inputs = {}, {}, {}
    for label in ['original', 'default', 'disabled']:
        case = args.prefix+'-'+label
        receipt = evidence/(case+'.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        assert run['library_sha256'] == (SOURCE if label == 'original' else DESTINATION)
        p = run['parameters']
        assert p['native_library_compatibility_probe']
        assert p['original_checkpoint_library_sha256'] == SOURCE
        assert p['fraction_gradient_evaluation'] == ('disabled' if label == 'disabled' else 'default')
        pipeline_path = evidence/(case+'-audit-pipeline-r1.json')
        pipeline = checked(pipeline_path)
        assert pipeline['passed'] and pipeline['case'] == case
        assert {r['stage'] for r in pipeline['stages']} == {'endpoint-damage', 'all-state-damage', 'sampled-domain', 'mass', 'work'}
        for row in pipeline['stages']:
            gate = checked(row['receipt'])
            assert gate['passed'] and gate['case'] == case
            paths.append(Path(row['receipt']))
        runs[label] = run
        fields[label], path = read(case)
        deck = Path(run['command'][run['command'].index('-i')+1])
        text = deck.read_text()
        marker = '    compute_fraction_gradients = false\n'
        gradient = '    fraction_gradient_property = fracture_water_fraction_gradient\n'
        assert text.count(marker) == int(label == 'disabled')
        assert text.count(gradient) == int(label != 'disabled')
        inputs[label] = text.replace(marker, '').replace(gradient, '')
        paths += [receipt, pipeline_path, path, deck]
    assert len(set(inputs.values())) == 1
    parameters = [runs[label]['parameters'] for label in runs]
    for key in ['native_recovery_from', 'native_checkpoint_files_sha256', 'native_source_receipt_sha256',
                'native_recovery_inherited_frames', 'end', 'dt', 'beta_s', 'spacing', 'radius', 'modes']:
        assert all(p[key] == parameters[0][key] for p in parameters), key
    source = parameters[0]['native_recovery_from']
    source_path = evidence/(source+'.json')
    source_run = checked(source_path)
    assert sha(source_path) == parameters[0]['native_source_receipt_sha256']
    source_fields, source_field_path = read(source)
    n = parameters[0]['native_recovery_inherited_frames']
    assert n == len(source_fields['time'])
    inherited = {}
    for label, f in fields.items():
        assert len(f['time']) == n+1
        prefix = dict(f, time=f['time'][:n])
        for kind in ['nodal', 'cell', 'glob']:
            prefix[kind] = {key:value[:n] for key,value in f[kind].items()}
        prefix['masks'] = {key:value[:n] for key,value in f['masks'].items()}
        inherited[label] = max(maximum_difference(source_fields, prefix).values())
        assert inherited[label] == 0
    errors = {label:maximum_difference(fields['original'], fields[label]) for label in ['default','disabled']}
    maximum = max(max(row.values()) for row in errors.values())
    gate = 5e-11
    paths += [source_path, source_field_path]
    output.write_text(json.dumps(dict(scope=__doc__, passed=maximum < gate,
        source=source, cases={label:args.prefix+'-'+label for label in runs},
        inherited_history_maximum_differences=inherited, errors=errors,
        maximum_absolute_field_difference=maximum, absolute_field_gate=gate,
        original_checkpoint_library_sha256=SOURCE, destination_library_sha256=DESTINATION,
        source_and_all_native_trajectories_passed_independent_physics_audits=True,
        native_compatibility_verified_for_this_control=maximum < gate,
        long_benchmark_checkpoint_or_performance_qualified=False, full_size_one_step_control=True,
        full_figures_or_physical_opening_resolution_verified=False,
        bindings={str(path):sha(path) for path in paths}), indent=2)+'\n')
    print(output, maximum, flush=True)
    assert maximum < gate


if __name__ == '__main__':
    main()
