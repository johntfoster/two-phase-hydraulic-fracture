"""Continue the exact WL checkpoint qualified by the three full-size controls.

The scoped compatibility proof permits this checkpoint and destination
library only. Keep the original adaptive state, matched finite material,
published viscosity correction, solver tolerances and inherited history.
The new trajectory still requires independent mass, work and damage audits.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import re
import resource
import shutil
import signal
import subprocess
import sys
import time

import numpy as np
from netCDF4 import Dataset, chartostring

from probe_unused_gradient_wl_native import SOURCE, DESTINATION, checked, sha
from recover_named_observable_history import crosscheck

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def adapt_input(text, end):
    assert 'compute_fraction_gradients' not in text
    assert 'VIReducedFieldSplitPreconditioner' not in text
    assert text.count('    brinkman_shear = wilson_landis_flux_gradient\n') == 1
    gradient = '    fraction_gradient_property = fracture_water_fraction_gradient\n'
    marker = '    type = ADReferenceDamageEnergy\n'
    assert text.count(gradient) == text.count(marker) == 1
    changed, count = re.subn(r'^  end_time = .*$', f'  end_time = {end:.17g}', text, flags=re.M)
    assert count == 1
    changed = changed.replace(gradient, '').replace(marker, marker+'    compute_fraction_gradients = false\n')
    old_end = re.search(r'^  end_time = .*$', text, flags=re.M)[0]
    restored = re.sub(r'^  end_time = .*$', old_end, changed, flags=re.M)
    restored = restored.replace(marker+'    compute_fraction_gradients = false\n', marker)
    original_position = text.index(gradient)
    # Restore at the original location, rather than relying on block ordering.
    assert restored[:original_position] + gradient + restored[original_position:] == text
    return changed


def qualified_checkpoint_paths(mapping, step):
    """Keep mesh metadata and restart data distinct beneath the checkpoint root."""
    result = {}
    for path,digest in mapping.items():
        parts = Path(path).parts
        positions = [i for i,part in enumerate(parts) if part.startswith(step+'-')]
        assert len(positions)==1, path
        relative = Path(*parts[positions[0]:])
        assert not relative.is_absolute() and '..' not in relative.parts
        assert relative not in result, relative
        result[relative] = digest
    assert len(result)==len(mapping)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--source-audit', required=True)
    parser.add_argument('--compatibility', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--comparison-end', required=True, type=float)
    parser.add_argument('--cpu', type=int, default=4)
    parser.add_argument('--plan-only', action='store_true')
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    source_path = E/(args.source+'.json')
    run = checked(source_path)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert run['library_sha256'] == SOURCE
    p = copy.deepcopy(run['parameters'])
    assert p['beta_s'] == 0 and p['water_bulk'] == 0 and p['printed_trace']
    assert p['grain_compliance_choice'] == 'explicit_zero'
    assert p['apparent_viscosity_geometry'] == 'source_Q1_vertex_reconstruction'
    assert p['mpi_ranks'] == 1
    target_end = args.comparison_end*p['time_scale']
    assert target_end > p['end']
    audit_path = E/(args.source_audit+'.json')
    audit = checked(audit_path)
    assert audit['passed'] and audit['case'] == args.source
    required = {'endpoint-damage','all-state-damage','sampled-domain','mass','work'}
    assert {row['stage'] for row in audit['stages']} == required
    for row in audit['stages']:
        gate = checked(row['receipt'])
        assert gate['passed'] and gate['case'] == args.source
    original = Path(run['command'][run['command'].index('-i')+1])
    assert sha(original) == run['input_sha256']
    adapted = adapt_input(original.read_text(), target_end)
    if args.plan_only:
        folder = Path('.agent-runtime/planned-inputs')/args.name
        folder.mkdir(parents=True, exist_ok=False)
        (folder/'flow.i').write_text(adapted)
        (folder/'plan.json').write_text(json.dumps(dict(
            scope='Input-only preparation; full-size compatibility and trajectory gates remain required.',
            source=args.source, target_comparison_time=args.comparison_end,
            source_input_sha256=sha(original), planned_input_sha256=sha(folder/'flow.i'),
            production_execution_started=False, compatibility_accepted=False,
            required_compatibility=str(E/(args.compatibility+'.json')),
            original_solver_and_physics_controls_retained=True), indent=2)+'\n')
        print(folder/'plan.json', flush=True)
        return
    compatibility_path = E/(args.compatibility+'.json')
    compatibility = checked(compatibility_path)
    assert compatibility['passed'] and compatibility['source'] == args.source
    assert compatibility['full_size_one_step_control']
    assert compatibility['source_and_all_native_trajectories_passed_independent_physics_audits']
    assert compatibility['absolute_field_gate'] == 5e-11
    assert compatibility['maximum_absolute_field_difference'] < 5e-11
    assert compatibility['original_checkpoint_library_sha256'] == SOURCE
    assert compatibility['destination_library_sha256'] == DESTINATION
    control = checked(E/(compatibility['cases']['disabled']+'.json'))
    assert control['parameters']['native_recovery_from'] == args.source
    assert control['parameters']['native_source_receipt_sha256'] == sha(source_path)
    qualified_deck = Path(control['command'][control['command'].index('-i')+1])
    assert adapt_input(original.read_text(), control['parameters']['end']) == qualified_deck.read_text()
    app = Path(control['command'][control['command'].index('-i')-2]).resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library) == control['library_sha256'] == DESTINATION
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    base = Path('build/reference-model/wilson-landis')/args.name
    output = E/(args.name+'.json')
    assert not runtime.exists() and not base.with_suffix('.e').exists() and not output.exists()
    runtime.mkdir()
    deck = runtime/'flow.i'
    deck.write_text(adapted)
    source_field = Path('build/reference-model/wilson-landis')/(args.source+'.e')
    with Dataset(source_field) as f:
        times = np.asarray(f['time_whole'][:])
    assert abs(times[-1]-p['end']) < 1e-14
    cpdir = Path(str(source_field.with_suffix(''))+'_cp')
    latest = max(cpdir.glob('*-mesh.cpa.gz'), key=lambda f:int(f.name.split('-mesh')[0]))
    step = latest.name.split('-mesh')[0]
    assert int(step) == len(times)-1
    files = [file for item in sorted(cpdir.glob(step+'-*'))
             for file in (item.rglob('*') if item.is_dir() else [item]) if file.is_file()]
    assert files
    qualified = qualified_checkpoint_paths(control['parameters']['native_checkpoint_files_sha256'], step)
    actual = {file.relative_to(cpdir):file for file in files}
    # Match every complete relative path and byte, including repeated basenames.
    assert len(actual)==len(files) and set(qualified)==set(actual)
    for relative,file in actual.items():
        assert sha(file)==qualified[relative], file
    archive = Path('.archive')/(args.name+'-native-source')
    archive.mkdir(exist_ok=False)
    frozen = {}
    for file in files:
        target = archive/file.relative_to(cpdir)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(file, target)
        assert sha(target) == sha(file)
        frozen[str(target)] = sha(target)
    for suffix in ['.e','.csv']:
        shutil.copyfile(source_field.with_suffix(suffix), base.with_suffix(suffix))
        assert sha(source_field.with_suffix(suffix)) == sha(base.with_suffix(suffix))
    p.update(name=args.name, app=str(app), end=target_end, comparison_end=args.comparison_end,
             native_recovery_from=args.source, native_recovery_inherited_frames=len(times),
             native_recovery_inherited_final_time=float(times[-1]),
             native_checkpoint_files_sha256=frozen, native_source_receipt_sha256=sha(source_path),
             fraction_gradient_evaluation='disabled', native_library_compatibility_probe=False,
             scoped_native_compatibility=str(compatibility_path),
             original_checkpoint_library_sha256=SOURCE,
             mpi_entrypoint_source=str(Path(__file__).resolve()), mpi_entrypoint_sha256=sha(__file__))
    control_path = runtime/'input-control.json'
    control_path.write_text(json.dumps(dict(parameters=p, source_input=str(original),
        source_input_sha256=sha(original), input_sha256=sha(deck),
        only_input_changes='final time and already qualified unused fraction-gradient settings',
        adaptive_checkpoint_state_preserved=True, checkpoint_files_sha256=frozen), indent=2)+'\n')
    command = ['mpiexec','-n','1',str(app),'--n-threads=1','-i',str(deck),
               '--recover',str((archive/step).resolve()),'Outputs/file_base='+str(base)]
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', PETSC_OPTIONS='-mat_mumps_icntl_23 4096')
    env.pop('LD_PRELOAD',None)
    def bounded():
        resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
    observed = {}
    started = time.time()
    log = runtime/(args.name+'.log')
    with log.open('x') as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                 env=env, preexec_fn=bounded, start_new_session=True)
        birth = int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19])
        handle = runtime/'handle.json'
        status = dict(pid=child.pid,birth_ticks=birth,command=command,started_unix=started,workers=[])
        stopped = False
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc = Path('/proc',str(pid))
                    libraries = {str(Path(line.split()[-1]).resolve()) for line in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in line}
                    if not libraries or str(pid) in observed:
                        continue
                    rank = int(next(v.split(b'=',1)[1] for v in (proc/'environ').read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                    for task in (proc/'task').iterdir():
                        os.sched_setaffinity(int(task.name),{args.cpu})
                    fields = (proc/'stat').read_text().rsplit(')',1)[1].split()
                    observed[str(pid)] = dict(rank=rank,birth_ticks=int(fields[19]),libraries={path:sha(path) for path in libraries})
                    status['workers'].append(dict(pid=pid,birth_ticks=int(fields[19]),cpu=args.cpu))
                except (OSError,ValueError,StopIteration):
                    pass
            available = next(int(v.split()[1])*1024 for v in Path('/proc/meminfo').read_text().splitlines() if v.startswith('MemAvailable:'))
            disk = shutil.disk_usage('.').free
            status.update(observed_unix=time.time(),MemAvailable_bytes=available,disk_available_bytes=disk)
            if (available < 6*1024**3 or disk < 2*1024**3) and not stopped:
                fields = Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()
                assert int(fields[19]) == birth
                os.kill(child.pid,signal.SIGTERM)
                stopped = True
                status['resource_guard']='Signaled exact owned MPI process after RAM6GiB/disk2GiB floor.'
            temporary = handle.with_suffix('.tmp')
            temporary.write_text(json.dumps(status,indent=2)+'\n')
            temporary.replace(handle)
            time.sleep(.2)
    verified = {v['rank'] for v in observed.values()} == {0} and all(set(v['libraries'].values()) == {DESTINATION} for v in observed.values())
    with Dataset(base.with_suffix('.e')) as f:
        saved = np.asarray(f['time_whole'][:]); names = list(chartostring(f['name_glo_var'][:]))
        values = f['vals_glo_var'][:]
        assert not np.ma.getmaskarray(values).any()
        history = [dict(time=float(t),**{key:float(v) for key,v in zip(names,row)}) for t,row in zip(saved,values)]
        csv_check = crosscheck(base.with_suffix('.csv').read_text(),saved,names,np.asarray(values))
    paths = [Path(__file__),source_path,audit_path,compatibility_path,qualified_deck,
             original,source_field,source_field.with_suffix('.csv'),deck,control_path,log,app,library,*map(Path,frozen),
             base.with_suffix('.e'),base.with_suffix('.csv')]
    output.write_text(json.dumps(dict(scope=__doc__,parameters=p,command=command,exit_code=child.returncode,
        history=history,native_csv_crosscheck=csv_check,all_ranks_library_verified=verified,
        observed_rank_processes=observed,library_sha256=DESTINATION,library_unchanged=sha(library)==DESTINATION,
        elapsed_seconds=time.time()-started,input_sha256=sha(deck),scientific_field_acceptance=False,
        source_checkpoint_unchanged=all(sha(path)==digest for path,digest in frozen.items()),
        full_figure_agreement_verified=False,bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output,child.returncode,verified,flush=True)


if __name__ == '__main__':
    main()
