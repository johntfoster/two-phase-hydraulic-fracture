"""Check the stress-free, drag-free full-damage momentum limit.

This analytical diagnostic concerns an ideal homogeneous tensile patch, not an
advancing diffuse tip or a constrained channel. At zero inertia/body force,
subtracting the fluid equation from aggregate momentum leaves the residual
-solid_fraction*grad(p). A positive remaining solid fraction therefore needs
an additional balancing force for a nonzero pressure gradient. Verify the
stress reduction using the independent finite-compliance energy derivative.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from model import Data
from damaged_grain_field_reference import mineral, directional


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    out = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not out.exists()
    data = Data(G=np.array([1.2, 0.]), K=np.array([3., 0.]), Ks=np.array([30., 1.]),
                phi0=np.array([.8, 0.]), Gc=np.array([1e-5, 0.]),
                ell=np.array([.1, 1.]), capillary_offset=0., capillary_curvature=0.)
    F = np.diag([1.001, 1.002, 1.003]); gradient = np.zeros(3)
    rows = []
    for beta in [0., 1/data.Ks[0]]:
        for pressure in [0., .01, .04]:
            s = mineral(F, np.asarray(1.), gradient, np.asarray(pressure), data, beta)
            piola = np.zeros((3, 3))
            for i in range(3):
                for j in range(3):
                    direction = np.zeros((3, 3)); direction[i, j] = 1
                    piola[i, j] = directional(F, np.asarray(1.), gradient,
                        np.asarray(pressure), data, direction, np.asarray(0.), gradient, beta)
            cauchy = piola@F.T/s['J']
            stress_error = float(np.max(abs(cauchy+pressure*np.eye(3))))
            phi_s = float(data.phi0[0]*s['r']/s['J']); phi_w = 1-phi_s
            gradp = np.array([.2, -.3, .1])
            # Satisfy fluid momentum locally by assigning its stress divergence.
            div_sigma = phi_w*gradp
            aggregate = -gradp+div_sigma
            expected = -phi_s*gradp
            rows.append(dict(beta_s=float(beta), pressure=pressure,
                solid_fraction=phi_s, water_fraction=phi_w,
                mineral_residual=float(s['residual']), full_damage_C=float(s['C']),
                strain_coefficient=float(s['x']), stress_error=stress_error,
                imposed_pressure_gradient=gradp.tolist(), fluid_residual=[0., 0., 0.],
                aggregate_residual=aggregate.tolist(),
                subtraction_error=float(np.max(abs(aggregate-expected))),
                passed=bool(0<phi_s<1 and stress_error<1e-12 and
                            abs(s['residual'])<1e-12 and np.max(abs(aggregate-expected))<1e-14)))
    paths = [Path(__file__), Path(__file__).with_name('damaged_grain_field_reference.py'),
             Path('moose_app/src/materials/ADReferenceDamageEnergy.C'),
             Path('moose_app/src/materials/ADFractureFluidBalance.C'),
             Path('moose_app/src/kernels/ADFractureMixtureMomentum.C'),
             Path('sections/constituent_extension.tex'), Path('sections/coupled_theory.tex'),
             Path('sections/crack_flow.tex')]
    result = dict(scope=__doc__, passed=all(r['passed'] for r in rows), records=rows,
        equation_labels=['eq:ct-damaged-grain-compliance','eq:ct-mineral-pressure-residual',
                         'eq:ct-total-momentum','eq:ct-flow-brinkman'],
        assumptions=['one water phase','uniform full damage and zero damage gradient',
                     'strictly tensile homogeneous deformation','zero phase inertia',
                     'zero body force','no imposed skeleton reaction','zero Darcy drag'],
        compiled_coupled_test=False, observed_solver_failure_cause_established=False,
        propagating_diffuse_crack_incompatibility_established=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n'); print(out,result['passed'])
    assert result['passed']


if __name__=='__main__':main()
