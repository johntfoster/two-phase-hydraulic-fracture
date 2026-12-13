"""Qualify the finite-compliance field reader against scalar bracketed roots.

Check its envelope work and fraction gradients by differences of the independent
unrelaxed scalar potential and scalar fractions. No compiled derivatives enter.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json

import numpy as np
from damaged_grain_reference import evaluate
from damaged_grain_field_reference import mineral, directional, fractions_and_gradient
from generate_one_solid_probe import reference_data


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--name', required=True); a = p.parse_args()
    out = Path('validation/evidence/reference-model')/(a.name+'.json'); assert not out.exists()
    data = reference_data(); rng = np.random.default_rng(20261205); records = []
    mechanical = copy.deepcopy(data); mechanical.fluid_bulk[:] = 0.
    mechanical.capillary_offset = mechanical.capillary_curvature = 0.
    for beta in [0., 1/data.Ks[0]]:
        for d in [0., .35, .8, 1.]:
            for pw in [-.1, .3]:
                F = np.diag([1.03, .99, 1.02])+rng.normal(0, .001, (3, 3))
                q = rng.normal(0, .02, 3); S = .25
                if d in [0., 1.]: q[:] = 0.
                pE = pw-data.capillary_offset+data.capillary_curvature*S*S/2
                exact = evaluate(F, d, q, pw, S, data, beta)
                state = mineral(F, d, q, pE, data, beta)
                root_error = float(abs(exact['r']-state['r']))
                dF = rng.normal(0, .02, (3, 3)); dd = .03 if d not in [0., 1.] else 0.
                dq = rng.normal(0, .01, 3)
                work = float(directional(F, d, q, pE, mechanical, dF, dd, dq, beta))
                differences = []
                for h in [1e-4, 1e-5, 1e-6]:
                    # Fix the stationary mineral state while differencing the
                    # unrelaxed potential, independently of the envelope formula.
                    plus = evaluate(F+h*dF, d+h*dd, q+h*dq, pE, 0., mechanical, beta, fixed_r=exact['r'])['potential']
                    minus = evaluate(F-h*dF, d-h*dd, q-h*dq, pE, 0., mechanical, beta, fixed_r=exact['r'])['potential']
                    differences.append(float(abs(work-(plus-minus)/(2*h))/max(1., abs(work))))
                Fgrad = rng.normal(0, .01, (3, 3, 3)); hessian = rng.normal(0, .01, (3, 3))
                hessian = (hessian+hessian.T)/2
                pg = rng.normal(0, .02, 3); sg = rng.normal(0, .01, 3)
                field = fractions_and_gradient(F, d, q, pw, S, Fgrad, hessian, pg, sg, data, beta)
                gradient_error = 0.
                for axis in range(3):
                    h = 1e-5
                    plus = evaluate(F+h*Fgrad[:, :, axis], d+h*q[axis], q+h*hessian[:, axis], pw+h*pg[axis], S+h*sg[axis], data, beta)['fractions']
                    minus = evaluate(F-h*Fgrad[:, :, axis], d-h*q[axis], q-h*hessian[:, axis], pw-h*pg[axis], S-h*sg[axis], data, beta)['fractions']
                    gradient_error = max(gradient_error, float(np.max(abs(field['reference_fraction_gradient'][:, axis]-(plus-minus)/(2*h)))))
                passed = root_error < 1e-12 and max(differences) < 2e-6 and gradient_error < 2e-6
                records.append(dict(beta_s=float(beta), damage=d, pressure=pw, root_error=root_error,
                                    directional_scaled_errors=differences, fraction_gradient_max_error=gradient_error, passed=passed))
    # Exercise the vectorized path used by the mechanical audit as well.
    Fs = np.stack([np.diag([1.01, .99, 1.02]), np.diag([1.02, 1.03, .98])])
    ds = np.array([.35, .8]); qs = np.array([[.01, -.02, 0.], [.02, .01, 0.]])
    ps = np.array([.2, -.1]); dFs = np.ones_like(Fs)*.01; dds = np.array([.01, -.02]); dqs = qs*.1
    vector_error = 0.
    for beta in [0., 1/data.Ks[0]]:
        batch = directional(Fs, ds, qs, ps, mechanical, dFs, dds, dqs, beta)
        singles = np.array([directional(Fs[i], ds[i], qs[i], ps[i], mechanical, dFs[i], dds[i], dqs[i], beta) for i in range(2)])
        vector_error = max(vector_error, float(np.max(abs(batch-singles))))
    paths = [Path(__file__), Path(__file__).with_name('damaged_grain_field_reference.py'),
             Path(__file__).with_name('damaged_grain_reference.py'), Path(__file__).with_name('model.py'),
             Path(__file__).parent/'wilson_landis/pressure_potential_direction.py',
             Path(__file__).parent/'wilson_landis/batched_pressure_potential.py']
    passed = all(r['passed'] for r in records) and vector_error < 1e-13
    out.write_text(json.dumps(dict(scope=__doc__, passed=passed, seed=20261205, records=records,
                                   vector_scalar_maximum_error=vector_error,
                                   bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(out, passed); assert passed


if __name__ == '__main__':
    main()
