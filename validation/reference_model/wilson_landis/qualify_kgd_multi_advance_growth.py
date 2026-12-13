"""Qualify a completed multi-increment continuation without rerunning its solve.

Retain the original owner result, including any wrapper failure. A successful
application must independently pass its history, input and physical audits.
"""
from pathlib import Path
import argparse
import json
import subprocess
import sys

import numpy as np
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked, sha, compare_prefix

E = Path('validation/evidence/reference-model')
B = Path('build/reference-model/wilson-landis')


def verify_history(source, case, baseline, expected_advances, target):
    receipts = [checked(E / (n + '.json')) for n in (source, case, baseline)]
    assert expected_advances > 0
    counts = compare_prefix(B / (source + '.e'), B / (case + '.e'))
    assert counts['complete_frames'] == counts['prefix_frames'] + expected_advances
    # compare_prefix checks every inherited time, field, static value and mask.
    times = []
    for n, receipt in zip((source, case, baseline), receipts):
        with Dataset(B / (n + '.e')) as field:
            times.append(np.asarray(field['time_whole'][:], float)
                         / receipt['parameters']['time_scale'])
    assert len(times[2]) >= len(times[1])
    np.testing.assert_allclose(times[1], times[2][:len(times[1])], rtol=0, atol=1e-12)
    np.testing.assert_allclose(times[1][-1], target, rtol=0, atol=1e-12)
    return dict(complete_inherited_prefix=counts,
                normalized_saved_times=times[1].tolist(),
                matched_baseline_saved_times=len(times[1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--plan', required=True)
    parser.add_argument('--preflight', required=True)
    parser.add_argument('--expected-input', required=True)
    parser.add_argument('--owner-launch', required=True)
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    output = E / (a.name + '.json')
    assert not output.exists()
    launch = checked(a.owner_launch)
    proc = Path('/proc', str(launch['pid']))
    if proc.exists():
        stat = (proc / 'stat').read_text().rsplit(')', 1)[1].split()
        assert int(stat[19]) != launch['birth_ticks'] or stat[0] in ('Z', 'X')
    owner_path = E / (a.case + '-owner-execution.json')
    original_owner = checked(owner_path)
    plan, preflight = checked(a.plan), checked(a.preflight)
    assert preflight['passed'] and preflight['all_other_input_bytes_identical']
    assert sha(a.expected_input) in preflight['bindings'].values()
    app_path = E / (a.case + '.json')
    app = checked(app_path)
    assert app['exit_code'] == 0 and app['resource_guard'] is None
    assert app['all_ranks_library_verified'] and app['library_unchanged']
    assert app['library_sha256'] == checked(E / (plan['source'] + '.json'))['library_sha256']
    actual_input = Path('.agent-runtime/reference-model/wilson-landis') / a.case / 'flow.i'
    assert actual_input.read_bytes() == Path(a.expected_input).read_bytes()
    history = verify_history(plan['source'], a.case, plan['baseline'],
                             plan['expected_new_advances'], plan['expected_normalized_target'])
    audit_path = E / (a.case + '-constraint-audits-r3-execution.json')
    if not audit_path.exists():
        subprocess.run([sys.executable, str(Path(__file__).with_name(
            'audit_kgd_with_constraint_work_r3.py')), a.case], check=True)
    audits = checked(audit_path)
    assert audits['passed'] and audits['physical_tolerances_unchanged']
    assert {r['label'] for r in audits['stages']} == {
        'common-damage', 'damage-history', 'mass', 'admissibility', 'work', 'matrix-storage'}
    for row in audits['stages']:
        assert row['exit_code'] == 0 and checked(row['receipt'])['passed']
    transfer = a.case + '-initial-transfer-r1'
    transfer_path = E / (transfer + '.json')
    if not transfer_path.exists():
        subprocess.run([sys.executable, str(Path(__file__).with_name(
            'verify_prepared_kgd_transfer.py')), a.case, '--name', transfer], check=True)
    assert checked(transfer_path)['passed']
    paths = [Path(__file__), Path(__file__).with_name('verify_kgd_bracket_prefix.py'),
             Path(a.plan), Path(a.preflight), Path(a.owner_launch), owner_path,
             app_path, actual_input, Path(a.expected_input), audit_path, transfer_path,
             *[B / (n + '.e') for n in (plan['source'], a.case, plan['baseline'])]]
    result = dict(scope=__doc__, passed=True, case=a.case, **history,
                  original_owner_passed=original_owner['passed'],
                  original_owner_record_preserved=True, no_new_solve=True,
                  all_six_physical_audits_passed=True,
                  full_KGD_agreement_verified=False,
                  bindings={str(p): sha(p) for p in paths})
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
