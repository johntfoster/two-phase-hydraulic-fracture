"""Measure fixed-pressure energy curvature in two feasible saved-path directions.

A resolved negative direction witnesses local instability. Positive curvature
in this subspace does not certify full constrained stability or locate onset.
"""
from pathlib import Path
import argparse
import csv
import json
import numpy as np
from circular_fixed_crack import sha
from circular_mesh import shape
from rectangular_circular_mesh import quarter_disk
from verify_prepared_pressure_history import fields
from verify_exterior_loaded_reference import stiffness
from model import evaluate
from pressure_case_data import constitutive_data
from pressure_run_record import read_run


def differences(values, step):
    """First and second differences for independent displacement/damage directions."""
    f = values
    gradient = np.array([(f[1, 0]-f[-1, 0]), (f[0, 1]-f[0, -1])])/(2*step)
    diagonal = np.array([f[1, 0]-2*f[0, 0]+f[-1, 0], f[0, 1]-2*f[0, 0]+f[0, -1]])/step**2
    mixed = (f[1, 1]-f[1, -1]-f[-1, 1]+f[-1, -1])/(4*step**2)
    return gradient, np.array([[diagonal[0], mixed], [mixed, diagonal[1]]])


def analytic_controls():
    records = []
    for coupling in [.25, 1.5]:
        matrix = np.array([[2e-8, coupling*np.sqrt(2e-8*3e-13)],
                           [coupling*np.sqrt(2e-8*3e-13), 3e-13]])
        exact_gradient = np.array([3e-12, -2e-16])
        normalization = np.diag(1/np.sqrt(np.diag(matrix)))
        for step in [.5, .25, .125]:
            values = {}
            for first in [-1, 0, 1]:
                for second in [-1, 0, 1]:
                    v = step*np.array([first, second])
                    values[first, second] = 2e-6+exact_gradient@v+.5*v@matrix@v
            gradient, hessian = differences(values, step)
            error = float(np.max(abs(normalization@(hessian-matrix)@normalization)))
            assert error < 2e-6 and np.max(abs(gradient-exact_gradient)) < 1e-20
            eigenvalues = np.linalg.eigvalsh(normalization@hessian@normalization)
            assert (eigenvalues[0] < 0) == (coupling > 1)
            records.append(dict(coupling=coupling, step=step, normalized_error=error))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--phase-audit', required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--difference-scale', type=float, default=1.)
    parser.add_argument('--allow-failed-prefix', action='store_true')
    args = parser.parse_args()
    assert np.isfinite(args.difference_scale) and 0 < args.difference_scale <= 1
    controls = analytic_controls()
    root = Path('validation/evidence/reference-model')
    source, audit_path = [root/(name+'.json') for name in [args.case, args.phase_audit]]
    run, context = read_run(source, args.case, args.allow_failed_prefix)
    audit = json.loads(audit_path.read_text())
    assert audit['passed'] and audit['case'] == args.case
    for receipt in [run, audit]:
        assert all(sha(path) == value for path, value in receipt['bindings'].items())
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    out = root/(args.name+'.json')
    assert not runtime.exists() and not out.exists(); runtime.mkdir(parents=True)
    p = run['parameters']; a, h, radius, modes = [p[key] for key in ['half_length', 'spacing', 'radius', 'modes']]
    mesh = runtime/'disk.msh'
    points, cells, boundary = quarter_disk(mesh, a+4., 4., radius, round((a+4)/h), round(4/h), 24)
    assert sha(mesh) == next(value for path, value in run['bindings'].items() if path.endswith('/disk.msh'))
    base = Path('build/reference-model/wilson-landis')/args.case
    times, nod = fields(base.with_suffix('.e'), points)
    with base.with_suffix('.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(times) == len(rows) and len(times) > 1
    u = np.stack([nod['ux'][-1], nod['uy'][-1]], axis=-1)
    du = u-np.stack([nod['ux'][-2], nod['uy'][-2]], axis=-1)
    damage, old = nod['d'][-1], nod['d'][-2]
    vertices = np.unique(cells[:, :4])
    free = (damage-old > audit['active_history_tolerance']) & (damage < 1-1e-8)
    seed = (abs(points[:, 1]) < 1e-10) & (points[:, 0] <= a+1e-10)
    free[seed] = False
    dd = np.where(free, damage-old, 0.)
    active = vertices[dd[vertices] > 0]
    assert len(active) and np.linalg.norm(du) > 0
    assert np.max(abs(du[abs(points[:, 0]) < 1e-10, 0])) < 1e-12
    assert np.max(abs(du[abs(points[:, 1]) < 1e-10, 1])) < 1e-12
    maximum_step = min(.5, .4*float(np.min((1-damage[active])/dd[active])))*args.difference_scale
    assert maximum_step > 1e-4, maximum_step
    assert np.min(damage[vertices]-maximum_step*dd[vertices]-old[vertices]) >= -1e-12
    assert np.max(damage[vertices]+maximum_step*dd[vertices]) <= 1+1e-12
    for corner in [-maximum_step, maximum_step]:
        assert np.max(abs((damage+corner*dd)[seed]-damage[seed])) == 0
    coefficient = run['reference_coefficients']
    D, L = stiffness(coefficient['G'], coefficient['K'], radius, modes)
    c = np.array([float(rows[-1]['modal_'+str(i)]) for i in range(1+2*modes)])
    old_c = np.array([float(rows[-2]['modal_'+str(i)]) for i in range(1+2*modes)])
    q, weights = np.polynomial.legendre.leggauss(5)
    moment = np.zeros(len(c))
    for tag, ids1 in boundary:
        if tag != 4:
            continue
        ids = np.array(ids1)-1; xy = points[ids]
        for z, weight in zip(q, weights):
            N = np.array([z*(z-1)/2, z*(z+1)/2, 1-z*z])
            tangent = np.array([z-.5, z+.5, -2*z])@xy
            position = N@xy; r = np.linalg.norm(position)
            er = position/r; et = np.array([-er[1], er[0]])
            theta = np.arctan2(position[1], position[0])
            H = np.zeros((2, len(c))); H[:, 0] = er
            for k in range(modes):
                n = 2*(k+1)
                H[:, 1+2*k] = er*np.cos(n*theta)
                H[:, 2+2*k] = et*np.sin(n*theta)
            measure = weight*radius*np.linalg.det(np.array([position, tangent]))/(r*r)
            moment += measure*H.T@(N@du[ids])
    dc = moment/L
    exterior_hessian = float(dc@(L*(D@dc)))
    exterior_gradient = float(dc@(L*(D@c)))
    wrong_exterior_hessian = float((c-old_c)@(L*(D@(c-old_c))))
    constitutive = constitutive_data(run); pressure = p['pressure_rate']*(times[-1]-1)
    steps = maximum_step*np.array([1., .5, .25])
    gradients, hessians = np.zeros((3, 2)), np.zeros((3, 2, 2))
    stencil = [(i, j) for i in [-1, 0, 1] for j in [-1, 0, 1]]
    minimum_J = minimum_pore = float('inf')
    for ids in cells:
        xy = points[ids]
        for i, xi in enumerate(q):
            for j, eta in enumerate(q):
                _, dN = shape(xi, eta); jac = xy.T@dN; inverse = np.linalg.inv(jac)
                F = np.eye(3); F[:2, :2] += u[ids].T@dN@inverse
                dF = np.zeros((3, 3)); dF[:2, :2] = du[ids].T@dN@inverse
                P = np.array([(1-xi)*(1-eta), (1+xi)*(1-eta), (1+xi)*(1+eta), (1-xi)*(1+eta)])/4
                dP = np.array([[-(1-eta), -(1-xi)], [1-eta, -(1+xi)], [1+eta, 1+xi], [-(1+eta), 1-xi]])/4
                value, change = float(P@damage[ids[:4]]), float(P@dd[ids[:4]])
                grad = np.zeros(3); grad[:2] = damage[ids[:4]]@dP@inverse
                dgrad = np.zeros(3); dgrad[:2] = dd[ids[:4]]@dP@inverse
                weight = weights[i]*weights[j]*np.linalg.det(jac)
                for k, step in enumerate(steps):
                    values = {}
                    for first, second in stencil:
                        modified = F+step*first*dF
                        state = evaluate(modified, value+step*second*change, grad+step*second*dgrad, pressure, 0., constitutive)
                        minimum_J = min(minimum_J, float(np.linalg.det(modified)))
                        minimum_pore = min(minimum_pore, float(sum(state['fractions'])))
                        values[first, second] = state['potential']
                    gradient, hessian = differences(values, step)
                    gradients[k] += weight*gradient; hessians[k] += weight*hessian
    hessians[:, 0, 0] += exterior_hessian
    gradients[:, 0] += exterior_gradient
    diagonal_scale = np.maximum(abs(np.diag(hessians[-1])), 1e-30)
    normalization = np.diag(1/np.sqrt(diagonal_scale))
    normalized = np.array([normalization@matrix@normalization for matrix in hessians])
    spread = float(np.max(abs(normalized[-1]-normalized[-2])))
    relative_spread = spread/max(float(np.max(abs(normalized[-1]))), 1e-25)
    extrapolated_gradient = (4*gradients[-1]-gradients[-2])/3
    first_variation = float(np.max(abs(extrapolated_gradient)/diagonal_scale))
    assert minimum_J > 0 and minimum_pore > 0
    assert relative_spread < 1e-3, (relative_spread, hessians.tolist())
    assert first_variation < 1e-5, (first_variation, gradients.tolist())
    eigenvalues, eigenvectors = np.linalg.eigh(normalized[-1])
    negative = bool(eigenvalues[0] < -max(10*spread, 1e-8))
    paths = [Path(__file__), source, audit_path, mesh, base.with_suffix('.e'), base.with_suffix('.csv')]
    paths += [Path(__file__).with_name(name) for name in ['circular_fixed_crack.py', 'circular_mesh.py', 'rectangular_circular_mesh.py', 'verify_prepared_pressure_history.py', 'verify_exterior_loaded_reference.py']]
    paths += [Path(__file__).parents[1]/'model.py']
    paths += [Path(__file__).with_name('pressure_run_record.py')]
    paths += [Path(__file__).with_name('pressure_case_data.py')]
    out.write_text(json.dumps(dict(scope=__doc__, case=args.case, passed=True,execution=context, pressure=float(pressure),
        analytic_quadratic_controls=controls, difference_scale=args.difference_scale,
        phase_audit=args.phase_audit, steps=steps.tolist(), directional_gradients=gradients.tolist(),
        directional_hessians=hessians.tolist(), diagonal_congruence_normalization=normalization.tolist(),
        normalized_directional_hessians=normalized.tolist(), normalized_eigenvalues=eigenvalues.tolist(),
        smallest_eigenvector_in_original_basis=(normalization@eigenvectors[:, 0]).tolist(),
        relative_step_refinement_change=relative_spread, relative_first_variation=first_variation,
        minimum_sampled_perturbed_J=minimum_J, minimum_sampled_perturbed_pore=minimum_pore,
        exterior_fixed_pressure_curvature=exterior_hessian,
        exterior_using_uncorrected_pressure_step=wrong_exterior_hessian,
        free_damage_direction_nodes=len(active), negative_curvature_witness=negative,
        full_stability_certified=False, propagation_threshold_established=False,
        limitations=['Two saved-path directions, with damage variations restricted to free nodes.',
                     'Eigenvalue magnitudes depend on direction scaling; their signs are the relevant quantity.',
                     'Finite differences sampled at volume quadrature; spectral switches require directional interpretation.',
                     'A negative witness is limited by the reported equilibrium and finite-difference tolerances.'],
        bindings={str(path): sha(path) for path in paths}), indent=2)+'\n')
    print(out, eigenvalues.tolist(), negative, flush=True)


if __name__ == '__main__':
    main()
