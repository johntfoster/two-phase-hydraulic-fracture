"""Qualify assembled virtual work against scalar-energy finite differences."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import stable_gradient_circular_assembly as audit
from model import Data, evaluate
from circular_kgd_fields import basis
from integration_rule import rule


def potential(points, u, d, pressure, data, q, w):
    value = 0.
    for xi, wx in zip(q, w):
        for eta, wy in zip(q, w):
            _, G, P, B = [v[0] for v in basis(xi, eta)]
            jac = points.T@G
            inverse = np.linalg.inv(jac)
            F = np.eye(3)
            F[:2, :2] += u.T@G@inverse
            gradient = np.r_[d[:4]@B@inverse, 0.]
            state = evaluate(F, float(d[:4]@P), gradient, float(pressure[:4]@P), 0., data)
            value += wx*wy*np.linalg.det(jac)*state['potential']
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    out = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not out.exists()
    rng = np.random.default_rng(20261207)
    points = np.array([[0, 0], [2, 0], [2, 1], [0, 1], [1, 0],
                       [2, .5], [1, 1], [0, .5], [1, .5]], float)
    rotation = np.array([[np.cos(.3), -np.sin(.3)], [np.sin(.3), np.cos(.3)]])
    points = points@rotation.T+[2., -3.]
    conn = np.arange(9)[None]
    data = Data(G=np.array([.375, 0.]), K=np.array([.625, 0.]),
                Ks=np.array([.625/.99, 1.]), phi0=np.array([.999, 0.]),
                Gc=np.array([1e-4/.999, 0.]), ell=np.full(2, 2.),
                shape=np.full(2, 1.01), fluid_bulk=np.zeros(2),
                capillary_offset=0., capillary_curvature=0.)
    records = []
    for geometry in ['affine', 'curved']:
        X = points.copy()
        if geometry == 'curved':
            X[8] += [.013, -.007]
            X[4] += [-.004, .009]
        u = X@np.array([[.018, .003], [.002, .011]]).T
        u += rng.normal(size=(9, 2))*1e-4
        d = .3+.01*(X[:, 0]-X[:, 0].mean())
        pressure = .003+.0001*(X[:, 1]-X[:, 1].mean())
        du, dd = rng.normal(size=(9, 2))*.1, rng.normal(size=9)*.1
        for order, kind in [('FIFTH', 'GAUSS'), ('ELEVENTH', 'GAUSS_LOBATTO')]:
            q, w = rule(order, kind)
            Ru, local, gradient = audit.assemble(X[None], conn, 9, u, d, pressure, data, q, w)
            work = float(np.sum(Ru*du)+np.dot(local+gradient, dd))
            errors = []
            for h in [1e-4, 1e-5, 1e-6]:
                difference = (potential(X, u+h*du, d+h*dd, pressure, data, q, w)
                              -potential(X, u-h*du, d-h*dd, pressure, data, q, w))/(2*h)
                errors.append(abs(difference-work)/max(1., abs(work)))
            assert max(errors) < 2e-6
            records.append(dict(geometry=geometry, order=order, kind=kind,
                                work=work, scalar_difference_errors=errors))
    residual = np.array([2., -3., 4., -5., 7.])
    damage = np.array([.2, .2, 1., 1., .5])
    lower = np.array([.2, .2, .3, .3, .1])
    projected = audit.inactive(residual, damage, lower, np.zeros(5, bool))
    np.testing.assert_array_equal(projected, [0., -3., 4., 0., 7.])
    fixed = np.array([False, True, False, False, False])
    assert audit.inactive(residual, damage, lower, fixed)[1] == 0
    assert max(0., np.max(np.array([.3])-np.array([.2]))) > 32*np.finfo(float).eps
    paths = [Path(__file__), Path(audit.__file__), Path(__file__).parents[1]/'model.py',
             Path(__file__).parents[1]/'damaged_grain_field_reference.py',
             Path(__file__).parents[1]/'integration_rule.py',
             Path(__file__).with_name('circular_kgd_fields.py'),
             Path(__file__).with_name('pressure_potential_direction.py'),
             Path(__file__).with_name('batched_pressure_potential.py'),
             Path(__file__).with_name('stable_gradient_pressure_potential.py'),
             Path(__file__).with_name('audit_explicit_pressurized_equilibrium.py')]
    out.write_text(json.dumps(dict(passed=True, scope=__doc__, records=records,
        scalar_difference_gate=2e-6, lower_upper_wrong_sign_and_fixed_controls_passed=True,
        bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(out, max(max(r['scalar_difference_errors']) for r in records), flush=True)


if __name__ == '__main__':
    main()
