"""Check saved source-free field stationarity without claiming solve completion.

Bind stable initial slices rather than the growing Exodus file. This field
control supplements independent mass/work gates; it cannot accept later load.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from accepted_history_snapshot import live_workers
from verify_live_native_initial_fields import capture


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    out = E/(args.name+'.json'); assert not out.exists()
    runtime = Path('.agent-runtime/reference-model')/args.case
    control_path = runtime/'input-control.json'; control = json.loads(control_path.read_text())
    p = control['parameters']; assert p['gas'] == 0. and p['material_interface'] == 'one_solid_s_g_w'
    assert p['grain_compliance_choice'] == 'physical' and p['beta_s'] == 1/p['material']['K_s']
    qualification_path = Path(p['refined_backend_qualification'])
    qualification = json.loads(qualification_path.read_text()); assert qualification['passed']
    sha = lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for result in [control, qualification]:
        for path,digest in result['bindings'].items(): assert sha(path) == digest, path
    state_path = Path('.agent-runtime/detached-launches')/(args.case+'-state.json')
    state = json.loads(state_path.read_text()); assert state.get('stage') != 'diagnostic_terminal'
    witnesses = live_workers(state, qualification['library_sha256'])
    field = Path('build/reference-model')/(args.case+'.e')
    initial, unforced = capture(field, 0), capture(field, 1)
    for index, expected in enumerate([initial, unforced]):
        repeated = capture(field, index)
        assert set(repeated) == set(expected)
        for key in repeated: np.testing.assert_array_equal(repeated[key], expected[key])
    t0, t1 = float(initial['time']), float(unforced['time'])
    assert t1 > t0 and t1 <= p['source_start_time']+1e-12
    errors = {}
    assert set(initial) == set(unforced)
    for key in initial:
        if key.startswith(('vals_nod_var', 'vals_elem_var')):
            errors[key] = float(np.max(abs(initial[key]-unforced[key])))
        elif key != 'time':
            np.testing.assert_array_equal(initial[key], unforced[key])
    assert live_workers(json.loads(state_path.read_text()), qualification['library_sha256']) == witnesses
    saved = Path('build/reference-model')/(args.name+'-slices.npz'); assert not saved.exists()
    np.savez_compressed(saved, **{'initial_'+k:v for k,v in initial.items()},
                        **{'unforced_'+k:v for k,v in unforced.items()})
    maximum = max(errors.values()); passed = maximum < 5e-11
    paths = [Path(__file__), control_path, qualification_path, saved,
             Path(__file__).with_name('verify_live_native_initial_fields.py')]
    out.write_text(json.dumps(dict(scope=__doc__, case=args.case, passed=passed,
        times=[t0,t1], stable_double_capture=True, maximum_absolute_field_increment=maximum,
        absolute_gate=5e-11, field_increments=errors, live_rank_witnesses=witnesses,
        source_execution_complete=False, loaded_step_accepted=False,
        independent_mass_work_or_opening_verified=False,
        growing_source_path=str(field), bindings={str(path):sha(path) for path in paths}), indent=2)+'\n')
    print(out, passed, maximum, flush=True)
    assert passed, 'Preserve failed unforced-field stationarity.'


if __name__ == '__main__':
    main()
