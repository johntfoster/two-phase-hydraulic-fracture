"""Audit three rejected initial evaluations without Newton updates.

Keep the expected failed solver receipt. Check the accepted initial fields
and immutable checkpoint independently. Record each scaled residual and the
reported scaling factors without treating them as physical error norms.
"""
from pathlib import Path
import hashlib
import json
import re
import numpy as np
from verify_live_native_initial_fields import capture


def main():
    name = 'physical-water-halfstep-zero-update-cutbacks-r1'
    E = Path('validation/evidence/reference-model')
    receipt = E/(name+'.json')
    run = json.loads(receipt.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert run['exit_code'] == 1 and run['all_ranks_library_verified']
    for p, h in run['bindings'].items():
        assert sha(p) == h, p
    runtime = Path('.agent-runtime/reference-model')/name
    control_path = runtime/'diagnostic-control.json'
    control = json.loads(control_path.read_text())
    assert control['only_dtmin_changed']
    assert sha(control['deck']) == control['deck_sha256']
    for p, h in control['copied_checkpoint_hashes'].items():
        assert sha(p) == h, p
    snapshot = Path(run['parameters']['accepted_initial_fields'])
    assert sha(snapshot) == run['parameters']['accepted_initial_fields_sha256']
    output = Path('build/reference-model')/(name+'.e')
    current = capture(output, 0)
    errors = {}
    with np.load(snapshot) as original:
        assert set(current) == set(original.files)
        for key in current:
            if key.startswith(('vals_nod_var', 'vals_elem_var')):
                errors[key] = float(np.max(abs(original[key]-current[key])))
            else:
                np.testing.assert_array_equal(original[key], current[key])
    assert max(errors.values()) < 5e-11
    log_path = runtime/(name+'.log')
    log = re.sub(r'\x1b\[[0-9;]*m', '', log_path.read_text(errors='replace'))
    norms = list(map(float, re.findall(r'^\s*0 Nonlinear \|R\| = ([0-9.eE+-]+)', log, re.M)))
    assert len(norms) == 3 and all(np.isfinite(norms))
    assert not re.search(r'^\s*[1-9][0-9]* Nonlinear \|R\|', log, re.M)
    assert log.count('DIVERGED_MAX_IT iterations 0') == 3
    assert 'Solve Converged!' not in log
    assert [float(r['time']) for r in run['history']] == [.15]
    factors = []
    for block in log.split('Automatic scaling factors:\n')[1:]:
        pairs = re.findall(r'^  ([a-z_]+): ([0-9.eE+-]+)$', block.split('\n\n', 1)[0], re.M)
        assert len(pairs) == 8
        factors.append({key: float(value) for key, value in pairs})
    assert len(factors) == 3
    report = dict(scope=__doc__, passed=True, case=name,
                  expected_failed_execution_preserved=True, Newton_updates_performed=0,
                  trial_times=[.15625, .153125, .1515625], trial_dt=[.00625, .003125, .0015625],
                  scaled_initial_residuals=norms, automatic_scaling_factors=factors,
                  maximum_scaled_residual_ratio=max(norms)/min(norms),
                  initial_field_maximum_error=max(errors.values()), field_gate=5e-11,
                  subsequent_history_or_propagation_verified=False,
                  cause_of_original_Newton_cutback_failure_identified=False,
                  bindings={str(p): sha(p) for p in [Path(__file__), receipt, control_path,
                      snapshot, output, log_path]})
    target = E/(name+'-analysis-r1.json')
    assert not target.exists()
    target.write_text(json.dumps(report, indent=2)+'\n')
    print(target, 'scaled norms', norms, 'initial field error', max(errors.values()))


if __name__ == '__main__':
    main()
