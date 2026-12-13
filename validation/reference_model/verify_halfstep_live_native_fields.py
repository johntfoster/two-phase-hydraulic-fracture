"""Check native initial fields for an explicitly documented half-step restart.

The unchanged 5e-11 field gate compares every nodal and elemental field.
Accept a timestep change only when a bound input/time-control receipt proves
an explicit reset to half the successful source timestep. This verifies
initial transfer, not subsequent temporal accuracy, mass or work.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from netCDF4 import Dataset
from mpi_case_runner import descendants


def capture(path, index):
    with Dataset(path) as f:
        result = {key: np.asarray(f[key][:]).copy() for key in
                  ['coordx', 'coordy', 'name_nod_var', 'name_elem_var']}
        for key in f.variables:
            if key.startswith('connect'): result[key] = np.asarray(f[key][:]).copy()
            if key.startswith(('vals_nod_var', 'vals_elem_var')):
                value = f[key][index]
                assert not np.any(np.ma.getmaskarray(value))
                result[key] = np.asarray(value).copy(); assert np.all(np.isfinite(result[key]))
        result['time'] = np.asarray(float(f['time_whole'][index]))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source'); p.add_argument('case'); p.add_argument('--name', required=True)
    p.add_argument('--time-control', type=Path, required=True)
    a = p.parse_args(); E = Path('validation/evidence/reference-model')
    source_path = E/(a.source+'.json'); source = json.loads(source_path.read_text())
    assert source['exit_code'] == 0 and source['all_ranks_library_verified']
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for path, digest in source['bindings'].items(): assert sha(path) == digest, path
    runtime = Path('.agent-runtime/reference-model')/a.case
    control_path = runtime/'input-control.json'; control = json.loads(control_path.read_text())
    parameters = control['parameters']
    assert parameters['native_restart_from'] == a.source
    assert parameters['native_restart_receipt_sha256'] == sha(source_path)
    assert sha(control['deck']) == control['deck_sha256']
    time_control = json.loads(a.time_control.read_text())
    assert time_control['passed']
    assert time_control['only_time_and_factor_controls_differ_after_qualified_native_initialization']
    assert not time_control['physics_and_viscosities_changed']
    assert control['explicit_time_step_reset'] and parameters['reset_native_dt']
    assert a.time_control.is_file()
    assert str(source_path) in time_control['bindings']
    assert str(control_path) in time_control['bindings']
    for path, digest in time_control['bindings'].items():
        assert sha(path) == digest, path
    assert parameters['dt'] == source['parameters']['dt']/2
    assert time_control['actual_first_dt'] == parameters['dt']
    assert time_control['nonlinear_abs_rel_tolerances'] == [1e-13, 1e-13]
    assert '  reset_dt = true\n' in Path(control['deck']).read_text()
    for key in ['material', 'gas', 'rate', 'source_start_time', 'well_half_width',
                'quadrature_order', 'condense_solid_velocity', 'pressure_jump_evaluation']:
        assert parameters[key] == source['parameters'][key], key
    handle_path = runtime/(a.case+'-handle.json'); handle = json.loads(handle_path.read_text())
    assert str(runtime/'flow.i') in handle['command']
    observed = []
    for pid in descendants(handle['pid']):
        try:
            proc = Path('/proc', str(pid))
            libraries = {str(Path(line.split()[-1]).resolve()) for line in (proc/'maps').read_text().splitlines()
                         if 'libfour_phase_fracture-opt.so' in line}
            if not libraries: continue
            rank = int(next(value.split(b'=', 1)[1] for value in (proc/'environ').read_bytes().split(b'\0')
                            if value.startswith(b'OMPI_COMM_WORLD_RANK=')))
            hashes = {path: sha(path) for path in libraries}
            assert set(hashes.values()) == {source['library_sha256']}
            observed.append(dict(pid=pid, rank=rank,
                birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]), libraries=hashes))
        except (FileNotFoundError, ProcessLookupError):
            continue
    assert {v['rank'] for v in observed} == set(range(parameters['mpi_ranks']))
    source_field = Path('build/reference-model')/(a.source+'.e')
    live_field = Path('build/reference-model')/(a.case+'.e')
    before = capture(source_field, -1); initial = capture(live_field, 0); repeated = capture(live_field, 0)
    assert set(before) == set(initial) == set(repeated)
    errors = {}
    for key in before:
        np.testing.assert_array_equal(initial[key], repeated[key])
        if key.startswith(('vals_nod_var', 'vals_elem_var')):
            errors[key] = float(np.max(abs(before[key]-initial[key])))
        elif key == 'time':
            assert abs(float(before[key])-float(initial[key])) < 1e-12
        else:
            np.testing.assert_array_equal(before[key], initial[key])
    snapshot = Path('build/reference-model')/(a.name+'-initial.npz')
    out = E/(a.name+'.json'); assert not out.exists() and not snapshot.exists()
    np.savez_compressed(snapshot, **initial)
    maximum = max(errors.values()); passed = maximum < 5e-11
    paths = [Path(__file__), a.time_control, source_path, source_field, control_path, Path(control['deck']), handle_path, snapshot]
    out.write_text(json.dumps(dict(scope=__doc__, source=a.source, case=a.case,
        initial_snapshot=str(snapshot), capture_source_path=str(live_field),
        source_final_time=float(before['time']), native_initial_time=float(initial['time']),
        stable_double_capture=True, source_dt=source['parameters']['dt'], reset_dt=parameters['dt'],
        timestep_accuracy_verified=False, errors=errors, maximum_absolute_field_difference=maximum,
        absolute_gate=5e-11, passed=passed, observed_rank_processes=observed,
        material_history_or_subsequent_balances_verified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, maximum, passed, flush=True); assert passed


if __name__ == '__main__':
    main()
