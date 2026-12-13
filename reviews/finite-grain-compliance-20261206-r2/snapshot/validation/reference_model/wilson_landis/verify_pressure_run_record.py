"""Exercise terminal-prefix reader guards with synthetic saved-time fixtures."""
from pathlib import Path
import argparse
import copy
import csv
import json
import os
import numpy as np
from netCDF4 import Dataset
from pressure_run_record import read_run
from circular_fixed_crack import sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    out = Path('validation/evidence/reference-model')/(args.name+'.json')
    case = args.name+'-synthetic'
    base = Path('build/reference-model/wilson-landis')/case
    assert not runtime.exists() and not out.exists() and not base.with_suffix('.e').exists()
    runtime.mkdir(parents=True)
    times = np.array([1., 1.1, 1.2])
    with Dataset(base.with_suffix('.e'), 'w') as field:
        field.createDimension('time_step', len(times))
        field.createVariable('time_whole', 'f8', ('time_step',))[:] = times
    def write_csv(values):
        with base.with_suffix('.csv').open('w') as stream:
            writer = csv.writer(stream); writer.writerow(['time'])
            writer.writerows([[value] for value in values])
    write_csv(times)
    missing_pid = 2**30
    assert not (Path('/proc')/str(missing_pid)).exists()
    record = dict(exit_code=1, parameters=dict(end=1.5, pressure_rate=.4, pressure=.2),
        prepared_case='synthetic-not-a-physical-run', restart_time=1.,
        observed_process=dict(pid=missing_pid, birth='0', libraries={'synthetic-library': 'a'*64}),
        library_sha256='a'*64, bindings={str(base.with_suffix(suffix)): sha(base.with_suffix(suffix)) for suffix in ['.e', '.csv']})
    source = runtime/'synthetic-execution.json'
    def save(value):
        source.write_text(json.dumps(value, indent=2)+'\n')
    def rejected(label, value, allowed=True):
        save(value)
        try:
            read_run(source, case, allowed)
        except AssertionError:
            return label
        raise AssertionError('Guard failed: '+label)
    guards = [rejected('explicit_opt_in_required', record, False)]
    save(record); before = sha(source)
    run, context = read_run(source, case, True)
    assert run['exit_code'] == 1 and context['execution_exit_code'] == 1
    assert run['parameters']['end'] == 1.2 and np.isclose(run['parameters']['pressure'], .08)
    assert context['requested_end'] == 1.5 and not context['requested_time_reached']
    assert sha(source) == before and record['parameters']['end'] == 1.5
    value = copy.deepcopy(record); value['exit_code'] = None
    guards.append(rejected('terminal_receipt_required', value))
    value = copy.deepcopy(record); value['observed_process']['libraries'] = {}
    guards.append(rejected('mapped_library_witness_required', value))
    value = copy.deepcopy(record); value['observed_process']['libraries']['synthetic-library'] = 'b'*64
    guards.append(rejected('mapped_library_hash_must_match', value))
    value = copy.deepcopy(record); value['observed_process']['pid'] = os.getpid()
    value['observed_process']['birth'] = (Path('/proc/self/stat')).read_text().split(') ', 1)[1].split()[19]
    guards.append(rejected('matching_live_producer_rejected', value))
    write_csv([1., 1.1, 1.21])
    guards.append(rejected('changed_output_hash_rejected', record))
    value = copy.deepcopy(record); value['bindings'][str(base.with_suffix('.csv'))] = sha(base.with_suffix('.csv'))
    guards.append(rejected('csv_and_exodus_must_match', value))
    write_csv(times)
    value = copy.deepcopy(record); value['parameters']['end'] = 1.15
    guards.append(rejected('prefix_cannot_exceed_requested_time', value))
    value = copy.deepcopy(record); value['restart_time'] = 1.05
    guards.append(rejected('restart_time_must_match', value))
    value = copy.deepcopy(record); value['exit_code'] = 0
    guards.append(rejected('zero_exit_does_not_prove_requested_end', value, False))
    complete = copy.deepcopy(record); complete['exit_code'] = 0
    complete['parameters'].update(end=1.2, pressure=.08)
    save(complete); unchanged, complete_context = read_run(source, case)
    assert unchanged == complete and complete_context['audit_scope'] == 'completed_execution'
    save(record)
    paths = [Path(__file__), Path(__file__).with_name('pressure_run_record.py'),
             Path(__file__).with_name('circular_fixed_crack.py'), source, base.with_suffix('.e'), base.with_suffix('.csv')]
    out.write_text(json.dumps(dict(scope=__doc__, passed=True, rejected_controls=guards,
        failed_execution_retained=True, source_receipt_unmodified=True,
        explicit_prefix_context=context, completed_run_compatibility=True,
        limitations=['Synthetic time/output and provenance guards only; no mechanical or transport fields are verified.'],
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, len(guards), 'rejection controls passed', flush=True)


if __name__ == '__main__':
    main()
