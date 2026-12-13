"""Close a deliberately stopped endpoint without advancing its accepted history.

This is a native recovery and termination check, not a replacement execution
status for the original producer. Physical audits remain separate.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

import numpy as np
from netCDF4 import Dataset
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source'); p.add_argument('--proof', required=True)
    p.add_argument('--name', required=True); p.add_argument('--cpu', type=int, default=4)
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    source = E/(a.source+'.json'); run = json.loads(source.read_text())
    proof = Path(a.proof); stop = json.loads(proof.read_text())
    assert run['exit_code'] != 0 and run['all_ranks_library_verified'] and run['library_unchanged']
    assert stop['case'] == a.source and 'SIGTERM' in stop['signal']
    for path, digest in run['bindings'].items(): assert sha(path) == digest, path
    for row in stop['files']: assert sha(row['copy']) == row['sha256']
    field = B/(a.source+'.e')
    with Dataset(field) as f: times = np.asarray(f['time_whole'][:])
    np.testing.assert_array_equal(times, stop['accepted_times'])
    tolerance = 1e-10
    assert 0 < run['parameters']['end']-times[-1] < tolerance
    app = Path(run['parameters']['app']).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == run['library_sha256']
    original = Path(run['command'][run['command'].index('-i')+1])
    text = original.read_text(); assert 'timestep_tolerance' not in text
    assert text.count('[Executioner]') == 1
    text = text.replace('[Executioner]', '[Executioner]\n  timestep_tolerance = 1e-10')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/a.name
    output = E/(a.name+'.json'); base = B/a.name
    assert not runtime.exists() and not output.exists() and not base.with_suffix('.e').exists()
    runtime.mkdir(); deck = runtime/'flow.i'; deck.write_text(text)
    archive = Path('.archive')/(a.name+'-native-source'); archive.mkdir()
    step = f'{len(times)-1:04d}'; groups = sorted(Path(str(field.with_suffix(''))+'_cp').glob(step+'-*'))
    assert len(groups) == 2
    frozen = []
    for group in groups:
        target = archive/group.name
        if group.is_dir(): shutil.copytree(group, target)
        else: shutil.copy2(group, target)
        frozen += [v for v in target.rglob('*') if v.is_file()] if target.is_dir() else [target]
    shutil.copy2(field, base.with_suffix('.e')); shutil.copy2(field.with_suffix('.csv'), base.with_suffix('.csv'))
    command = [str(Path(sys.prefix)/'bin/mpiexec'), '--bind-to', 'none', '-n', '1', str(app),
               '--n-threads=1', '-i', str(deck), '--recover', str((archive/step).resolve()),
               'Outputs/file_base='+str(base)]
    os.sched_setaffinity(0, {a.cpu}); observed = {}; started = time.time()
    log = runtime/(a.name+'.log')
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                 env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc')/str(pid)
                    loaded = {v.split()[-1] for v in (proc/'maps').read_text().splitlines()
                              if 'libfour_phase_fracture-opt.so.' in v}
                    if loaded: observed[str(pid)] = {v: sha(v) for v in loaded}
                except OSError: pass
            time.sleep(.02)
    with Dataset(base.with_suffix('.e')) as f: final_times = np.asarray(f['time_whole'][:])
    np.testing.assert_array_equal(times, final_times)
    # No output field, mask or metadata may change during zero-advance closure.
    with Dataset(field) as f, Dataset(base.with_suffix('.e')) as g:
        assert set(f.variables) == set(g.variables)
        for key in f.variables: np.testing.assert_array_equal(f[key][:], g[key][:], err_msg=key)
    verified = bool(observed) and all(set(row.values()) == {run['library_sha256']} for row in observed.values())
    parameters = dict(run['parameters'], name=a.name, native_recovery_from=a.source,
                      native_recovery_inherited_frames=len(times), expected_new_advances=0,
                      endpoint_closure_only=True, timestep_tolerance=tolerance)
    paths = [Path(__file__), source, proof, original, deck, app, library, field,
             base.with_suffix('.e'), base.with_suffix('.csv'), log, *frozen]
    result = dict(scope=__doc__, parameters=parameters, command=command, exit_code=child.returncode,
                  original_execution_exit_code=run['exit_code'], original_trajectory_receipt=str(source),
                  input_sha256=sha(deck), library_sha256=sha(library), library_unchanged=sha(library)==run['library_sha256'],
                  all_ranks_library_verified=verified, observed_rank_processes=observed,
                  history=list(csv.DictReader(base.with_suffix('.csv').open())),
                  elapsed_seconds=time.time()-started, zero_new_advances_and_all_saved_variables_identical=True,
                  full_KGD_agreement_verified=False, bindings={str(v):sha(v) for v in paths})
    output.write_text(json.dumps(result, indent=2)+'\n'); print(output, flush=True)
    assert child.returncode == 0 and verified


if __name__ == '__main__': main()
