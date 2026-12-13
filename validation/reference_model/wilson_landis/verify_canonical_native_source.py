"""Verify two-rank native readback with the maintained guarded material.

Compare fresh final-state outputs of original and maintained zero-step runs.
Inherited copied histories are checked separately and cannot verify decoding.
This establishes native field preservation at the tested state, not a new
trajectory, performance improvement or permission to change running jobs.
"""
from pathlib import Path
import json
import argparse
import os
import resource
import shutil
import signal
import subprocess
import sys
import time
import traceback

from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked, sha, compare_prefix
from compare_decoded_native_state import compare as compare_decoded
from compare_joint_startup_scales import section

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants

SOURCE = 'f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
TARGET = 'cb6505b0ff7d14ca2996518c4870e46be9d4275824941f7e224341fa62e19844'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--name', required=True)
    parser.add_argument('--disabled-only', action='store_true')
    parser.add_argument('--plan-only', action='store_true')
    args = parser.parse_args()
    name = args.name
    source_name = args.source
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (name+'.json')
    assert not output.exists()
    root = Path('.agent-runtime/reference-model/wilson-landis') / name
    root.mkdir(exist_ok=False)
    source_path = evidence / (source_name+'.json')
    run = checked(source_path)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
    assert run['library_sha256'] == SOURCE and run['parameters']['mpi_ranks'] == 2
    suite_path = evidence / (source_name+'-constraint-audits-r3-execution.json')
    suite = checked(suite_path)
    assert suite['passed'] and suite['physical_tolerances_unchanged'] and len(suite['stages']) == 6
    for stage in suite['stages']:
        assert stage['exit_code'] == 0 and checked(Path(stage['receipt']))['passed']
    material_path = Path('provenance/canonical-gradient-elision-integration-20261209-r1.json')
    material = checked(material_path)
    assert material['canonical_library_sha256'] == TARGET and material['exact_source_match_to_qualified_C9_material']
    overlap_path = Path('provenance/KGD-fine-gradient-elision-qualified-20261209-r3.json')
    overlap = checked(overlap_path)
    old_app = Path(run['parameters']['app']).resolve()
    new_app = Path('moose_app/four_phase_fracture-opt').resolve()
    old_library, new_library = [a.parent/'lib/libfour_phase_fracture-opt.so.0' for a in [old_app, new_app]]
    assert sha(old_library) == SOURCE and sha(new_library) == TARGET
    writer_control_path = evidence/'native-final-output-positive-negative-r1.json'
    assert checked(writer_control_path)['passed']
    original = Path(run['command'][run['command'].index('-i')+1])
    assert sha(original) == run['input_sha256']
    before = original.read_text()
    assert 'remote_pressure_scalar' not in before and 'VIReducedFieldSplitPreconditioner' not in before
    assert 'compute_fraction_gradients' not in before
    assert 'type = IterationAdaptiveDT' in before
    assert 'brinkman_shear = wilson_landis_flux_gradient' in before
    assert run['parameters']['beta_s'] == run['parameters']['water_bulk'] == 0
    original_files = [p for folder in ['src', 'include'] for p in (old_app.parent/folder).rglob('*')
                      if p.is_file() and p.suffix in ['.C', '.h']]
    changed = [str(p.relative_to(old_app.parent)) for p in original_files
               if sha(p) != sha(new_app.parent/p.relative_to(old_app.parent))]
    assert set(changed) == {'src/materials/ADReferenceDamageEnergy.C',
        'include/materials/ADReferenceDamageEnergy.h', 'src/bcs/ADQuarterCircleExterior.C',
        'include/bcs/ADQuarterCircleExterior.h'}
    c9 = Path('.agent-runtime/fraction-gradient-elision-cohort-r2/moose_app')
    for relative in changed:
        if '/materials/' in relative:
            assert sha(new_app.parent/relative) == sha(c9/relative)
    field = Path('build/reference-model/wilson-landis') / (source_name+'.e')
    csv = field.with_suffix('.csv')
    assert sha(field) == run['bindings'][str(field)]
    with Dataset(field) as ds:
        inherited_count = len(ds['time_whole'])
        assert inherited_count >= 13
        assert abs(float(ds['time_whole'][-1])-run['parameters']['end']) < 1e-10
    cpdir = Path(str(field.with_suffix(''))+'_cp')
    step = str(inherited_count-1).zfill(4)
    groups = sorted(cpdir.glob(step+'-*'))
    assert {g.name for g in groups} == {step+'-mesh.cpa.gz', step+'-restart-0.rd', step+'-restart-1.rd'}
    archive = Path('.archive') / (name+'-native-source')
    archive.mkdir(exist_ok=False)
    frozen = {}
    for group in groups:
        assert group.is_dir()
        for path in group.rglob('*'):
            if path.is_file():
                target = archive/path.relative_to(cpdir)
                target.parent.mkdir(parents=True, exist_ok=True)
                digest = sha(path)
                shutil.copyfile(path, target)
                assert sha(path) == sha(target) == digest
                frozen[str(target)] = digest
    assert frozen
    checkpoint = (archive/step).resolve()
    paths = [Path(__file__), source_path, suite_path, material_path, overlap_path,
             Path('validation/canonical_two_rank_native_traceability.yml'),
             writer_control_path, Path(__file__).with_name('compare_decoded_native_state.py'),
             original, field, csv, old_app, old_library, new_app, new_library,
             *original_files, *[new_app.parent/p.relative_to(old_app.parent) for p in original_files],
             *[Path(p) for p in frozen]]
    result = dict(scope=__doc__, passed=False, source_case=source_name, ranks=2,
        declared_wall_seconds_per_control=300, source_changes=changed,
        source_checkpoint_sha256=frozen, prior_serial_overlap_proof=str(overlap_path),
        variants=[], actual_decoded_state_required=True, copied_history_is_not_a_decoded_state_check=True,
        new_physical_advance_verified=False, performance_speedup_verified=False,
        production_applications_changed=False, physical_opening_resolution_verified=False)
    os.sched_setaffinity(0, {10, 11})
    os.nice(15)
    resource.setrlimit(resource.RLIMIT_AS, (12*1024**3, 12*1024**3))
    try:
        variants = [('maintained-disabled', new_app, TARGET)] if args.disabled_only else [
            ('original', old_app, SOURCE), ('maintained-default', new_app, TARGET),
            ('maintained-disabled', new_app, TARGET)]
        for label, app, digest in variants:
            case = name+'-'+label
            runtime = root/label
            runtime.mkdir()
            text = before
            if label.endswith('disabled'):
                gradient = '    fraction_gradient_property = fracture_water_fraction_gradient\n'
                marker = '    type = ADReferenceDamageEnergy\n'
                assert text.count(gradient) == text.count(marker) == 1
                text = text.replace(gradient, '').replace(marker, marker+'    compute_fraction_gradients = false\n')
                # Only the unused-property request and its computation flag change.
                restored = text.replace('    compute_fraction_gradients = false\n', '')
                insert = before.index(gradient)
                assert restored == before[:insert]+before[insert+len(gradient):]
            # Recompute physical postprocessors and write a fresh final-only file.
            pp = section(text, 'Postprocessors')
            refreshed_pp = pp.replace("execute_on = 'INITIAL TIMESTEP_END'", "execute_on = 'INITIAL TIMESTEP_END FINAL'")
            text = text.replace(pp, refreshed_pp)
            fresh = runtime/'decoded-state.e'
            assert not fresh.exists()
            outputs = section(text, 'Outputs')
            assert outputs.endswith('[]\n')
            final_output = ("  [native_state]\n    type = Exodus\n    file_base = "+
                str(fresh.with_suffix('').resolve())+"\n    execute_on = FINAL\n  []\n")
            text = text.replace(outputs, outputs[:-3]+final_output+'[]\n')
            deck = runtime/'flow.i'
            deck.write_text(text)
            if args.plan_only:
                result['variants'].append(dict(label=label, application_executed=False, prepared_input=str(deck)))
                paths.append(deck)
                continue
            base = Path('build/reference-model/wilson-landis')/case
            assert not base.with_suffix('.e').exists()
            for suffix in ['.e', '.csv']:
                shutil.copyfile(field.with_suffix(suffix), base.with_suffix(suffix))
                assert sha(base.with_suffix(suffix)) == sha(field.with_suffix(suffix))
            command = [str(Path(sys.prefix)/'bin/mpiexec'), '--bind-to', 'none', '-n', '2',
                str(app), '--n-threads=1', '-i', str(deck), '--recover', str(checkpoint),
                'Outputs/file_base='+str(base)]
            log = runtime/'control.log'
            observed = {}
            guard = None
            guard_time = None
            started = time.time()
            with log.open('x') as stream:
                child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True,
                    env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
                birth = int(Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()[19])
                handle = runtime/'execution-handle.json'
                handle.write_text(json.dumps(dict(pid=child.pid, birth_ticks=birth, command=command), indent=2)+'\n')
                while child.poll() is None:
                    rss = 0
                    for pid in descendants(child.pid):
                        try:
                            proc = Path('/proc', str(pid))
                            rss += int((proc/'statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')
                            loaded = {v.split()[-1] for v in (proc/'maps').read_text().splitlines()
                                      if 'libfour_phase_fracture-opt.so.' in v}
                            if loaded and str(pid) not in observed:
                                rank = int(next(v.split(b'=', 1)[1] for v in (proc/'environ').read_bytes().split(b'\0')
                                                if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                                for task in (proc/'task').iterdir():
                                    os.sched_setaffinity(int(task.name), {10+rank})
                                observed[str(pid)] = dict(rank=rank, libraries={p:sha(p) for p in loaded},
                                    affinity=sorted(os.sched_getaffinity(pid)),
                                    birth_ticks=int((proc/'stat').read_text().rsplit(')', 1)[1].split()[19]))
                        except (OSError, StopIteration):
                            pass
                    available = next(int(v.split()[1])*1024 for v in Path('/proc/meminfo').read_text().splitlines()
                                     if v.startswith('MemAvailable:'))
                    if guard is None and (time.time()-started > 300 or rss > 16*1024**3 or available < 6*1024**3):
                        stat = Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()
                        assert int(stat[19]) == birth
                        guard = '300s wall cap,16GiB aggregate RSS or6GiB memory reserve'
                        guard_time = time.time()
                        os.killpg(child.pid, signal.SIGTERM)
                    elif guard_time is not None and time.time()-guard_time > 10:
                        os.killpg(child.pid, signal.SIGKILL)
                    time.sleep(.1)
            verified = {v['rank'] for v in observed.values()} == {0, 1} and all(
                set(v['libraries'].values()) == {digest} for v in observed.values())
            row = dict(label=label, command=command, exit_code=child.returncode,
                elapsed_seconds=time.time()-started, resource_guard=guard,
                all_actual_rank_libraries_verified=verified, observed_ranks=observed)
            result['variants'].append(row)
            paths += [deck, log, handle, base.with_suffix('.e'), base.with_suffix('.csv')]
            assert child.returncode == 0 and guard is None and verified, log.read_text(errors='replace')[-2500:]
            row['inherited_history'] = compare_prefix(field, base.with_suffix('.e'))
            assert row['inherited_history']['complete_frames'] == row['inherited_history']['prefix_frames'] == inherited_count
            row['actual_decoded_final_state'] = compare_decoded(field, fresh)
            paths.append(fresh)
            assert sha(old_library) == SOURCE and sha(new_library) == TARGET
        result['passed'] = not args.plan_only
        result['plan_prepared'] = args.plan_only
        result['application_executed'] = not args.plan_only
    except Exception as error:
        result.update(error=repr(error), traceback=traceback.format_exc())
        raise
    finally:
        result['bindings'] = {str(p):sha(p) for p in paths if p.exists()}
        output.write_text(json.dumps(result, indent=2)+'\n')
        print(output, result['passed'], flush=True)


if __name__ == '__main__':
    main()
