"""Qualify an immutable running-source snapshot with the original six checks.

Use its explicit native counter and saved history. Keep the assembled
pressure observations separate from native recovery and use an independent
unloaded displacement reference for the profile extraction.
"""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', required=True)
    parser.add_argument('--case', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--cpus', type=int, nargs='+', required=True)
    parser.add_argument('--audit-cpu', type=int, required=True)
    parser.add_argument('--unloaded-reference', required=True)
    parser.add_argument('--pressure-history-source', required=True)
    parser.add_argument('--pressure-history-name', required=True)
    args = parser.parse_args()
    E, D, B = (Path(p) for p in ['validation/evidence/reference-model',
        '.agent-runtime/detached-launches', 'build/reference-model/wilson-landis'])
    proof = E / (args.snapshot + '.json')
    snapshot = checked(proof)
    assert snapshot['snapshot_integrity_verified'] and not snapshot['physical_history_qualified']
    state_path = D / (args.name + '-state.json')
    output = E / (args.name + '-owner-execution.json')
    assert not state_path.exists() and not output.exists()
    state = dict(stage='closing_immutable_accepted_snapshot', passed=False,
                 started_unix=time.time(), stages=[], original_producer_interrupted=False)
    paths = [Path(__file__), proof]

    def save():
        state['observed_unix'] = time.time()
        temporary = state_path.with_suffix('.tmp')
        temporary.write_text(json.dumps(state, indent=2) + '\n')
        temporary.replace(state_path)

    def execute(label, script, arguments, receipt):
        state['stage'] = label
        log = D / (args.name + '-' + label + '.log')
        with log.open('x') as stream:
            child = subprocess.Popen([sys.executable, str(Path(__file__).parent / script), *arguments],
                stdout=stream, stderr=subprocess.STDOUT,
                env=dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'))
            state['active_child'] = dict(pid=child.pid, birth_ticks=int(
                Path('/proc', str(child.pid), 'stat').read_text().rsplit(')', 1)[1].split()[19]))
            save()
            code = child.wait()
        state.pop('active_child')
        state['stages'].append(dict(label=label, exit_code=code))
        paths.append(log)
        save()
        assert code == 0, (label, code)
        result = checked(E / (receipt + '.json'))
        paths.append(E / (receipt + '.json'))
        return result

    case = args.case
    cpu_args = [str(cpu) for cpu in args.cpus]
    try:
        closed = execute('zero_advance_closure', 'close_running_accepted_snapshot_r1.py',
            [snapshot['source_case'], '--proof', str(proof), '--name', case,
             '--cpus', *cpu_args, '--wall-limit-seconds', '900'], case)
        assert closed['zero_new_advances_and_all_saved_variables_identical']
        assert closed['original_execution_exit_code'] is None
        frozen = Path('.archive') / (case + '-native-source')
        records = []
        for old in frozen.rglob('*'):
            if old.is_file():
                new = B / (case + '_cp') / old.relative_to(frozen)
                new.parent.mkdir(parents=True, exist_ok=True)
                assert not new.exists()
                shutil.copy2(old, new)
                assert sha(old) == sha(new)
                records.append(dict(source=str(old), target=str(new), sha256=sha(new)))
        assert records
        materialization = E / (case + '-native-materialization-r1.json')
        assert not materialization.exists()
        materialization.write_text(json.dumps(dict(case=case, passed=True,
            exact_native_bytes_only=True, records=records), indent=2) + '\n')
        paths.append(materialization)
        suite = execute('original_physical_audits', 'run_kgd_audits_on_assigned_cpu.py',
            [case, '--cpu', str(args.audit_cpu)], case + '-constraint-audits-r3-execution')
        assert suite['passed'] and suite['physical_tolerances_unchanged'] and len(suite['stages']) == 6
        native = case + '-end-native-readback-r1'
        decoded = execute('fresh_native_readback', 'replay_successful_kgd_native_r1.py',
            [case, '--name', native, '--cpus', *cpu_args], native)
        assert decoded['exact_native_replay_verified']
        os.sched_setaffinity(0, {args.audit_cpu})
        physical = ['--mass', case + '-stable-enrichment-mass-r1',
                    '--work', case + '-stable-enrichment-constraint-work-r1',
                    '--admissibility', case + '-original-audits-r2-admissibility']
        profiles = case + '-qualified-profiles-r1'
        execute('qualified_profiles', 'extract_graded_circular_kgd_profiles_r2.py',
            [case, '--reference-case', args.unloaded_reference, '--reference-state', '0',
             *physical, '--name', profiles], profiles)
        observations = case + '-qualified-observables-r1'
        execute('qualified_observables', 'compare_completed_kgd_observables_r2.py',
            [case, '--profiles', profiles, *physical, '--name', observations], observations)
        joined = execute('qualified_pressure_join', 'join_qualified_kgd_pressure_histories_r1.py',
            ['--reports', args.pressure_history_source, observations, '--name', args.pressure_history_name],
            args.pressure_history_name)
        state.update(stage='accepted_running_prefix_physically_audited_and_native_decoded', passed=True,
            qualified_case=case, qualified_saved_states=snapshot['accepted_saved_states'],
            native_checkpoint_counter=snapshot['native_checkpoint_counter'],
            normalized_endpoint=snapshot['accepted_normalized_endpoint'], native_readback=native,
            qualified_profiles=profiles, qualified_observations=observations,
            qualified_pressure_history=args.pressure_history_name,
            joined_accepted_pressure_records=joined['joined_accepted_records'],
            full_KGD_agreement_verified=False, physical_opening_range_verified=False,
            isolated_runtime_speedup_established=False)
    except Exception as error:
        state.update(stage='stopped_for_inspection', error=repr(error), traceback=traceback.format_exc())
    finally:
        save()
        paths.append(state_path)
        output.write_text(json.dumps(dict(state, bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')


if __name__ == '__main__':
    main()
