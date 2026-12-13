"""Report exact worker identities and distinguish execution from a stopped job.

This read-only command never signals a process. Controller files alone do not
prove that a worker is still present or capable of making progress.
"""
from pathlib import Path
import argparse
import json
import os
import time


def inspect(handle):
    result = dict(pid=handle['pid'], birth_ticks=handle['birth_ticks'], alive=False)
    proc = Path('/proc', str(handle['pid']))
    try:
        fields = proc.joinpath('stat').read_text().rsplit(')', 1)[1].split()
        if int(fields[19]) != handle['birth_ticks']:
            return dict(result, reason='pid_reused')
        state = fields[0]
        status = proc.joinpath('status').read_text().splitlines()
        tracer = int(next(line.split(':', 1)[1] for line in status if line.startswith('TracerPid:')))
        return dict(result, alive=state not in ['Z', 'X'], state=state,
            stopped=state in ['T', 't'], tracer_pid=tracer,
            user_ticks=int(fields[11]), system_ticks=int(fields[12]),
            affinity=sorted(os.sched_getaffinity(handle['pid'])),
            untraced_execution_possible=state not in ['T', 't', 'Z', 'X'] and tracer == 0)
    except (FileNotFoundError, ProcessLookupError):
        return dict(result, reason='process_absent')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', nargs='+')
    args = parser.parse_args()
    records = {}
    for case in args.cases:
        path = Path('.agent-runtime/detached-launches')/(case+'-state.json')
        state = json.loads(path.read_text())
        records[case] = dict(controller=str(path),
            workers=[inspect(handle) for handle in state['worker_placements']],
            controller_child=inspect(state['child']) if 'child' in state else None,
            terminal_stage=state.get('stage'), wrapper_exit_code=state.get('wrapper_exit_code'))
    print(json.dumps(dict(observed_unix=time.time(), read_only=True, records=records), indent=2))


if __name__ == '__main__':
    main()
