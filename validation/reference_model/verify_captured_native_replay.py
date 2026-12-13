"""Compare captured native initialization and one-step overlap with live source.

Preserve the 5e-11 field gate. This verifies represented fields and a loaded
history step; separate upstream conservation/work gates remain necessary.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from accepted_history_snapshot import live_workers, require_closed_history_data
from verify_live_native_initial_fields import capture


def fields(path, index):
    result = capture(path, index)
    with Dataset(path) as f:
        names = list(chartostring(f['name_glo_var'][:]))
        for name in ['pressure_gauge', 'saturation_gauge']:
            if name in names:
                result['global_'+name] = np.asarray(f['vals_glo_var'][index, names.index(name)])
    return result


def compare(expected, actual):
    assert set(expected) == set(actual)
    errors = {}
    for key in expected:
        if key.startswith(('vals_nod_var', 'vals_elem_var', 'global_')):
            assert expected[key].shape == actual[key].shape
            errors[key] = float(np.max(abs(expected[key]-actual[key])))
        elif key == 'time':
            assert abs(float(expected[key])-float(actual[key])) < 1e-12
        else:
            np.testing.assert_array_equal(expected[key], actual[key])
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture'); parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    paths = [E/(args.capture+'.json'), E/(args.capture+'-native-checkpoint.json'), E/(args.case+'.json')]
    snapshot, native, replay = [json.loads(p.read_text()) for p in paths]
    assert require_closed_history_data(snapshot) and replay['exit_code'] == 0
    assert replay['all_ranks_library_verified'] and replay['parameters']['captured_native_replay_diagnostic']
    assert replay['parameters']['native_restart_from'] == args.capture
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for result in [snapshot, native, replay]:
        for p,h in result['bindings'].items(): assert sha(p) == h, p
    source_name = native['source_case']
    state_path = Path('.agent-runtime/detached-launches')/(source_name+'-state.json')
    witnesses = live_workers(json.loads(state_path.read_text()), native['library_sha256'])
    source = Path('build/reference-model')/(source_name+'.e')
    reference = Path('build/reference-model')/(args.capture+'.e')
    current = Path('build/reference-model')/(args.case+'.e')
    with Dataset(current) as f:
        replay_times = np.asarray(f['time_whole'][:]); assert len(replay_times) == 2
    with Dataset(source) as f:
        source_times = np.asarray(f['time_whole'][:])
    indices = []
    for t in replay_times:
        matches = np.flatnonzero(abs(source_times-t) < 1e-12); assert len(matches) == 1
        indices.append(int(matches[0]))
    initial = fields(current, 0); expected_initial = fields(reference, -1)
    repeated = fields(source, indices[1]); again = fields(source, indices[1])
    assert set(repeated) == set(again)
    for key in repeated: np.testing.assert_array_equal(repeated[key], again[key])
    overlap = fields(current, -1)
    errors = dict(initial=compare(expected_initial, initial), loaded_overlap=compare(repeated, overlap))
    assert live_workers(json.loads(state_path.read_text()), native['library_sha256']) == witnesses
    saved = Path('build/reference-model')/(args.name+'-source-overlap.npz'); assert not saved.exists()
    np.savez_compressed(saved, **repeated)
    paths += [Path(__file__), reference, current, saved,
              Path(__file__).with_name('verify_live_native_initial_fields.py')]
    maximum = max(v for group in errors.values() for v in group.values())
    receipt = dict(scope=__doc__, passed=maximum < 5e-11, absolute_gate=5e-11,
        capture_case=args.capture, case=args.case, source_case=source_name,
        replay_times=replay_times.tolist(), errors=errors, maximum_absolute_field_difference=maximum,
        pressure_and_saturation_gauges_included=True, source_overlap_stable_double_capture=True,
        checkpoint_initial_and_one_step_replay_verified=maximum < 5e-11,
        complete_upstream_conservation_or_work_verified=False,
        production_restart_qualified=False, time_step_convergence_verified=False,
        live_source_witnesses=witnesses, bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(receipt, indent=2)+'\n')
    print(output, receipt['passed'], maximum, flush=True)
    assert receipt['passed'], 'Preserve failed native initialization or overlap.'


if __name__ == '__main__':
    main()
