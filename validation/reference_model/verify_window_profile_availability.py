"""Withhold a side fit and require unchanged wider-window profiles.

Only measurement metadata is withheld. The saved finite-element solution,
sampling section and physical coefficients remain byte-identical.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import os
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--opening', required=True)
    parser.add_argument('--domain-gate', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    baseline_path, opening_path = [E/(name+'.json') for name in [args.baseline, args.opening]]
    baseline, opening = [json.loads(path.read_text()) for path in [baseline_path, opening_path]]
    assert baseline['case'] == opening['case'] and baseline['completed_reference_records_exactly_reproduced']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for record in [baseline, opening]:
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    fixture_name = args.name+'-withheld-opening'
    fixture_path = E/(fixture_name+'.json')
    flow_name = args.name+'-withheld-flow'
    output = E/(args.name+'.json')
    assert not fixture_path.exists() and not output.exists() and not (E/(flow_name+'.json')).exists()
    fixture = copy.deepcopy(opening)
    assert fixture['records'] and all('primary_candidate' in row for row in fixture['records'])
    for row in fixture['records']:
        row.pop('primary_candidate')
        row.pop('candidate_opening_current_geometry', None)
    fixture.update(withheld_preferred_side_fit_control=True, withheld_fit_scope=__doc__)
    fixture['bindings'].update({str(p):sha(p) for p in [Path(__file__), opening_path]})
    fixture_path.write_text(json.dumps(fixture, indent=2)+'\n')
    field = Path('build/reference-model')/(opening['case']+'.e')
    before = sha(field)
    command = [sys.executable, 'validation/reference_model/measure_accepted_window_profiles.py',
        '--mode', 'flow', '--domain-gate', args.domain_gate, opening['case'],
        '--opening', fixture_name, '--name', flow_name]
    result = subprocess.run(command, env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'))
    assert result.returncode == 0
    flow_path = E/(flow_name+'.json')
    flow = json.loads(flow_path.read_text())
    expected = [row for row in baseline['records'] if row['interval_kind'] == 'sampling_window']
    assert flow['records'] == expected and len(expected) == len(fixture['records'])
    assert not any(row.get('interval_kind') == 'candidate_opening' for row in flow['records'])
    assert sha(field) == before
    for p, h in flow['bindings'].items():
        assert sha(p) == h, p
    paths = [Path(__file__), baseline_path, opening_path, fixture_path, flow_path, field]
    output.write_text(json.dumps(dict(passed=True, scope=__doc__, case=opening['case'],
        unchanged_window_profile_records=len(expected), candidate_opening_profiles_generated=False,
        saved_solution_bytes_unchanged=True, sampling_window_is_not_aperture=True,
        physical_opening_resolution_verified=False, command=command, exit_code=result.returncode,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, 'window records unchanged:', len(expected), flush=True)


if __name__ == '__main__':
    main()
