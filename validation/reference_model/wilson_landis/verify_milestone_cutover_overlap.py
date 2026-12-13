"""Verify accepted-field overlap after replacing a long run by an audited milestone.

This is a continuation diagnostic. The retired producer has no successful
execution verdict, and the live producer remains unfinished. Compare frozen
copies of every common accepted state, including boundary multipliers.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import time

import numpy as np
from capture_wl_diagnostic_states_r2 import witnesses
from verify_unused_gradient_coupled_parity import read


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('retired')
    p.add_argument('milestone')
    p.add_argument('--retirement-proof', type=Path, required=True)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    evidence = Path('validation/evidence/reference-model')
    fields = Path('build/reference-model/wilson-landis')
    runtime = Path('.agent-runtime/reference-model/wilson-landis')
    output = evidence/(a.name+'.json')
    assert not output.exists()
    retirement = json.loads(a.retirement_proof.read_text())
    assert retirement['retired_case'] == a.retired and retirement['owned_old_worker_absent']
    assert retirement['replacement_fine_case'] == a.milestone
    for name, digest in retirement['bindings'].items():
        assert sha(name) == digest, name
    old_receipt = evidence/(a.retired+'.json')
    old = json.loads(old_receipt.read_text())
    assert old['exit_code'] != 0 and old['all_ranks_library_verified']
    for name, digest in old['bindings'].items():
        assert sha(name) == digest, name
    control_path = runtime/a.milestone/'input-control.json'
    control = json.loads(control_path.read_text())
    parameters = control['parameters']
    app = Path(parameters['app']).resolve()
    library = sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')
    assert library == old['library_sha256']
    handle_path = runtime/a.milestone/'handle.json'
    handle = json.loads(handle_path.read_text())
    before = witnesses(handle, app, library, parameters['mpi_ranks'])
    copies, original_hashes = [], {}
    for case, suffix in [(a.retired, 'retired'), (a.milestone, 'milestone')]:
        source = fields/(case+'.e')
        digest = sha(source)
        target_case = a.name+'-'+suffix
        target = fields/(target_case+'.e')
        assert not target.exists()
        shutil.copy2(source, target)
        assert sha(source) == digest == sha(target), 'Preserve capture; source changed during copying.'
        copies.append((target_case, target))
        original_hashes[str(source)] = digest
    assert witnesses(handle, app, library, parameters['mpi_ranks']) == before
    left, right = [read(case)[0] for case, _ in copies]
    count = len(left['time'])
    assert count > old['parameters']['native_recovery_inherited_frames']
    np.testing.assert_array_equal(left['time'], right['time'][:count])
    np.testing.assert_array_equal(left['points'], right['points'])
    assert set(left['conn']) == set(right['conn'])
    for name in left['conn']:
        np.testing.assert_array_equal(left['conn'][name], right['conn'][name])
    assert set(left['masks']) == set(right['masks'])
    for name in left['masks']:
        np.testing.assert_array_equal(left['masks'][name], right['masks'][name][:count])
    metrics = {}
    for kind in ['nodal', 'cell', 'glob']:
        assert set(left[kind]) == set(right[kind])
        for name, value in left[kind].items():
            if kind == 'glob' and name in ['nonlinear_iterations', 'linear_iterations']:
                continue
            other = right[kind][name][:count]
            assert np.isfinite(value).all() and np.isfinite(other).all()
            error = float(np.max(abs(value-other)))
            metrics[kind+'/'+name] = dict(maximum_absolute_difference=error,
                bitwise_equal=bool(np.array_equal(value, other)), passed=error <= 5e-11)
    paths = [Path(__file__), Path(__file__).with_name('capture_wl_diagnostic_states_r2.py'),
             Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),
             a.retirement_proof, old_receipt, control_path, handle_path, *[p for _, p in copies]]
    result = dict(scope=__doc__, passed=all(row['passed'] for row in metrics.values()),
        recorded_unix=time.time(), retired_case=a.retired, live_case=a.milestone,
        retired_application_exit_code=old['exit_code'], live_application_execution_complete=False,
        accepted_states_compared=count, common_times=left['time'].tolist(),
        all_observables_bitwise_equal=all(row['bitwise_equal'] for row in metrics.values()),
        metrics=metrics, maximum_absolute_field_gate=5e-11,
        copied_source_hashes_at_capture=original_hashes,
        live_worker_witnesses_before_and_after=before,
        original_mass_work_and_growth_qualification_supplied=False,
        full_KGD_agreement_verified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], result['all_observables_bitwise_equal'], flush=True)
    assert result['passed']


if __name__ == '__main__':
    main()
