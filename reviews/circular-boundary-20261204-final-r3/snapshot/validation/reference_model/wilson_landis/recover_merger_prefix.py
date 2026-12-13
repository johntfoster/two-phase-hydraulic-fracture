"""Recover measured prefixes when merger wrappers disappear without receipts.

The exit status and historical mapped-library observations remain unknown.
Reconstruction checks the frozen generated input, saved times and restart
continuity; it does not manufacture a successful execution receipt.
"""
from pathlib import Path
import argparse
import csv
import datetime
import hashlib
import importlib.util
import json
import re
import shutil
import sys

import numpy as np
from netCDF4 import Dataset, chartostring


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def recover(unit):
    name = f'merger-volume-h2-{unit}-mpi4-t3p5'
    parent = f'merger-volume-h2-{unit}-mpi4-preflight'
    evidence = Path('validation/evidence/reference-model')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')
    output = Path('build/reference-model/wilson-landis')
    target = evidence/(name+'-interrupted-prefix.json')
    assert not target.exists() and not (evidence/(name+'.json')).exists()
    state_path = Path('.agent-runtime')/f'merger-{unit}-full-state.json'
    state = json.loads(state_path.read_text())
    archive = Path('.archive/20261203-previous-work/interrupted-merger-states')
    archive.mkdir(exist_ok=True)
    archived_state = archive/(state_path.stem+'-'+digest(state_path)[:16]+'.json')
    if not archived_state.exists():
        shutil.copy2(state_path, archived_state)
    handle_path = runtime/(name+'-handle.json')
    handle = json.loads(handle_path.read_text())
    missing = {str(pid): not Path('/proc', str(pid)).exists()
               for pid in (state['pid'], handle['wrapper_pid'], handle['launcher_pid'])}
    assert all(missing.values()), 'An original handle still exists'
    for proc in Path('/proc').iterdir():
        if not proc.name.isdigit():
            continue
        try:
            parts = proc.joinpath('cmdline').read_bytes().decode().split('\0')
        except (FileNotFoundError, PermissionError):
            continue
        command = ' '.join(parts)
        assert not (name in command and
                    (parts[0].endswith('/four_phase_fracture-opt') or
                     any(p.endswith('/merger.py') for p in parts))), 'A matching simulation remains live'
    source_root = Path('.agent-runtime/merger-run-cohort')
    manifest_path = source_root/'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    assert all(digest(source_root/p) == h for p, h in manifest.items())
    folder = source_root/'validation/reference_model/wilson_landis'
    sys.path[:0] = [str(folder), str(folder.parent)]
    spec = importlib.util.spec_from_file_location('frozen_merger', folder/'merger.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    scratch = Path('.agent-runtime/recovered-merger-inputs')
    scratch.mkdir(exist_ok=True)
    generated = scratch/(name+'.i')
    p = module.generate(generated, spacing=2., dt=.005, end=3.5, compressibility_unit=unit)
    text = generated.read_text()
    input_path = runtime/(name+'.i')
    actual = input_path.read_text()
    checkpoint = re.search(r'^  restart_file_base = (.+)$', actual, re.M).group(1)
    old_path = evidence/(parent+'.json')
    old = json.loads(old_path.read_text())
    assert old['exit_code'] == 0 and old['all_rank_library_bindings_validated']
    start = float(old['history'][-1]['time'])
    text, count = re.subn(r'^\[Mesh\]\n.*?^\[\]\n',
        lambda match: '[Mesh]\n  file = '+checkpoint+'-mesh.cpa.gz\n[]\n', text, flags=re.M | re.S)
    assert count == 1
    text, count = re.subn(r'^\[ICs\]\n.*?^\[\]\n', '', text, flags=re.M | re.S)
    assert count == 1
    text = text.replace('[Problem]\n', f'[Problem]\n  restart_file_base = {checkpoint}\n')
    text = text.replace('[Executioner]\n', f'[Executioner]\n  start_time = {start:.17g}\n')
    assert text == actual, 'Frozen input reconstruction differs'
    with (output/(name+'.csv')).open() as stream:
        rows = list(csv.DictReader(stream))
    exodus = output/(name+'.e')
    continuity = 0.
    with Dataset(exodus) as mesh, Dataset(output/(parent+'.e')) as previous:
        times = np.asarray(mesh['time_whole'][:])
        assert np.all(np.diff(times) > 0) and times[-1] < p['end']
        assert np.max(abs(times-np.array([float(r['time']) for r in rows]))) < 1e-12
        assert abs(times[0]-start) < 1e-12
        for field in ('connect1', 'coordx', 'coordy'):
            assert np.array_equal(mesh[field][:], previous[field][:])
        for kind, fields, suffix in [('nod', ('ux', 'uy', 'qx', 'qy', 'd', 'pw'), ''),
                                     ('elem', ('pressure_cell', 'water_mass_cell'), 'eb1')]:
            names = list(chartostring(mesh[f'name_{kind}_var'][:]))
            old_names = list(chartostring(previous[f'name_{kind}_var'][:]))
            for field in fields:
                current = np.asarray(mesh[f'vals_{kind}_var{names.index(field)+1}{suffix}'][0])
                last = np.asarray(previous[f'vals_{kind}_var{old_names.index(field)+1}{suffix}'][-1])
                continuity = max(continuity, float(np.max(abs(current-last))))
        assert continuity < 1e-12
    log_path = runtime/(name+'.log')
    log = log_path.read_text(errors='replace')
    assert 'Finished Executing' not in log
    p.update(mpi_ranks=4, restart_from=parent, restart_time=start,
             restart_receipt_sha256=digest(old_path))
    hashes = {str(f): digest(f) for f in (input_path, exodus, output/(name+'.csv'), log_path,
                                         handle_path, archived_state, old_path, manifest_path, Path(__file__))}
    result = dict(scope='Interrupted saved merger prefix only; no completed trajectory or successful execution claim',
                  case=name, parameters=p, exit_code=None, history=rows,
                  interrupted_prefix_witness=dict(recorded_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                      original_handles_missing=missing, matching_simulation_absent=True,
                      exact_frozen_input_reconstruction=True, restart_field_continuity_defect=continuity,
                      final_saved_time=float(times[-1]), requested_end_time=p['end'],
                      source_manifest=str(manifest_path), sha256=hashes),
                  input_sha256=digest(input_path), all_rank_library_bindings_validated=False,
                  historical_execution_binding='Original wrapper exited without a receipt; mapped-library and terminal-exit observations are unavailable. Frozen input provenance and subsequent independent field checks do not replace them.',
                  limitation='The reason for process disappearance is unknown. This prefix cannot pass a completed execution gate or authorize continuation as a successful run.')
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(receipt=str(target), final_time=float(times[-1]), exit_code=None,
                         restart_field_continuity_defect=continuity), indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--unit', choices=['sigma0', 'Eprime'], required=True)
    recover(parser.parse_args().unit)
