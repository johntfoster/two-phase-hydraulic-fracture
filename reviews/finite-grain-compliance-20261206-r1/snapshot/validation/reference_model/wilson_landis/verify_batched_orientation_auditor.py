"""Regress batched orientation work/flux reconstruction against scalar receipts."""
from pathlib import Path
import argparse
import json
import time
import numpy as np
from verify_orientation_batched import audit, basis, digest, shapes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--evidence-name', default='batched-orientation-auditor-regression-r1')
    args = parser.parse_args()
    folder = Path('validation/evidence/reference-model')
    output = folder/(args.evidence_name+'.json')
    assert not output.exists()
    rng = np.random.default_rng(21571)
    points = np.vstack([rng.uniform(-1,1,(128,2)),[[-1,-1],[1,-1],[1,1],[-1,1],[0,0]]])
    N,G,L = basis(points[:,0],points[:,1])
    basis_defect = max(float(np.max(abs(a-b))) for i,(x,y) in enumerate(points)
                       for a,b in zip([N[i],G[i],L[i]],shapes(x,y,2.)[:3]))
    assert basis_defect < 1e-15
    cases = ['orientation-p1q0-a0p00128-repeat96-width4',
             'orientation-p2q1-a0p08192-repeat48-width4',
             'orientation-p1q1-a0p08192-repeat68-width4',
             'orientation-p1q1-a0p01-repeat68-width4-gamma1',
             'orientation-p2q1-a0p01-repeat48-width4-gamma64',
             'orientation-printed-p1q0-a0p01024-repeat96-width4',
             'orientation-printed-p2q1-a0p01024-repeat48-width4',
             'orientation-printed-p1q1-a0p01024-repeat68-width4',
             'orientation-localization-v2-p1q0-node-centered',
             'orientation-localization-v2-p2q1-node-centered',
             'orientation-flow-relaxed-printed-p2q1-a0p01024-repeat48-width4',
             'orientation-flow-relaxed-printed-p1q1-a0p01024-repeat68-width4']
    records,bindings = [], {}
    physical = ['mean_reference_flow','shear_dissipation','compiled_heating_integral_reference_measure',
                'independently_reconstructed_heating_integral_reference_measure','drag_dissipation',
                'numerical_pressure_work','reservoir_input_work']
    for case in cases:
        path = folder/(case+'-mass-work.json')
        scalar = json.loads(path.read_text())
        assert scalar['receipt_sha256'] == digest(folder/(case+'.json'))
        assert scalar['exodus_sha256'] == digest(Path('build/reference-model/wilson-landis/orientation')/(case+'.e'))
        start = time.monotonic(); result = audit(case); elapsed = time.monotonic()-start
        relative = {key:abs(result[key]-scalar[key])/max(abs(scalar[key]),1e-300) for key in physical}
        assert max(relative.values()) < 2e-10, (case,relative)
        work_difference = abs(result['energy_balance_defect']-scalar['energy_balance_defect'])
        cell_difference = abs(result['maximum_cell_mass_rate_defect']-scalar['maximum_cell_mass_rate_defect'])
        assert work_difference < 2e-10*abs(scalar['reservoir_input_work'])
        assert cell_difference < 2e-10*abs(scalar['mean_reference_flow'])
        assert abs(result['relative_energy_balance_defect']-scalar['relative_energy_balance_defect'])<2e-10
        assert result['displacement_transfer_defect'] == scalar.get('displacement_transfer_defect')
        records.append(dict(case=case,batched_seconds=elapsed,relative_physical_differences=relative,
                            absolute_work_defect_difference=work_difference,absolute_cell_defect_difference=cell_difference,
                            result=result))
        bindings[str(path)] = digest(path)
        bindings[str(folder/(case+'.json'))] = digest(folder/(case+'.json'))
        print(case, elapsed, max(relative.values()), flush=True)
    files = [Path(__file__),Path(__file__).with_name('verify_orientation_batched.py'),
             Path(__file__).with_name('verify_orientation.py'),Path(__file__).parents[1]/'verify_fracture_transport.py']
    bindings.update({str(p):digest(p) for p in files})
    with output.open('x') as stream:
        stream.write(json.dumps(dict(scope='Array implementation regression against twelve bound complete scalar work/flux audits, both stress trace conventions, three angles, small/large openings, penalty variations, node-centered and relaxed displacement fields; physical acceptance tolerances unchanged',
            basis_points=len(points),maximum_basis_defect=basis_defect,records=records,bindings=bindings),indent=2)+'\n')


if __name__ == '__main__':
    main()
