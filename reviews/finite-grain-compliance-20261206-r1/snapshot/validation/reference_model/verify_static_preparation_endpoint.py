"""Check the converged static endpoint without treating its solver guess as loading.

The bound all-state audit remains unchanged, including inadmissible projected
initial guesses. Coupled loading histories must still pass all saved states.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--admissibility', required=True)
    parser.add_argument('--equilibrium', required=True); parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json'); assert not output.exists()
    run_path = E/(args.case+'.json'); run = json.loads(run_path.read_text()); p = run['parameters']
    assert run['exit_code'] == 0 and p['stage'] == 'mechanical_preparation'
    assert p['initial_guess_is_not_a_loading_history'] and p['prepare_only']
    exodus = Path('build/reference-model')/(args.case+'.e'); digest = hashlib.sha256(exodus.read_bytes()).hexdigest()
    assert run['bindings'][str(exodus)] == digest
    audit_path = E/(args.admissibility+'.json'); audit = json.loads(audit_path.read_text())
    eq_path = E/(args.equilibrium+'.json'); eq = json.loads(eq_path.read_text())
    assert audit['case'] == args.case and eq['case'] == args.case and eq['passed']
    assert audit['exodus_sha256'] == digest and eq['bindings'][str(exodus)] == digest
    assert audit['execution_receipt_sha256'] == hashlib.sha256(run_path.read_bytes()).hexdigest()
    with Dataset(exodus) as f:
        times = np.asarray(f['time_whole'][:]); assert len(times) > 1
    final = audit['history'][-1]; assert final['time'] == float(times[-1])
    tolerance = 32*np.finfo(float).eps
    passed = bool(final['minimum_J'] > 0 and min(final['minimum_pore_by_entity'].values()) > 0
        and final['minimum_density_ratio'] > 0 and final['raw_saturation_bounds'][0] >= -tolerance
        and final['raw_saturation_bounds'][1] <= 1+tolerance and final['raw_damage_bounds'][0] >= -tolerance
        and final['raw_damage_bounds'][1] <= 1+tolerance)
    paths = [Path(__file__), run_path, audit_path, eq_path, exodus, Path(__file__).with_name('diagnose_fracture_admissibility.py')]
    output.write_text(json.dumps(dict(scope=__doc__, case=args.case, passed=passed, final_state=final,
        all_saved_preparation_states_passed=audit['sampled_admissibility_passed'],
        initial_projected_guess_is_not_a_physical_loading_state=True,
        independent_static_equilibrium_passed=True, global_polynomial_positivity_certificate=False,
        coupled_flow_verified=False, physical_opening_range_established=False,
        bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(output, passed); assert passed


if __name__ == '__main__':
    main()
