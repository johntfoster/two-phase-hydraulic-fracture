"""Test nonlinear stopping separately from fixed physical acceptance gates.

Freeze the low-storage run's latest accepted native checkpoint. Change
only the absolute nonlinear stopping threshold and observation endpoint in a
separate same-library replay. Preserve the live run and its original controls.
The independent damage gate remains 1e-12; mass, work and domain gates retain
their original values. A successful execution is not physical acceptance.
"""
from pathlib import Path
import argparse
import copy
import csv
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import time
from netCDF4 import Dataset
from capture_wl_diagnostic_states import sha, witnesses

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture')
    parser.add_argument('--name', required=True)
    parser.add_argument('--nl-abs-tol', type=float, required=True)
    parser.add_argument('--step', type=float, default=.078125)
    a = parser.parse_args()
    assert a.nl_abs_tol > 0 and a.step > 0
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    R = Path('.agent-runtime/reference-model/wilson-landis')
    source = E/(a.capture+'.json')
    capture = json.loads(source.read_text())
    assert capture['passed'] and capture['reconstructed_input_control_used']
    for path, digest in capture['bindings'].items():
        assert sha(path) == digest, path
    p = copy.deepcopy(capture['parameters'])
    assert p['beta_s'] == 0 and p['water_bulk'] == 0 and p['reference_solid_fraction'] > .9999
    assert p['nl_abs_tol'] == 1e-12 and a.nl_abs_tol == 1e-11
    case = capture['source_case']
    runtime = R/a.name
    base = B/a.name
    out = E/(a.name+'.json')
    assert not runtime.exists() and not base.with_suffix('.e').exists() and not out.exists()
    app = Path(p['app']).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest = sha(library)
    assert digest == capture['source_worker_witnesses_before_and_after']['workers'][0]['library_sha256']
    handle = json.loads((R/case/(case+'-handle.json')).read_text())
    terminal_path = E/(case+'.json')
    terminal = None
    if terminal_path.exists():
        terminal = json.loads(terminal_path.read_text())
        assert terminal['all_ranks_library_verified'] and terminal['library_sha256'] == digest
        for path, expected in terminal['bindings'].items():
            assert sha(path) == expected, path
        before = None
    else:
        before = witnesses(handle, app, digest, 2)
    field = B/(case+'.e')
    field_digest = sha(field)
    with Dataset(field) as f:
        times = f['time_whole'][:].tolist()
    assert times[-1] == capture['last_exported_time']
    cpdir = B/(case+'_cp')
    step = f'{len(times)-1:04d}'
    groups = sorted(cpdir.glob(step+'-*'))
    assert len(groups) == 3 and any(v.name.endswith('-mesh.cpa.gz') for v in groups)
    paths = sorted(path for group in groups for path in group.rglob('*') if path.is_file())
    assert paths and shutil.disk_usage('.').free > 2*1024**3 + field.stat().st_size + sum(v.stat().st_size for v in paths)
    hashes = {str(path):sha(path) for path in paths}
    archive = Path('.archive')/(a.name+'-native-source')
    archive.mkdir(exist_ok=False)
    frozen = {}
    for path in paths:
        target = archive/path.relative_to(cpdir)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        assert sha(target) == hashes[str(path)] == sha(path)
        frozen[str(target)] = sha(target)
    runtime.mkdir()
    shutil.copyfile(field, base.with_suffix('.e'))
    assert sha(base.with_suffix('.e')) == field_digest == sha(field)
    if terminal is None:
        assert witnesses(handle, app, digest, 2) == before
    else:
        assert sha(field) == terminal['bindings'][str(field)]
    original = R/case/'flow.i'
    text = original.read_text()
    assert sha(original) == capture['bindings'][str(original)]
    end = times[-1]+a.step
    new, count = re.subn(r'^  nl_abs_tol = .+$', f'  nl_abs_tol = {a.nl_abs_tol!r}', text, flags=re.M)
    assert count == 1
    new, count = re.subn(r'^  end_time = .+$', f'  end_time = {end!r}', new, flags=re.M)
    assert count == 1
    restored = re.sub(r'^  nl_abs_tol = .+$', re.search(r'^  nl_abs_tol = .+$', text, re.M).group(), new, flags=re.M)
    restored = re.sub(r'^  end_time = .+$', re.search(r'^  end_time = .+$', text, re.M).group(), restored, flags=re.M)
    assert restored == text
    deck = runtime/'flow.i'
    deck.write_text(new)
    p.update(name=a.name, app=str(app), mpi_ranks=2, end=end,
             comparison_end=end/p['time_scale'], nl_abs_tol=a.nl_abs_tol,
             independent_damage_abs_gate=1e-12,
             source_nl_abs_tol=1e-12, native_recovery_from=case,
             native_recovery_inherited_frames=len(times), native_recovery_inherited_final_time=times[-1],
             new_control_step=a.step, native_recovery_used=True,
             source_execution_state='live' if terminal is None else 'terminal_accepted_prefix',
             source_execution_exit_code=None if terminal is None else terminal['exit_code'],
             initialization='same-library accepted native state, exact source fields and material history')
    manifest = runtime/'input-control.json'
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=p, input_sha256=sha(deck),
        source_capture=str(source), source_exodus_sha256=field_digest,
        source_checkpoint_hashes=hashes, frozen_checkpoint_hashes=frozen,
        independent_physical_gates_changed=False), indent=2)+'\n')
    checkpoint = (archive/step).resolve()
    command = ['mpiexec', '--bind-to', 'none', '-n', '2', str(app), '--n-threads=1',
               '-i', str(deck), '--recover', str(checkpoint), 'Outputs/file_base='+str(base)]
    resource.setrlimit(resource.RLIMIT_AS, (12*1024**3, 12*1024**3))
    os.sched_setaffinity(0, {14, 15})
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
    env.pop('LD_PRELOAD', None)
    observed = {}
    log = runtime/(a.name+'.log')
    started = time.time()
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
        (runtime/'handle.json').write_text(json.dumps(dict(pid=child.pid,command=command),indent=2)+'\n')
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc',str(pid))
                    loaded = {v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if not loaded or str(pid) in observed:
                        continue
                    rank = int(next(v.split(b'=',1)[1] for v in proc.joinpath('environ').read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                    observed[str(pid)] = dict(rank=rank, birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]),libraries={v:sha(v) for v in loaded})
                except (OSError, StopIteration):
                    pass
            time.sleep(.2)
    verified = {v['rank'] for v in observed.values()} == {0,1} and all(set(v['libraries'].values()) == {digest} for v in observed.values())
    history = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    paths = [Path(__file__), source, original, deck, manifest, log, app, library,
             base.with_suffix('.e'), *[Path(v) for v in frozen]]
    if base.with_suffix('.csv').exists(): paths.append(base.with_suffix('.csv'))
    if terminal is not None: paths.append(terminal_path)
    result = dict(scope=__doc__, parameters=p, command=command, exit_code=child.returncode,
        history=history, all_ranks_library_verified=verified, observed_rank_processes=observed,
        library_sha256=digest, library_unchanged=sha(library)==digest, input_sha256=sha(deck),
        elapsed_seconds=time.time()-started, independent_physical_gates_changed=False,
        source_checkpoint_frozen=True, KGD_agreement_verified=False, physical_acceptance=False,
        bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out, child.returncode, verified, flush=True)


if __name__ == '__main__':
    main()
