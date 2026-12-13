"""Compare a fresh Newton-zero diagnostic with a recorded live cutback.

Require terminal execution, exact source-library identity, copied checkpoint
integrity and the original field-transfer gate. Residuals are MOOSE's scaled
norms. A difference establishes dependence on the computational path; it does
not identify which internal state or scaling factor caused that difference.
"""
from pathlib import Path
import hashlib
import json
import re
import numpy as np
from verify_live_native_initial_fields import capture


def main():
    name = 'physical-water-halfstep-fresh-retry-initial-r1'
    E = Path('validation/evidence/reference-model')
    receipt = E/(name+'.json')
    run = json.loads(receipt.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert run['exit_code'] == 1 and run['all_ranks_library_verified']
    assert run['parameters']['Newton_updates_allowed'] == 0
    for p, h in run['bindings'].items():
        assert sha(p) == h, p
    runtime = Path('.agent-runtime/reference-model')/name
    control_path = runtime/'diagnostic-control.json'
    control = json.loads(control_path.read_text())
    assert sha(control['deck']) == control['deck_sha256']
    for p, h in control['copied_checkpoint_hashes'].items():
        assert sha(p) == h, p
    snapshot = Path(control['parameters']['accepted_initial_fields'])
    assert sha(snapshot) == control['parameters']['accepted_initial_fields_sha256']
    with np.load(snapshot) as source:
        current = capture(Path('build/reference-model')/(name+'.e'), 0)
        assert set(source.files) == set(current)
        errors = {}
        for key in current:
            if key.startswith(('vals_nod_var', 'vals_elem_var')):
                errors[key] = float(np.max(abs(source[key]-current[key])))
            else:
                np.testing.assert_array_equal(source[key], current[key])
    maximum = max(errors.values())
    assert maximum < 5e-11
    log_path = runtime/(name+'.log')
    strip = lambda s: re.sub(r'\x1b\[[0-9;]*m', '', s)
    log = strip(log_path.read_text(errors='replace'))
    values = re.findall(r'^\s*0 Nonlinear \|R\| = ([0-9.eE+-]+)', log, re.M)
    assert len(values) == 1
    assert not re.search(r'^\s*[1-9][0-9]* Nonlinear \|R\|', log, re.M)
    assert 'DIVERGED_MAX_IT' in log and 'Solve Converged!' not in log
    assert [float(r['time']) for r in run['history']] == [.15]
    old_path = Path('build/reference-model/physical-grain-tight-water-n96-halfstep-workspace-r1-retry-log-snapshot-r1.txt')
    old = strip(old_path.read_text(errors='replace'))
    old = old.split('Time Step 3, time = 0.15625, dt = 0.00625', 1)[1]
    original = float(re.search(r'^\s*0 Nonlinear \|R\| = ([0-9.eE+-]+)', old, re.M)[1])
    fresh = float(values[0])
    factors = re.search(r'Automatic scaling factors:\n(.*?)(?=\n\s*Computing|\n\s*Finished|\n\s*0 Nonlinear)', log, re.S)
    report = dict(scope=__doc__, passed=True, case=name,
                  diagnostic_expected_failed_exit_preserved=True,
                  source_initial_field_maximum_error=maximum, initial_field_gate=5e-11,
                  field_errors=errors, retry_time=.15625, dt=.00625,
                  recorded_in_process_retry_scaled_residual=original,
                  fresh_process_scaled_residual=fresh,
                  residual_ratio=original/fresh if fresh else None,
                  fresh_scaling_output=factors[1].strip() if factors else None,
                  Newton_updates_performed=0,
                  subsequent_history_or_propagation_verified=False,
                  cause_identified=False,
                  bindings={str(p): sha(p) for p in [Path(__file__), receipt, control_path,
                      snapshot, log_path, old_path, Path('build/reference-model')/(name+'.e')]})
    out = E/(name+'-analysis-r1.json')
    assert not out.exists()
    out.write_text(json.dumps(report, indent=2)+'\n')
    print(out, 'initial fields', maximum, 'fresh/recorded scaled residual', fresh, original)


if __name__ == '__main__':
    main()
