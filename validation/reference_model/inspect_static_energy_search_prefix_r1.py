"""Preserve and check search updates without declaring a static solve complete."""
from pathlib import Path
import argparse
import csv
import hashlib
import io
import json
import math
import re
import sys


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inspect(log, history, directions):
    pattern = (r'STATIC_ENERGY_STEP old=(\S+) new=(\S+) work=(\S+) '
               r'lambda=(\S+) cuts=(\d+) fallback=(\d+)')
    rows = []
    for match in re.finditer(pattern, log):
        old, new, work, fraction = map(float, match.groups()[:4])
        allowance = 32 * sys.float_info.epsilon * max(abs(old), 1e-10)
        row = dict(old=old, new=new, projected_work=work,
                   fraction=fraction, cuts=int(match[5]),
                   diagonal=bool(int(match[6])),
                   passed=bool(all(map(math.isfinite, (old, new, work, fraction)))
                               and work < 0 and 0 < fraction <= 1
                               and new <= old + 1e-4 * work + allowance
                               and new <= old + allowance))
        if directions:
            # A live log may end between its energy and direction records.
            following = log[match.end():].split('STATIC_ENERGY_STEP', 1)[0]
            direction = re.search(
                r'STATIC_ENERGY_DIRECTION reversed=(\d+) diagonal=(\d+) control_flip=(\d+)',
                following)
            if direction is None:
                break
            row.update(reversed=bool(int(direction[1])),
                       control_flip=bool(int(direction[3])))
            assert row['diagonal'] == bool(int(direction[2]))
            assert not row['control_flip'], 'This observation requires the natural search direction.'
        rows.append(row)
    assert rows and all(row['passed'] for row in rows)
    states = list(csv.DictReader(io.StringIO(history)))
    assert states and all(float(row['time']) == 0 for row in states), (
        'Accepted numerical steps need full independent qualification, not this prefix observer.')
    return dict(accepted_search_updates=rows, count=len(rows),
                accepted_numerical_steps=0,
                relative_merit_decrease=1 - rows[-1]['new'] / rows[0]['old'],
                rejected_pore_domain_messages=log.count('Reference mineral state leaves inadmissible pore volume:'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    parser.add_argument('--old-case', required=True)
    parser.add_argument('--new-case', required=True)
    parser.add_argument('--initial-parity', required=True)
    parser.add_argument('--runtime', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence / (args.name + '.json')
    archive = Path('.archive') / args.name
    assert not output.exists() and not archive.exists()
    archive.mkdir()
    paths = [Path(__file__), Path(args.initial_parity), Path(args.runtime)]
    parity = json.loads(Path(args.initial_parity).read_text())
    assert parity['passed'] and parity['all_independent_initial_fields_exact']
    for path, digest in parity['bindings'].items():
        assert sha(path) == digest, path
    runtime = json.loads(Path(args.runtime).read_text())
    owner = next(row for row in runtime['owners'] if row['name'] == args.new_case)
    assert owner['owner_verified_live'] and len(owner['actual_MOOSE_ranks']) == 3
    results = {}
    for label, case in [('old', args.old_case), ('new', args.new_case)]:
        log_source = Path('.agent-runtime/reference-model') / case / (case + '.log')
        csv_source = Path('build/reference-model') / (case + '.csv')
        log = archive / (label + '.log')
        history = archive / (label + '.csv')
        log.write_bytes(log_source.read_bytes())
        history.write_bytes(csv_source.read_bytes())
        paths.extend([log, history])
        results[label] = inspect(log.read_text(errors='replace'), history.read_text(), label == 'new')
    assert results['old']['accepted_search_updates'][0]['old'] == results['new']['accepted_search_updates'][0]['old']
    old_run = evidence / (args.old_case + '.json')
    prior = json.loads(old_run.read_text())
    assert prior['exit_code'] == 1 and prior['all_ranks_library_verified']
    paths.append(old_run)
    result = dict(scope=__doc__, passed=True, observations=results,
                  same_initial_state_verified=True,
                  natural_reversed_Newton_updates=sum(row['reversed'] and not row['diagonal']
                                                     for row in results['new']['accepted_search_updates']),
                  original_static_equilibrium_verified=False,
                  physical_time_advanced=False, opening_gate9_verified=False,
                  performance_speedup_claimed=False,
                  trial_domain_rejections_are_not_accepted_states=True,
                  original_termination_preserved=True,
                  bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, results['old']['count'], results['new']['count'], flush=True)


if __name__ == '__main__':
    main()
