"""Close an immutable accepted snapshot while its original producer continues.

Recover its actual saved checkpoint with zero new advances. Accept the
original input-control schema used by the preserved viscosity bracket. Preserve the
unknown producer exit status and original requested endpoint. Independent
physical audits and fresh native-field decoding remain mandatory.
"""
from pathlib import Path
import argparse
import copy
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import numpy as np
from netCDF4 import Dataset

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--proof', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpus', type=int, nargs='+', required=True)
    parser.add_argument('--wall-limit-seconds', type=float, default=900)
    a = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    source = Path(a.proof)
    stop = json.loads(source.read_text())
    for path,digest in stop['bindings'].items():assert sha(path)==digest,path
    assert stop['source_case']==a.source and stop['snapshot_integrity_verified']
    assert stop['source_application_exit_code'] is None and not stop['producer_interrupted']
    assert stop['nonlinear_convergence_witness'] and stop['all_source_bytes_stable_during_snapshot']
    copies={row['source']:Path(row['archived']) for row in stop['preserved_files']}
    config_path=(Path(stop['archived_input_control']) if stop.get('input_config_kind')=='input-control' else copies[str(E/(a.source+'-input.json'))])
    config=json.loads(config_path.read_text())
    p=copy.deepcopy(config['parameters'])
    source_libraries={digest for rank in stop['source_MPI_processes_confirmed_live'] for digest in rank['libraries'].values()}
    assert len(source_libraries)==1
    run=dict(parameters=p,library_sha256=source_libraries.pop(),exit_code=None)
    proof=source
    ranks=p['mpi_ranks'];assert ranks==len(a.cpus)==len(set(a.cpus))
    field=Path(stop['archived_field'])
    with Dataset(field) as f:times=np.asarray(f['time_whole'][:])
    assert len(times)==stop['accepted_saved_states']
    np.testing.assert_array_equal(times,stop['accepted_physical_times'])
    end=float(times[-1]);assert 0<end<p['end']
    original=(copies[str(Path('.agent-runtime/reference-model/wilson-landis')/a.source/'flow.i')] if stop.get('input_config_kind')=='input-control' else copies[config['deck']])
    text=original.read_text()
    assert sha(original)==(config['input_sha256'] if stop.get('input_config_kind')=='input-control' else config['bindings'][config['deck']])
    sync=re.findall(r'^  timestep_tolerance = (.+)$',text,re.M)
    assert len(sync)==1
    tolerance=float(sync[0])
    assert tolerance==p.get('timestep_tolerance',tolerance)
    assert 0<tolerance<1e-6*float(np.min(np.diff(times)))
    text, count = re.subn(r'^  end_time = .*$', '  end_time = '+repr(end), text, flags=re.M)
    assert count == 1
    restored = re.sub(r'^  end_time = .*$', re.search(r'^  end_time = .*$', original.read_text(), re.M)[0], text, flags=re.M)
    assert restored == original.read_text()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/a.name
    base = B/a.name
    output = E/(a.name+'.json')
    assert not runtime.exists() and not output.exists() and not base.with_suffix('.e').exists()
    runtime.mkdir()
    deck = runtime/'flow.i'
    deck.write_text(text)
    archive = Path('.archive')/(a.name+'-native-source')
    archive.mkdir()
    explicit_native=Path(stop['archived_native_checkpoint'])
    step=explicit_native.name
    assert step==stop['native_checkpoint_counter']
    cpdir=explicit_native.parent
    groups = list(cpdir.glob(step+'-*'))
    assert {g.name for g in groups} == {step+'-mesh.cpa.gz',
        *[step+f'-restart-{rank}.rd' for rank in range(ranks)]}
    frozen = {}
    for group in groups:
        for f in group.rglob('*') if group.is_dir() else [group]:
            if not f.is_file():
                continue
            h = sha(f)
            target = archive/f.relative_to(cpdir)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, target)
            assert sha(target) == sha(f) == h
            frozen[str(target)] = h
    assert frozen
    for suffix in ['.e', '.csv']:
        shutil.copyfile(field.with_suffix(suffix), base.with_suffix(suffix))
        assert sha(field.with_suffix(suffix)) == sha(base.with_suffix(suffix))
    app = Path(p['app']).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == run['library_sha256']
    command = [str(Path(sys.prefix)/'bin/mpiexec'), '--bind-to', 'none', '-n', str(ranks),
        str(app), '--n-threads=1', '-i', str(deck), '--recover', str((archive/step).resolve()),
        'Outputs/file_base='+str(base)]
    os.sched_setaffinity(0, set(a.cpus))
    log = runtime/(a.name+'.log')
    started = time.time()
    observed = {}
    resource_guard = None
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
            env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
        (runtime/'handle.json').write_text(json.dumps(dict(pid=child.pid,
            birth_ticks=int(Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()[19]),
            command=command), indent=2)+'\n')
        launcher_birth = int(Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()[19])
        while child.poll() is None:
            if time.time()-started > a.wall_limit_seconds:
                stat = Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()
                assert int(stat[19]) == launcher_birth
                resource_guard = 'Declared zero-advance closure wall limit; terminated owned MPI launcher.'
                child.terminate()
                child.wait(timeout=30)
                break
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc', str(pid))
                    libs = {v.split()[-1] for v in (proc/'maps').read_text().splitlines()
                            if 'libfour_phase_fracture-opt.so.' in v}
                    if not libs or str(pid) in observed:
                        continue
                    rank = int(next(v.split(b'=', 1)[1] for v in (proc/'environ').read_bytes().split(b'\0')
                                    if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                    observed[str(pid)] = dict(rank=rank,
                        birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]),
                        libraries={v:sha(v) for v in libs})
                except (OSError, StopIteration):
                    pass
            time.sleep(.05)
    with Dataset(field) as f, Dataset(base.with_suffix('.e')) as g:
        assert set(f.variables) == set(g.variables)
        for key in f.variables:
            np.testing.assert_array_equal(f[key][:], g[key][:], err_msg=key)
    verified = ({v['rank'] for v in observed.values()} == set(range(ranks)) and
        all(set(v['libraries'].values()) == {run['library_sha256']} for v in observed.values()))
    inherited = p['native_recovery_inherited_frames']
    trajectory = dict(p, end=end, comparison_end=end/p['time_scale'],
                      expected_new_advances=len(times)-inherited)
    p.update(name=a.name, end=end, comparison_end=end/p['time_scale'],
        endpoint_closure_only=True, native_recovery_from=a.source,
        native_recovery_inherited_frames=len(times), expected_new_advances=0)
    paths = [Path(__file__), source, proof, original, deck, app, library,
        field, field.with_suffix('.csv'), base.with_suffix('.e'), base.with_suffix('.csv'), log,
        *map(Path, frozen)]
    result = dict(scope=__doc__, parameters=p, command=command, exit_code=child.returncode,
        resource_guard=resource_guard, original_execution_exit_code=None, original_source_snapshot=str(source),
        source_was_still_running_at_snapshot=True, source_producer_interrupted=False,
        closed_trajectory_parameters=trajectory, original_requested_endpoint_preserved=True,
        input_sha256=sha(deck), library_sha256=sha(library),
        library_unchanged=sha(library)==run['library_sha256'],
        all_ranks_library_verified=verified, observed_rank_processes=observed,
        history=list(csv.DictReader(base.with_suffix('.csv').open())),
        elapsed_seconds=time.time()-started,
        zero_new_advances_and_all_saved_variables_identical=True,
        full_KGD_agreement_verified=False, bindings={str(v):sha(v) for v in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, flush=True)
    assert child.returncode == 0 and verified


if __name__ == '__main__':
    main()
