"""Regress batched constituent roots and full ledgers against scalar evidence."""
from dataclasses import replace
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np

from model import Data, evaluate
from verify_finite_well_transport_batched import audit, phase_masses


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evidence-name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.evidence_name+'.json')
    assert not output.exists()
    rng = np.random.default_rng(438129)
    base = Data()
    families = [base, replace(base, capillary_offset=0., capillary_curvature=0.),
        replace(base, mass=np.array([.53, .23])),
        replace(base, phi0=np.array([.4, 0.])),
        replace(base, mass=np.array([0., .9])),
        replace(base, fluid_bulk=np.array([0., 0.]))]
    primitive = []
    for data in families:
        F = np.eye(3)[None]+rng.normal(0, .025, (60, 3, 3))
        inverse, J = np.linalg.inv(F), np.linalg.det(F)
        d = np.r_[0., 1., rng.uniform(0, 1, 58)]
        gradient = rng.normal(0, .03, (60, 3))
        pw = rng.uniform(-.08, .4, 60)
        S = np.r_[0., 1., rng.uniform(0, 1, 58)]
        actual = phase_masses(F, inverse, J, d, gradient, pw, S, data)
        expected = [evaluate(f, di, q, p, s, data) for f, di, q, p, s in zip(F, d, gradient, pw, S)]
        defects = {}
        for key in ['masses', 'fractions']:
            values = np.array([e[key] for e in expected])
            defects[key] = float(np.max(abs(actual[key]-values)))
            np.testing.assert_allclose(actual[key], values, rtol=2e-13, atol=3e-15)
        primitive.append(dict(states=len(F), maximum_absolute_defects=defects))
    evidence = Path('validation/evidence/reference-model')
    records, bindings = [], {}
    for name in ['finite-well-water-n8-dt0p01-mpi2-t3p2',
                 'finite-well-gas-water-n8-dt0p01-mpi2-t3p2',
                 'finite-well-water-n16-dt0p01-mpi4-t3p2',
                 'finite-well-gas-water-n16-dt0p01-mpi4-t3p2',
                 'finite-well-water-n32-dt0p01-mpi4-t3p2']:
        path = evidence/(name+'-mass.json')
        old = json.loads(path.read_text())['cases'][0]
        current = audit(name)
        errors = {}
        for key in ['source_integral', 'nonzero_source_cells', 'steps', 'final_time',
                    'raw_saturation_bounds', 'independent_constitutive_mass_defect',
                    'maximum_numerical_pressure_work', 'time_integrated_numerical_pressure_work']:
            errors[key] = float(np.max(abs(np.asarray(current[key])-np.asarray(old[key]))))
            np.testing.assert_allclose(current[key], old[key], rtol=2e-11, atol=3e-14)
        for key in ['global_phase_mass_defects', 'maximum_element_phase_mass_rate_defects']:
            errors[key] = max(abs(current[key][f]-old[key][f]) for f in old[key])
            for f in old[key]:
                np.testing.assert_allclose(current[key][f], old[key][f], rtol=2e-8, atol=3e-13)
        for key in ['input_sha256', 'library_sha256', 'execution_exit_code']:
            assert current[key] == old[key]
        bindings[str(path)] = digest(path)
        bindings[str(evidence/(name+'.json'))] = current['execution_receipt_sha256']
        bindings['build/reference-model/'+name+'.e'] = current['exodus_sha256']
        records.append(dict(case=name, differences_from_completed_scalar_audit=errors, batched_result=current))
        print(name, 'passed', flush=True)
    result = dict(scope='360 distinct-state constituent root comparisons against independent scalar Brent solves, plus five full saved-data scalar ledger regressions; original scalar verifier unchanged',
        primitive_cases=primitive, ledger_cases=records, source_sha256=bindings,
        implementation_sha256={str(Path(__file__)):digest(__file__),
        'validation/reference_model/verify_finite_well_transport_batched.py':digest('validation/reference_model/verify_finite_well_transport_batched.py'),
        'validation/reference_model/verify_finite_well_transport.py':digest('validation/reference_model/verify_finite_well_transport.py'),
        'validation/reference_model/model.py':digest('validation/reference_model/model.py')})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
