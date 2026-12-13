"""Extend a qualified coarse history using the fine accepted time sequence.

Use the separately verified full-prefix and partial-history time schedule.
The original native restart and physical residuals remain unchanged.
Derived from the verified restart-overlap control. Preserve the complete
inherited history and raw restarted output separately. Record the actual
native checkpoint path because restart resets the displayed step counter.
Require independent physical audits and fresh endpoint decoding afterward.
"""
from pathlib import Path
import argparse
import copy
import csv
import json
import math
import os
import re
import resource
import shutil
import subprocess
import sys
import time
import traceback

import numpy as np
from netCDF4 import Dataset

from verify_kgd_bracket_prefix import checked, sha
from verify_unused_gradient_coupled_parity import read
from compare_joint_startup_scales import section
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def continuation_input(source):
    path = Path(source.get('continuation_input', source['command'][source['command'].index('-i') + 1]))
    assert sha(path) == source.get('continuation_input_sha256', source['input_sha256'])
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    plan_path = Path(args.plan)
    plan = checked(plan_path)
    E = Path('validation/evidence/reference-model')
    B = Path('build/reference-model/wilson-landis')
    output = E / (args.name + '.json')
    runtime = Path('.agent-runtime/reference-model/wilson-landis') / args.name
    assert not output.exists() and not runtime.exists()
    runtime.mkdir()
    paths = [Path(__file__), plan_path]
    result = dict(scope=__doc__, passed=False, runs=[],
                  original_source_unchanged=False, physical_audits_still_required=True,
                  fracture_restart_qualified=False, full_KGD_validation=False)
    try:
        source_name = plan['source_case']
        source_path = E / (source_name + '.json')
        source = checked(source_path)
        paths.append(source_path)
        assert source['exit_code'] == 0 and source['all_ranks_library_verified']
        assert source['exact_prescribed_history_verified']
        suite_path = E / (source_name + '-constraint-audits-r3-execution.json')
        suite = checked(suite_path)
        paths.append(suite_path)
        assert suite['passed'] and suite['physical_tolerances_unchanged']
        assert {row['label'] for row in suite['stages']} == {
            'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
        for row in suite['stages']:
            gate = checked(row['receipt'])
            assert row['exit_code'] == 0 and gate['passed']
            paths.append(Path(row['receipt']))
        control_path = Path(plan['restart_control_qualification'])
        assert checked(control_path)['fracture_restart_qualified']
        history_path = E / (plan['history_case'] + '.json')
        history_run = checked(history_path)
        assert history_run['exit_code'] == 0 and history_run['all_ranks_library_verified']
        assert history_run['library_sha256'] == source['library_sha256']
        history_suite_path = E / (plan['history_case'] + '-constraint-audits-r3-execution.json')
        history_suite = checked(history_suite_path)
        assert history_suite['passed'] and history_suite['physical_tolerances_unchanged']
        for row in history_suite['stages']:
            assert checked(row['receipt'])['passed']
            paths.append(Path(row['receipt']))
        history_native_path = E / (plan['history_native_readback'] + '.json')
        assert checked(history_native_path)['exact_native_replay_verified']
        history_fields = B / (plan['history_case'] + '.e')
        with Dataset(history_fields) as history:
            expected_times = np.asarray(history['time_whole'][:], float)
        schedule_path = Path(plan['partial_history_schedule_proof'])
        schedule = checked(schedule_path)
        assert schedule['passed'] and schedule['coarse_source_case'] == source_name
        assert schedule['fine_partial_case'] == plan['history_case']
        assert schedule['no_fields_interpolated_or_merged'] and schedule['no_native_checkpoint_created']
        assert all(row['boundary_reaction_exact'] for row in schedule['shared_states'])
        np.testing.assert_array_equal(expected_times, schedule['partial_physical_times'])
        expected_times = np.asarray(schedule['expected_physical_times'], float)
        paths.extend([schedule_path, *map(Path, schedule['bindings'])])
        paths.extend([control_path, history_path, history_suite_path, history_native_path, history_fields])
        parameters = copy.deepcopy(source['parameters'])
        for key in ['G', 'K', 'K_s', 'Gc', 'ell_s', 'reference_solid_fraction', 'beta_s',
                    'radius', 'opening_scale', 'time_scale', 'core_half_width', 'core_height',
                    'cutoff_stretch', 'printed_trace', 'apparent_viscosity_geometry']:
            assert parameters[key] == history_run['parameters'][key], key
        ranks = plan['mpi_ranks']
        cpus = plan['cpus']
        assert ranks == parameters['mpi_ranks'] == len(set(cpus)) == len(cpus)
        app = Path(parameters['app']).resolve()
        library = app.parent / 'lib/libfour_phase_fracture-opt.so.0'
        digest = sha(library)
        assert digest == source['library_sha256'] == plan['library_sha256']
        paths.extend([app, library])
        left, source_field = read(source_name)
        paths.append(source_field)
        start, target = len(left['time']) - 1, len(expected_times) - 1
        assert target > start and np.all(np.diff(expected_times) > 0)
        np.testing.assert_array_equal(left['time'], expected_times[:start + 1])
        start_time, end_time = float(expected_times[start]), float(expected_times[target])
        checkpoint = Path(source.get('native_checkpoint_path',
            str(B / (source_name + '_cp') / f'{start:04d}')))
        checkpoint_dir, step = checkpoint.parent, checkpoint.name
        groups = list(checkpoint_dir.glob(step + '-*'))
        assert {p.name for p in groups} == {
            step + '-mesh.cpa.gz', *[step + f'-restart-{rank}.rd' for rank in range(ranks)]}
        archive = Path('.archive') / (args.name + '-native-source')
        archive.mkdir(exist_ok=False)
        native = []
        for group in groups:
            for old in group.rglob('*'):
                if old.is_file():
                    new = archive / old.relative_to(checkpoint_dir)
                    new.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(old, new)
                    assert sha(new) == sha(old)
                    paths.append(new)
                    native.append(dict(source=str(old), copy=str(new), sha256=sha(old)))
        assert native
        original = continuation_input(source)
        before = original.read_text()
        assert sha(original) == source.get('continuation_input_sha256', source['input_sha256'])
        assert 'type = TimeSequenceStepper' in section(before, 'Executioner')
        assert re.search(r'^  nl_max_its = ' + str(plan['nonlinear_iteration_budget']) + r'$', before, re.M)
        assert 'initial_condition =' not in before and 'restart_file_base' not in before
        paths.append(original)
        text = before.replace(section(before, 'ICs'), "[ICs]\n  active = ''\n[]\n")
        stepper = re.search(r'^  \[TimeStepper\]\n.*?^  \[\]\n', text, re.M | re.S)
        assert stepper
        replacement = ("  [TimeStepper]\n    type = TimeSequenceStepper\n    time_sequence = '"
                       + ' '.join(repr(t) for t in expected_times.tolist())
                       + "'\n    use_last_t_for_end_time = false\n  []\n")
        text = text[:stepper.start()] + replacement + text[stepper.end():]
        text, count = re.subn(r'^  end_time = .*$', '  end_time = ' + repr(end_time),
                             text, flags=re.M)
        assert count == 1
        old_clock = re.search(r'^  timestep_tolerance = (.+)$', text, re.M)
        assert old_clock
        clock_tolerance = max(float(old_clock[1]), 16 * math.ulp(max(1., abs(end_time))))
        assert clock_tolerance / parameters['time_scale'] < 1e-12
        text, count = re.subn(r'^  timestep_tolerance = .*$',
            '  timestep_tolerance = ' + repr(clock_tolerance), text, flags=re.M)
        assert count == 1
        parameters['timestep_tolerance'] = clock_tolerance
        assert np.max(np.diff(expected_times)) <= parameters['dtmax'] + clock_tolerance
        for title in ['Problem', 'Mesh', 'Variables', 'AuxVariables', 'Functions',
                      'Materials', 'Kernels', 'DGKernels', 'BCs', 'Bounds', 'ScalarKernels',
                      'DiracKernels', 'UserObjects', 'AuxKernels', 'Postprocessors', 'Outputs']:
            assert section(before, title) == section(text, title), title
        deck = runtime / 'flow.i'
        deck.write_text(text)
        paths.append(deck)
        launcher = Path(sys.prefix) / 'bin/mpiexec'
        assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher), '--version'], text=True)
        os.sched_setaffinity(0, set(cpus))
        resource.setrlimit(resource.RLIMIT_AS, (20 * 1024**3, 20 * 1024**3))

        def execute(label, limit, zero=False):
            base = B / (args.name + '-' + label)
            assert not base.with_suffix('.e').exists()
            command = [str(launcher), '--bind-to', 'none', '-n', str(ranks), str(app),
                '--n-threads=1', '-i', str(deck),
                'Problem/restart_file_base=' + str((archive / step).resolve()),
                'Outputs/file_base=' + str(base)]
            if zero:
                command.append('Executioner/num_steps=0')
            log = runtime / (label + '.log')
            paths.append(log)
            observed, guard = {}, None
            started = time.time()
            with log.open('x') as stream:
                child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                    env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
                birth = int(Path('/proc', str(child.pid), 'stat').read_text()
                            .rsplit(')', 1)[1].split()[19])
                handle = runtime / (label + '-handle.json')
                handle.write_text(json.dumps(dict(pid=child.pid, birth_ticks=birth,
                    command=command), indent=2) + '\n')
                paths.append(handle)
                while child.poll() is None:
                    rss = 0
                    for pid in descendants(child.pid):
                        try:
                            proc = Path('/proc', str(pid))
                            rss += int(proc.joinpath('statm').read_text().split()[1]) * os.sysconf('SC_PAGE_SIZE')
                            loaded = {line.split()[-1] for line in proc.joinpath('maps').read_text().splitlines()
                                      if 'libfour_phase_fracture-opt.so.' in line}
                            if loaded and str(pid) not in observed:
                                rank = int(next(v.split(b'=', 1)[1] for v in proc.joinpath('environ')
                                                .read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                                for task in proc.joinpath('task').iterdir():
                                    os.sched_setaffinity(int(task.name), {cpus[rank]})
                                observed[str(pid)] = dict(rank=rank, birth_ticks=int(proc.joinpath('stat')
                                    .read_text().rsplit(')', 1)[1].split()[19]),
                                    libraries={p: sha(p) for p in loaded})
                        except (OSError, StopIteration):
                            pass
                    available = next(int(line.split()[1]) * 1024 for line in
                        Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:'))
                    content = log.read_text(errors='replace')
                    reasons = []
                    if time.time() - started > limit:
                        reasons.append('declared wall limit')
                    if rss > plan['aggregate_RSS_limit_GiB'] * 1024**3 or available < plan['minimum_available_memory_GiB'] * 1024**3:
                        reasons.append('declared memory guard')
                    if any(s in content for s in ['Solve Did NOT Converge', 'Nonlinear solve did not converge']):
                        reasons.append('first failed nonlinear attempt')
                    if zero and re.search(r'^Time Step [1-9]\d*,', content, re.M):
                        reasons.append('unexpected advance in zero-advance control')
                    if guard is None and reasons:
                        stat = Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()
                        assert int(stat[19]) == birth
                        guard = '; '.join(reasons)
                        child.terminate()
                    time.sleep(.2)
            verified = ({v['rank'] for v in observed.values()} == set(range(ranks))
                        and all(set(v['libraries'].values()) == {digest} for v in observed.values()))
            row = dict(label=label, command=command, exit_code=child.returncode,
                       resource_guard=guard, all_ranks_library_verified=verified,
                       observed_rank_processes=observed, elapsed_seconds=time.time() - started)
            result['runs'].append(row)
            if base.with_suffix('.e').exists():
                paths.append(base.with_suffix('.e'))
            if base.with_suffix('.csv').exists():
                paths.append(base.with_suffix('.csv'))
            paths.extend(p for p in Path(str(base) + '_cp').rglob('*') if p.is_file())
            assert child.returncode == 0 and guard is None and verified, row
            return base, read(base.name)[0], row

        def compare(right, indices):
            np.testing.assert_array_equal(right['points'], left['points'])
            assert set(right['conn']) == set(left['conn'])
            for key in left['conn']:
                np.testing.assert_array_equal(right['conn'][key], left['conn'][key])
            np.testing.assert_array_equal(right['time'], left['time'][indices])
            errors, initial_errors = {}, {}
            for kind in ['nodal', 'cell', 'masks']:
                assert set(right[kind]) == set(left[kind])
                for key in left[kind]:
                    a, b = left[kind][key][indices], right[kind][key]
                    if kind == 'masks':
                        np.testing.assert_array_equal(a, b)
                    else:
                        errors[kind + '/' + key] = float(np.max(abs(a - b)))
                        initial_errors[kind + '/' + key] = float(np.max(abs(a[0] - b[0])))
            scalar_names = []
            for match in re.finditer(r'^  \[([^]]+)\]\n(.*?)^  \[\]\n',
                                     section(before, 'Variables'), re.M | re.S):
                if 'family = SCALAR' in match[2]:
                    scalar_names += [key for key in left['glob'] if key == match[1]
                        or re.fullmatch(re.escape(match[1]) + r'_\d+', key)]
            assert scalar_names and set(right['glob']) == set(left['glob'])
            for key in scalar_names:
                errors['scalar/' + key] = float(np.max(abs(left['glob'][key][indices] - right['glob'][key])))
                initial_errors['scalar/' + key] = float(abs(left['glob'][key][indices[0]] - right['glob'][key][0]))
            postprocessors = {key: float(np.max(abs(left['glob'][key][indices] - right['glob'][key])))
                              for key in left['glob'] if key not in scalar_names}
            return dict(solution_field_differences=errors,
                        initial_solution_field_differences=initial_errors,
                        postprocessor_differences=postprocessors)

        _, zero, _ = execute('zero', plan['zero_advance_wall_limit_seconds'], zero=True)
        initial = compare(zero, [start])
        result['zero_advance_comparison'] = initial
        assert all(v == 0 for v in initial['solution_field_differences'].values())
        raw_base, right, execution = execute('raw', plan['extension_wall_limit_seconds'])
        np.testing.assert_array_equal(right['time'], expected_times[start:])
        first = dict(right)
        first['time'] = right['time'][:1]
        for kind in ['nodal', 'cell', 'masks', 'glob']:
            first[kind] = {key: value[:1] for key, value in right[kind].items()}
        comparison = compare(first, [start])
        result['raw_initial_comparison'] = comparison
        assert all(v == 0 for v in comparison['solution_field_differences'].values())
        base = B / args.name
        assert not base.with_suffix('.e').exists() and not base.with_suffix('.csv').exists()
        shutil.copyfile(source_field, base.with_suffix('.e'))
        with Dataset(base.with_suffix('.e'), 'a') as combined, Dataset(raw_base.with_suffix('.e')) as raw:
            assert set(combined.variables) == set(raw.variables)
            for key, variable in combined.variables.items():
                if 'time_step' in variable.dimensions:
                    assert variable.dimensions[0] == 'time_step'
                    variable[start + 1:target + 1] = raw[key][1:]
                elif key not in ['qa_records', 'info_records']:
                    np.testing.assert_array_equal(variable[:], raw[key][:], err_msg=key)
        with Dataset(source_field) as old, Dataset(base.with_suffix('.e')) as combined:
            for key, variable in old.variables.items():
                a = variable[:start + 1] if 'time_step' in variable.dimensions else variable[:]
                b = combined[key][:start + 1] if 'time_step' in variable.dimensions else combined[key][:]
                np.testing.assert_array_equal(a, b, err_msg=key)
        source_csv = source_field.with_suffix('.csv')
        with source_csv.open() as stream:
            reader = csv.DictReader(stream)
            columns = reader.fieldnames
            rows = list(reader)
        with raw_base.with_suffix('.csv').open() as stream:
            reader = csv.DictReader(stream)
            assert reader.fieldnames == columns
            raw_rows = list(reader)
        assert len(rows) == start + 1 and len(raw_rows) == target - start + 1
        with base.with_suffix('.csv').open('x') as stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows + raw_rows[1:])
        paths.extend([source_csv, base.with_suffix('.e'), base.with_suffix('.csv')])
        parameters.update(name=args.name, native_restart_used=True,
                          source_requested_rank_cpus=source['parameters'].get('requested_rank_cpus'),
                          requested_rank_cpus=list(cpus),
                          partial_history_schedule_proof=str(schedule_path),
                          native_restart_from=source_name, native_restart_start_step=start,
                          combined_history_inherited_states=start + 1,
                          mpi_entrypoint_source=str(Path(__file__).resolve()),
                          physical_case_manifest=str(plan_path),
                          execution_wall_limit_seconds=plan['extension_wall_limit_seconds'],
                          zero_advance_wall_limit_seconds=plan['zero_advance_wall_limit_seconds'],
                          expected_new_advances=target - start,
                          expected_accepted_steps=target, end=end_time,
                          prescribed_time_sequence=expected_times.tolist(),
                          native_recovery_used=False)
        native_checkpoint = Path(str(raw_base) + '_cp') / f'{target - start:04d}'
        native_groups = list(native_checkpoint.parent.glob(native_checkpoint.name + '-*'))
        assert {g.name for g in native_groups} == {native_checkpoint.name + '-mesh.cpa.gz',
            *[native_checkpoint.name + f'-restart-{rank}.rd' for rank in range(ranks)]}
        native_files = [p for group in native_groups for p in group.rglob('*') if p.is_file()]
        assert native_files
        paths.extend(native_files)
        with Dataset(base.with_suffix('.e')) as combined, Dataset(raw_base.with_suffix('.e')) as raw:
            np.testing.assert_array_equal(combined['time_whole'][:], expected_times)
            for key, variable in raw.variables.items():
                if 'time_step' in variable.dimensions:
                    np.testing.assert_array_equal(combined[key][start + 1:], variable[1:], err_msg=key)
                    np.testing.assert_array_equal(np.ma.getmaskarray(combined[key][start + 1:]),
                                                  np.ma.getmaskarray(variable[1:]), err_msg=key)
        assert all(sha(p) == h for p, h in source['bindings'].items())
        assert all(sha(row['source']) == sha(row['copy']) == row['sha256'] for row in native)
        result.update(parameters=parameters, command=execution['command'],
            exit_code=execution['exit_code'], all_ranks_library_verified=execution['all_ranks_library_verified'],
            observed_rank_processes=execution['observed_rank_processes'], resource_guard=execution['resource_guard'],
            input_sha256=sha(deck), library_sha256=digest, library_unchanged=sha(library) == digest,
            history=rows + raw_rows[1:], combined_history_inherited_prefix_exact=True,
            native_checkpoint_path=str(native_checkpoint.resolve()), native_displayed_step=target - start,
            combined_history_endpoint_index=target, native_endpoint_replay_qualified=False,
            informational_metadata_retained_in_source_and_raw_outputs=True,
            history_case=plan['history_case'],
            combined_history_source=str(source_field), raw_execution_fields=str(raw_base.with_suffix('.e')),
            native_checkpoint_records=native, original_source_unchanged=all(
                sha(p) == h for p, h in source['bindings'].items()),
            exact_prescribed_history_verified=True, passed=True,
            own_six_physical_audits_required=True)
    except Exception as error:
        result.update(error=repr(error), traceback=traceback.format_exc())
    finally:
        result['bindings'] = {str(p): sha(p) for p in paths if p.exists()}
        output.write_text(json.dumps(result, indent=2) + '\n')
        print(output, 'passed=', result['passed'], flush=True)
    assert result['passed'], result.get('error')


if __name__ == '__main__':
    main()
