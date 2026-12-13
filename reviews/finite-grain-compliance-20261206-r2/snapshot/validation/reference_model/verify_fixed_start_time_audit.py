"""Verify physical-start accounting against saved baselines and a coupled witness."""
from pathlib import Path
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring

from verify_fixed_start_finite_well_transport import audit
from verify_finite_well_transport_batched import audit as old_audit


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root = Path('validation/evidence/reference-model')
    result_path = root/'finite-well-fixed-start-audit-verification.json'
    assert not result_path.exists()
    records, bindings = [], {}
    for kind in ['water', 'gas-water']:
        name = f'finite-well-{kind}-n16-dt0p01-mpi4-t3p2'
        path = root/(name+'-mass.json')
        previous = json.loads(path.read_text())['cases'][0]
        current = audit(name)
        maximum = 0.
        for key in ['independent_constitutive_mass_defect', 'raw_saturation_bounds',
                    'maximum_numerical_pressure_work', 'time_integrated_numerical_pressure_work']:
            maximum = max(maximum, float(np.max(abs(np.asarray(current[key])-np.asarray(previous[key])))))
        for key in ['global_phase_mass_defects', 'maximum_element_phase_mass_rate_defects']:
            maximum = max(maximum, max(abs(current[key][f]-previous[key][f]) for f in previous[key]))
        assert maximum < 3e-13
        records.append(dict(case=name, maximum_difference_from_completed_scalar_audit=maximum))
        bindings[str(path)] = digest(path)
        bindings[str(root/(name+'.json'))] = current['execution_receipt_sha256']
        bindings['build/reference-model/'+name+'.e'] = current['exodus_sha256']
    name = 'finite-well-gas-water-fixed-start-four-step-smoke'
    witness = audit(name)
    assert witness['parameters']['dt'] == .005 and witness['parameters']['source_start_time'] == .01
    assert witness['steps'] == 4 and abs(witness['final_time']-.02) < 1e-12
    # A source rule tied to dt would incorrectly add a gas mass5e-6 during
    # the second accepted step. Read the actual compiled inventory directly.
    path = Path('build/reference-model')/(name+'.e')
    with Dataset(path) as mesh:
        names = list(chartostring(mesh['name_elem_var'][:]))
        times = np.asarray(mesh['time_whole'][:])
        gas_mass = np.asarray(mesh[f'vals_elem_var{names.index("gas_mass_cell")+1}eb1'][:]).sum(axis=1)*(6/8)**2
    p = witness['parameters']
    correct = p['rate']*p['gas_source_fraction']*np.r_[0, np.cumsum(np.diff(times)*(times[1:]>.01+1e-10))]
    wrong = p['rate']*p['gas_source_fraction']*np.r_[0, np.cumsum(np.diff(times)*(times[1:]>.005+1e-10))]
    correct_defect = float(np.max(abs(gas_mass-gas_mass[0]-correct)))
    wrong_defect = float(np.max(abs(gas_mass-gas_mass[0]-wrong)))
    assert correct_defect < 2e-9 and abs(wrong_defect-5e-6) < 1e-10
    rejected = False
    try:
        old_audit(name)
    except AssertionError:
        rejected = True
    assert rejected, 'The old source-start assumption must fail this coupled witness'
    bindings[str(root/(name+'.json'))] = witness['execution_receipt_sha256']
    bindings[str(path)] = witness['exodus_sha256']
    for path in [Path(__file__), Path('validation/reference_model/verify_fixed_start_finite_well_transport.py'),
                 Path('validation/reference_model/verify_finite_well_transport_batched.py'),
                 Path('validation/reference_model/run_finite_well_fixed_start.py')]:
        bindings[str(path)] = digest(path)
    output = dict(passed=True, scope='Default source-start preservation against two full scalar audits and a four-step two-fluid witness with a deliberately incorrect dt-based source ledger',
        default_preservation=records, coupled_witness=witness,
        omitted_fixed_source_start_negative_control=dict(old_auditor_rejected=rejected,
            correct_global_gas_mass_defect=correct_defect, incorrect_global_gas_mass_defect=wrong_defect),
        source_sha256=bindings)
    result_path.write_text(json.dumps(output, indent=2)+'\n')
    print(result_path)


if __name__ == '__main__':
    main()
