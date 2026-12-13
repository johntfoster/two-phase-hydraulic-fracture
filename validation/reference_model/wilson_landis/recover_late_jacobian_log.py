"""Recover numeric directional reports from an existing interleaved MPI log.

This read-only recovery does not rerun the application or infer its lost exit
status or rank-monitor records. Missing row reports remain explicit. Global
directional agreement does not certify individual blocks or omitted columns.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re


def recover(content):
    number = r'([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)'
    actions = {}; blocks = {}
    pattern = (r'JACOBIAN_ACTION variable=(\w+) step='+number+' action_norm='+number+
               ' fd_norm='+number+' error_norm='+number+' relative_error='+number)
    for variable, step, action, fd, error, relative in re.findall(pattern, content):
        row = dict(variable=variable, step=float(step), action_norm=float(action),
                   fd_norm=float(fd), error_norm=float(error), relative_error=float(relative))
        assert actions.setdefault((variable, float(step)), row) == row, 'Conflicting action reports'
    pattern = (r'JACOBIAN_ROW column=(\w+) row=(\w+) step='+number+
               ' action_norm='+number+' error_norm='+number)
    for column, name, step, action, error in re.findall(pattern, content):
        row = dict(column=column, row=name, step=float(step), action_norm=float(action),
                   error_norm=float(error))
        assert blocks.setdefault((column, name, float(step)), row) == row, 'Conflicting row reports'
    names = sorted({key[1] for key in blocks})
    missing = [dict(column=column, row=name, step=step) for column, step in actions
               for name in names if (column, name, step) not in blocks]
    return dict(actions=list(actions.values()), row_blocks=list(blocks.values()),
                missing_row_blocks=missing,
                completion_marker_present='JACOBIAN_ACTION_PROBE_COMPLETE' in content,
                trigger_calls=sorted(set(map(int, re.findall(
                    r'LATE_JACOBIAN_TRIGGER jacobian_call=(\d+)', content)))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args()
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.case
    log = runtime/(args.case+'.log')
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    content = log.read_text(); record = recover(content)
    expected = {(v, h) for v in ['ux', 'uy', 'pw', 'pressure_cell', 'qx', 'qy']
                for h in [1e-5, 1e-7, 1e-9, 1e-11]}
    record.update(scope=__doc__, case=args.case,
                  all_requested_global_actions_recovered=
                  {(r['variable'], r['step']) for r in record['actions']} == expected,
                  application_exit_code=None, lost_online_rank_monitor_recovered=False,
                  full_jacobian_certified=False, physical_trajectory_verified=False)
    paths = [Path(__file__), log, runtime/'probe.i', runtime/'handle.json',
             Path('.agent-runtime/detached-launches')/(args.case+'-wrapper.log')]
    record['bindings'] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    output.write_text(json.dumps(record, indent=2)+'\n')
    print(output, len(record['actions']), len(record['row_blocks']), flush=True)
    assert record['completion_marker_present'] and record['all_requested_global_actions_recovered']


if __name__ == '__main__':
    main()
