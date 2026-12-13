"""Test PETSc diagonal linear-system scaling from a frozen native checkpoint.

Keep the finite material, published flow correction, loads, nonlinear gates,
row scales and adaptive time controls. Add only KSP diagonal scaling and a
one-step diagnostic stop. A completed execution needs independent physical
field audits; a cut-back step does not prove recovery of the original interval.
"""
from pathlib import Path
import argparse
import copy
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

from netCDF4 import Dataset
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', required=True); parser.add_argument('--app', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args(); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    snapshot = Path(args.snapshot); saved = json.loads(snapshot.read_text())
    archived = [Path(v['archived']) for v in saved['files'].values()]
    for v in saved['files'].values():
        assert sha(v['archived']) == v['sha256']
    original = Path(saved['input_snapshot']); text = original.read_text()
    control_source = original.with_name('input-control.json')
    parameters = copy.deepcopy(json.loads(control_source.read_text())['parameters'])
    assert parameters['beta_s'] == 0 and parameters['printed_trace']
    assert parameters['apparent_viscosity_geometry'] == 'source_Q1_vertex_reconstruction'
    assert '  petsc_options = ' not in text and '  num_steps = ' not in text
    app = Path(args.app).resolve(); library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(library); assert digest == saved['source_library_sha256']
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    base = Path('build/reference-model/wilson-landis')/args.name
    receipt = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not runtime.exists() and not receipt.exists() and not base.with_suffix('.e').exists()
    runtime.mkdir(); extra = ("  petsc_options = '-ksp_diagonal_scale'\n"
                            f"  num_steps = {saved['next_step']}\n")
    assert text.count('[Executioner]\n') == 1
    changed = text.replace('[Executioner]\n', '[Executioner]\n'+extra)
    assert changed.replace(extra, '') == text
    deck = runtime/'flow.i'; deck.write_text(changed)
    shutil.copyfile(saved['field_snapshot'], base.with_suffix('.e'))
    assert sha(base.with_suffix('.e')) == sha(saved['field_snapshot'])
    with Dataset(saved['field_snapshot']) as f:
        times = f['time_whole'][:].tolist()
    target = times[-1]+times[-1]-times[-2]
    parameters.update(name=args.name, app=str(app), mpi_ranks=4,
        native_recovery_snapshot=str(snapshot), native_recovery_inherited_frames=len(times),
        native_recovery_inherited_final_time=times[-1],
        linear_diagonal_scaling=True, scientific_field_acceptance=False,
        mpi_entrypoint_source=str(Path(__file__).resolve()))
    manifest = runtime/'input-control.json'
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=parameters,
        source_input_sha256=sha(original), input_sha256=sha(deck),
        only_input_changes=['KSP diagonal scaling', 'num_steps diagnostic stop'],
        expected_uncut_next_time=target,
        bindings={str(p): sha(p) for p in [snapshot, original, control_source]+archived}), indent=2)+'\n')
    command = ['mpiexec', '--bind-to', 'none', '-n', '4', str(app), '--n-threads=1', '-i', str(deck),
               '--recover', saved['native_checkpoint_prefix'], 'Outputs/file_base='+str(base)]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); env.pop('LD_PRELOAD', None)
    log = runtime/(args.name+'.log'); observed = {}
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
        handle = runtime/'handle.json'
        handle.write_text(json.dumps(dict(pid=child.pid, command=command), indent=2)+'\n')
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc', str(pid)); paths = {v.split()[-1]
                        for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if not paths or str(pid) in observed:
                        continue
                    rank = [v.split(b'=', 1)[1] for v in (proc/'environ').read_bytes().split(b'\0')
                            if v.startswith(b'OMPI_COMM_WORLD_RANK=')]
                    observed[str(pid)] = dict(pid=pid,
                        birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]),
                        rank=int(rank[0]) if rank else None, libraries={v: sha(v) for v in paths})
                    (runtime/'observed-ranks.json').write_text(json.dumps(observed, indent=2)+'\n')
                except (OSError, ValueError):
                    pass
            time.sleep(.1)
    verified = {r['rank'] for r in observed.values()} == set(range(4)) and all(
        set(r['libraries'].values()) == {digest} for r in observed.values())
    history = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    with Dataset(base.with_suffix('.e')) as f:
        final = float(f['time_whole'][-1]); frames = len(f['time_whole'])
        with Dataset(saved['field_snapshot']) as source:
            prefix_unchanged = np.array_equal(f['time_whole'][:len(times)], source['time_whole'][:])
            for key in source.variables:
                if key.startswith(('vals_nod_var', 'vals_elem_var', 'vals_glo_var')):
                    prefix_unchanged = prefix_unchanged and np.array_equal(
                        f[key][:len(times)], source[key][:])
    paths = [Path(__file__), snapshot, original, control_source, deck, manifest, log, app, library]+archived
    paths += [base.with_suffix(ext) for ext in ['.e', '.csv'] if base.with_suffix(ext).exists()]
    receipt.write_text(json.dumps(dict(scope=__doc__, parameters=parameters, command=command,
        exit_code=child.returncode, history=history, all_ranks_library_verified=verified,
        library_sha256=digest, library_unchanged=sha(library)==digest,
        observed_rank_processes=observed, inherited_frame_count=len(times), saved_frames=frames,
        inherited_prefix_unchanged=prefix_unchanged,
        expected_uncut_next_time=target, final_saved_time=final,
        original_interval_recovered=frames>len(times) and abs(final-target)<1e-10,
        scientific_field_acceptance=False, bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(receipt, child.returncode, verified, flush=True)
    assert child.returncode == 0 and verified and prefix_unchanged and sha(library) == digest


if __name__ == '__main__':
    main()
