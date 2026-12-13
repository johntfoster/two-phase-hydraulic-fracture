"""Read a complete pressure run or an explicitly requested terminal accepted prefix."""
from pathlib import Path
import copy
import csv
import json
import numpy as np
from netCDF4 import Dataset
from circular_fixed_crack import sha


def saved_times(original, case):
    base = Path('build/reference-model/wilson-landis')/case
    bound = {Path(path).resolve() for path in original['bindings']}
    assert base.with_suffix('.e').resolve() in bound and base.with_suffix('.csv').resolve() in bound
    with Dataset(base.with_suffix('.e')) as field:
        times = np.asarray(field['time_whole'][:])
    with base.with_suffix('.csv').open() as stream:
        csv_times = np.array([float(row['time']) for row in csv.DictReader(stream)])
    assert len(times) > 1 and len(times) == len(csv_times)
    assert np.all(np.isfinite(times)) and np.all(np.diff(times) > 0)
    assert np.max(abs(times-csv_times)) < 1e-12
    assert abs(times[0]-original['restart_time']) < 1e-12
    assert times[-1] <= original['parameters']['end']+1e-12
    return times


def read_run(source, case, allow_failed_prefix=False):
    original = json.loads(Path(source).read_text())
    assert all(sha(path) == value for path, value in original['bindings'].items())
    code = original['exit_code']
    assert isinstance(code, int), 'A terminal execution receipt is required.'
    parameters = original['parameters']
    context = dict(execution_exit_code=code, audit_scope='completed_execution',
                   requested_end=parameters.get('end'), accepted_end=parameters.get('end'),
                   requested_time_reached=True if 'end' in parameters else None)
    if code == 0:
        if 'pressure_rate' in parameters:
            times = saved_times(original, case)
            assert abs(times[-1]-parameters['end']) < 1e-12, 'Successful execution did not reach its requested end.'
            context['accepted_end'] = float(times[-1])
        return original, context
    assert allow_failed_prefix, 'Failed execution requires explicit --allow-failed-prefix.'
    assert parameters['pressure_rate'] > 0 and 'prepared_case' in original
    observed = original['observed_process']
    assert observed and observed['libraries']
    assert set(observed['libraries'].values()) == {original['library_sha256']}
    handle = Path('/proc')/str(observed['pid'])/'stat'
    if handle.exists():
        state = handle.read_text().split(') ', 1)[1].split()
        assert state[19] != str(observed['birth']) or state[0] == 'Z', 'Producer still live.'
    times = saved_times(original, case)
    context.update(audit_scope='accepted_prefix_of_failed_execution',
                   accepted_end=float(times[-1]), requested_time_reached=bool(abs(times[-1]-parameters['end']) < 1e-12),
                   producer_handle_inactive=True, accepted_states=len(times))
    run = copy.deepcopy(original)
    run['parameters']['end'] = float(times[-1])
    run['parameters']['pressure'] = parameters['pressure_rate']*(float(times[-1])-1)
    return run, context
