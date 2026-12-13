"""Capture immutable accepted output from an explicitly capped physical run.

The copied NetCDF/CSV pair must be unchanged across capture and contain the
same complete time history. Live source worker births and mapped libraries
are checked before and after copying. A snapshot is never restart-qualified
and has no application exit code of its own.
"""
from pathlib import Path
import argparse
import copy
import csv
import hashlib
import json
import shutil
import time

import numpy as np
from netCDF4 import Dataset, chartostring

E = Path('validation/evidence/reference-model')
B = Path('build/reference-model')
R = Path('.agent-runtime/reference-model')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require_closed_history_data(record):
    """Accept completed-run data or a verified immutable snapshot, never intent."""
    if record.get('accepted_history_snapshot'):
        assert record['exit_code'] is None and record['snapshot_capture_passed']
        assert not record['snapshot_restart_qualified']
        for path, digest in record['bindings'].items(): assert sha(path) == digest, path
        capture_path = Path(record['snapshot_capture_manifest'])
        assert sha(capture_path) == record['snapshot_capture_manifest_sha256']
        capture = json.loads(capture_path.read_text())
        assert capture['passed'] and capture['immutable_pair_coherent']
        assert capture['snapshot_case'] == record['parameters']['name']
        assert capture['last_accepted_time'] == record['parameters']['end']
        return True
    assert record['exit_code'] == 0
    return True


def live_workers(state, expected_library):
    rows = []
    for worker in state['worker_placements']:
        proc = Path('/proc', str(worker['pid']))
        fields = proc.joinpath('stat').read_text().rsplit(')', 1)[1].split()
        assert int(fields[19]) == worker['birth_ticks']
        paths = {line.split()[-1] for line in proc.joinpath('maps').read_text().splitlines()
                 if 'libfour_phase_fracture-opt.so' in line}
        assert len(paths) == 1 and sha(next(iter(paths))) == expected_library
        rows.append(dict(pid=worker['pid'], birth_ticks=worker['birth_ticks'], rank=worker['rank'],
                         library_sha256=expected_library))
    assert rows
    return rows


def capture(source, name):
    output = E/(name+'.json'); assert not output.exists()
    runtime = R/name; runtime.mkdir(exist_ok=False)
    terminal_path = E/(source+'.json')
    state_path = Path('.agent-runtime/detached-launches')/(source+'-state.json')
    control_path = R/source/'input-control.json'
    source_terminal = terminal_path.exists()
    assert source_terminal, 'This reader accepts only a terminal timeout receipt.'
    state = None
    if source_terminal:
        run = json.loads(terminal_path.read_text())
        assert run['exit_code'] == 124 and run['all_ranks_library_verified']
        for p, h in run['bindings'].items(): assert sha(p) == h, p
        parameters = copy.deepcopy(run['parameters'])
        library = run['library_sha256']; witnesses = []
        source_exit = run['exit_code']; authority = terminal_path
    else:
        state = json.loads(state_path.read_text())
        assert state.get('stage') not in ['diagnostic_terminal', 'opening_history_terminal']
        control = json.loads(control_path.read_text())
        parameters = copy.deepcopy(control['parameters'])
        parent_path = Path(control['source']); parent = json.loads(parent_path.read_text())
        assert sha(parent_path) == control['source_sha256'] and parent['exit_code'] == 0
        library = parent['library_sha256']
        assert sha(Path(parameters['app']).resolve().parent/'lib/libfour_phase_fracture-opt.so.0') == library
        witnesses = live_workers(state, library)
        assert len(witnesses) == parameters['mpi_ranks']
        source_exit = None; authority = control_path
    assert parameters['material_interface'] == 'one_solid_s_g_w' and not parameters['matched']
    assert parameters['grain_compliance_choice'] == 'physical'
    assert parameters['beta_s'] == 1/parameters['material']['K_s']
    deck = R/source/'flow.i'
    if not source_terminal: assert sha(deck) == control['deck_sha256']
    else: assert sha(deck) == run['input_sha256']
    original_hashes = {str(B/(source+suffix)): sha(B/(source+suffix)) for suffix in ['.e', '.csv']}
    targets = []
    for suffix in ['.e', '.csv']:
        src, target = B/(source+suffix), B/(name+suffix)
        assert not target.exists(); shutil.copy2(src, target)
        assert sha(src) == original_hashes[str(src)] == sha(target), 'Source changed during capture; preserve and inspect.'
        targets.append(target)
    assert all(sha(p) == h for p, h in original_hashes.items()), 'Source pair changed during capture.'
    if state is not None: assert live_workers(state, library) == witnesses
    with targets[1].open() as stream: history = list(csv.DictReader(stream))
    with Dataset(targets[0]) as f:
        times = np.asarray(f['time_whole'][:]); assert len(times) > 1 and np.all(np.diff(times) > 0)
        assert len(times) == len(history)
        assert np.max(abs(times-np.array([float(row['time']) for row in history]))) < 1e-12
        assert f['connect1'].elem_type == 'QUAD9'
        bulk_nodes = np.unique(np.asarray(f['connect1'][:], int)-1)
        names = list(chartostring(f['name_nod_var'][:]))
        for n in ['ux', 'uy', 'd', 'pw', 'vwx', 'vwy']:
            values = f[f'vals_nod_var{names.index(n)+1}'][:, bulk_nodes]
            assert not np.any(np.ma.getmaskarray(values)) and np.all(np.isfinite(values)), n
        for n in f.variables:
            if n.startswith('vals_elem_var') and n.endswith('eb1') or n == 'vals_glo_var':
                values = f[n][:]
                assert not np.any(np.ma.getmaskarray(values)) and np.all(np.isfinite(values)), n
    last = float(times[-1]); assert last <= parameters['end']
    shutil.copy2(deck, runtime/'flow.i')
    original_parameters = copy.deepcopy(parameters)
    parameters.update(name=name, end=last, native_checkpoint_output=False,
                      snapshot_source_case=source, source_planned_end=original_parameters['end'])
    capture_path = runtime/'capture-manifest.json'
    capture_record = dict(passed=True, immutable_pair_coherent=True, snapshot_case=name,
                          source_case=source, source_execution_terminal_at_capture=source_terminal,
                          source_application_exit_code=source_exit, last_accepted_time=last,
                          source_parameters=original_parameters, source_pair_sha256=original_hashes,
                          before_and_after_live_library_witnesses=witnesses, recorded_unix=time.time(),
                          copied_pair_sha256={str(p): sha(p) for p in targets})
    capture_path.write_text(json.dumps(capture_record, indent=2)+'\n')
    paths = [Path(__file__), authority, deck, runtime/'flow.i', capture_path, *targets]
    result = dict(scope=__doc__, accepted_history_snapshot=True, snapshot_capture_passed=True,
                  snapshot_restart_qualified=False, exit_code=None,
                  source_execution_terminal_at_capture=source_terminal,
                  source_application_exit_code=source_exit, parameters=parameters,
                  history=history, library_sha256=library, all_ranks_library_verified=True,
                  input_sha256=sha(deck), snapshot_capture_manifest=str(capture_path),
                  snapshot_capture_manifest_sha256=sha(capture_path),
                  full_source_run_completion_verified=False,
                  physical_propagation_or_opening_verified=False,
                  bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    require_closed_history_data(result)
    print(output, 'snapshot only', last, 'source terminal', source_terminal, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); capture(args.source, args.name)


if __name__ == '__main__': main()
