"""Test a changed adaptive growth target from an audited native state.

Preserve material, flow correction, native history, row scales, convergence
tolerances, maximum step and MPI count. Change only the final comparison
time and the iteration target controlling step growth. New trajectory and
time-resolution audits remain necessary.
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source'); parser.add_argument('--name', required=True)
    parser.add_argument('--comparison-end', type=float, required=True)
    parser.add_argument('--optimal-iterations', type=int, required=True)
    for kind in ['damage', 'mass', 'admissibility', 'work']:
        parser.add_argument('--'+kind+'-gate', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    source = E/(args.source+'.json'); run = json.loads(source.read_text())
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    p = copy.deepcopy(run['parameters'])
    previous_optimal_iterations = p['optimal_iterations']
    assert previous_optimal_iterations < args.optimal_iterations <= 20
    assert p['material_interface'] == 'one_solid_s_g_w' and p['beta_s'] == 0
    assert p['water_bulk'] == 0 and p['printed_trace']
    assert p['apparent_viscosity_geometry'] == 'source_Q1_vertex_reconstruction'
    assert p['grain_compliance_choice'] == 'explicit_zero'
    ranks = int(p['mpi_ranks']); assert ranks == 1
    target_end = args.comparison_end*p['time_scale']
    assert target_end > p['end']
    gates = {}
    for kind in ['damage', 'mass', 'admissibility', 'work']:
        path = E/(getattr(args, kind+'_gate')+'.json'); record = json.loads(path.read_text())
        assert record['passed'] and record['case'] == args.source, kind
        for item, digest in record['bindings'].items():
            assert sha(item) == digest, item
        if kind == 'damage':
            assert record['gates']['common_scaled_inactive_damage_l2'] == 1e-12
        if kind == 'mass':
            assert record['scalar_precision_qualification']['passed']
            assert record['original_mass_audit_bytecode_unchanged']
        if kind == 'admissibility':
            assert record['raw_fields_used_without_clipping']
        if kind == 'work':
            assert record['relative_work_gate'] == 2e-6
        gates[kind] = dict(receipt=str(path), sha256=sha(path))
    app = Path(run['command'][run['command'].index('-i')-2]).resolve()
    assert app.name == 'four_phase_fracture-opt'
    library = (app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    digest = sha(library); assert digest == run['library_sha256']
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    base = Path('build/reference-model/wilson-landis')/args.name
    receipt = E/(args.name+'.json')
    assert not runtime.exists() and not base.with_suffix('.e').exists() and not receipt.exists()
    runtime.mkdir()
    original = Path(run['command'][run['command'].index('-i')+1])
    text = original.read_text()
    old_end = f"  end_time = {p['end']}\n"
    new_end = f"  end_time = {target_end}\n"
    assert text.count(old_end) == 1
    deck = runtime/'flow.i'; deck.write_text(text.replace(old_end, new_end))
    assert deck.read_text().replace(new_end, old_end) == text
    before_target = f"    optimal_iterations = {previous_optimal_iterations}\n"
    after_target = f"    optimal_iterations = {args.optimal_iterations}\n"
    intermediate = deck.read_text(); assert intermediate.count(before_target) == 1
    revised = intermediate.replace(before_target, after_target)
    assert revised.replace(after_target, before_target) == intermediate
    deck.write_text(revised)
    source_field = Path('build/reference-model/wilson-landis')/(args.source+'.e')
    with Dataset(source_field) as f:
        inherited_times = f['time_whole'][:].tolist()
    assert inherited_times[-1] < target_end
    cpdir = source_field.with_suffix(''); cpdir = Path(str(cpdir)+'_cp')
    checkpoints = sorted(cpdir.glob('*-mesh.cpa.gz'))
    assert checkpoints
    step = checkpoints[-1].name.split('-mesh')[0]
    assert int(step) == len(inherited_times)-1
    archive = Path('.archive')/(args.name+'-native-source')
    archive.mkdir(exist_ok=False); checkpoint_files = {}
    for folder in sorted(cpdir.glob(step+'-*')):
        for path in folder.rglob('*'):
            if not path.is_file():
                continue
            target = archive/path.relative_to(cpdir); target.parent.mkdir(parents=True, exist_ok=True)
            before = sha(path); shutil.copyfile(path, target)
            assert sha(target) == before == sha(path)
            checkpoint_files[str(target)] = before
    assert checkpoint_files and any('-mesh.cpa.gz' in v for v in checkpoint_files)
    checkpoint = (archive/step).resolve()
    history_digest = sha(source_field); shutil.copyfile(source_field, base.with_suffix('.e'))
    assert sha(base.with_suffix('.e')) == history_digest == sha(source_field)
    p.update(optimal_iterations=args.optimal_iterations, previous_optimal_iterations=previous_optimal_iterations, adaptive_policy_changed=True, name=args.name, app=str(app), mpi_ranks=ranks, end=target_end, comparison_end=args.comparison_end, native_recovery_from=args.source,
        native_recovery_inherited_frames=len(inherited_times),
        native_recovery_inherited_final_time=inherited_times[-1],
        native_recovery_required_gates=gates, native_checkpoint_files_sha256=checkpoint_files,
        mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__))
    manifest = runtime/'input-control.json'
    manifest.write_text(json.dumps(dict(scope=__doc__, parameters=p, source_input=str(original),
        source_input_sha256=sha(original), input_sha256=sha(deck), only_input_change='final comparison time and adaptive iteration target only; physics, tolerances, dtmax, window, growth and cutback factors unchanged',
        inherited_history_source=str(source_field), inherited_history_sha256=history_digest,
        checkpoint_files_sha256=checkpoint_files), indent=2)+'\n')
    command = ['mpiexec', '-n', str(ranks), str(app), '--n-threads=1', '-i', str(deck),
               '--recover', str(checkpoint), 'Outputs/file_base='+str(base)]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); env.pop('LD_PRELOAD', None)
    log = runtime/(args.name+'.log'); observed = {}; started = time.time()
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, env=env)
        (runtime/'handle.json').write_text(json.dumps(dict(pid=child.pid, command=command), indent=2)+'\n')
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc', str(pid))
                    paths = {v.split()[-1] for v in (proc/'maps').read_text().splitlines()
                             if 'libfour_phase_fracture-opt.so.' in v}
                    if not paths or str(pid) in observed:
                        continue
                    rank = [v.split(b'=', 1)[1] for v in (proc/'environ').read_bytes().split(b'\0')
                            if v.startswith(b'OMPI_COMM_WORLD_RANK=')]
                    observed[str(pid)] = dict(pid=pid,
                        birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]),
                        rank=int(rank[0]) if rank else None, libraries={v: sha(v) for v in paths})
                except (OSError, ValueError):
                    pass
            time.sleep(.1)
    verified = {v['rank'] for v in observed.values()} == set(range(ranks)) and all(
        set(v['libraries'].values()) == {digest} for v in observed.values())
    history = list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    paths = [Path(__file__), source, original, deck, manifest, source_field, log, app, library]
    paths += [Path(v['receipt']) for v in gates.values()]
    paths += [Path(v) for v in checkpoint_files]
    paths += [base.with_suffix(ext) for ext in ['.csv', '.e'] if base.with_suffix(ext).exists()]
    receipt.write_text(json.dumps(dict(scope=__doc__, parameters=p, command=command,
        exit_code=child.returncode, history=history, all_ranks_library_verified=verified,
        observed_rank_processes=observed, library_sha256=digest, library_unchanged=sha(library)==digest,
        elapsed_seconds=time.time()-started, scientific_field_acceptance=False,
        source_checkpoint_unchanged=all(sha(v)==h for v,h in checkpoint_files.items()),
        input_sha256=sha(deck), bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(receipt, child.returncode, verified, flush=True)


if __name__ == '__main__':
    main()
