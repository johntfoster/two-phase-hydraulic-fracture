"""Bind a frozen accepted history to its previously verified native initial slice."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from accepted_history_snapshot import require_closed_history_data
from verify_live_native_initial_fields import capture


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--initial-gate', required=True)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json')
    assert not output.exists()
    receipt = E/(args.case+'.json'); run = json.loads(receipt.read_text())
    assert run['accepted_history_snapshot'] and require_closed_history_data(run)
    initial_path = E/(args.initial_gate+'.json'); initial = json.loads(initial_path.read_text())
    assert initial['passed'] and initial['absolute_gate'] == 5e-11
    assert initial['case'] == run['parameters']['snapshot_source_case']
    assert initial['source'] == run['parameters']['native_restart_from']
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p, h in initial['bindings'].items(): assert sha(p) == h, p
    field = Path('build/reference-model')/(args.case+'.e')
    current = capture(field, 0); errors = {}
    frozen = Path(initial['initial_snapshot'])
    with np.load(frozen) as old:
        assert set(current) == set(old.files)
        for key in current:
            if key.startswith(('vals_nod_var', 'vals_elem_var')):
                errors[key] = float(np.max(abs(current[key]-old[key])))
            else:
                np.testing.assert_array_equal(current[key], old[key])
    maximum = max(errors.values()); passed = maximum < 5e-11
    paths = [Path(__file__), receipt, initial_path, frozen, field,
             Path(__file__).with_name('accepted_history_snapshot.py'),
             Path(__file__).with_name('verify_live_native_initial_fields.py')]
    output.write_text(json.dumps(dict(passed=passed, scope=__doc__, case=args.case,
        maximum_absolute_field_difference=maximum, absolute_gate=5e-11,
        native_initial_time=float(current['time']), errors=errors,
        snapshot_restart_qualified=False, subsequent_mass_and_work_verified=False,
        source_run_completion_verified=False, bindings={str(p): sha(p) for p in paths}), indent=2)+'\n')
    print(output, passed, maximum, flush=True)
    assert passed


if __name__ == '__main__': main()
