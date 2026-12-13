"""Measure coupled energy curvature between two static initializer sweeps.

Both displacement and damage vary along their actual saved change. The
states are not qualified equilibria. A selected fixed-pressure curvature
does not certify a full Hessian or the stability of closed-mass flow.
"""
from pathlib import Path
import json
import os
import re
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from model import Data
from circular_kgd_fields import basis
from damaged_grain_field_reference import directional
from verify_traction_free_preparation_equilibrium_r2 import energy, qualification
from verify_kgd_bracket_prefix import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    plan_path = E / 'moving-water-static-coupled-sweep-curvature-r2-plan.json'
    plan = checked(plan_path)
    os.sched_setaffinity(0, {plan['cpu']})
    os.nice(10)
    output = E / 'moving-water-static-coupled-sweep-curvature-r2.json'
    assert not output.exists()
    control = qualification()
    assert control['passed']
    fields, runs, orders, paths = [], [], [], [Path(__file__), plan_path,
        Path('validation/reference_model/verify_traction_free_preparation_equilibrium_r2.py'),
        Path('validation/reference_model/damaged_grain_field_reference.py')]
    for case in plan['cases']:
        receipt = E / (case + '.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        assert run['parameters']['stage'] == 'static_partial_block_initializer'
        deck = Path(run['command'][run['command'].index('-i') + 1])
        assert sha(deck) == run['input_sha256']
        orders.append(re.search(r'\[Quadrature\]\s+order = (\w+)', deck.read_text())[1])
        paths.append(deck)
        field = Path('build/reference-model') / (case + '.e')
        assert sha(field) == run['bindings'][str(field)]
        with Dataset(field) as f:
            points = np.column_stack([f['coordx'][:], f['coordy'][:]])
            conn = np.asarray(f['connect1'][:], int) - 1
            names = list(chartostring(f['name_nod_var'][:]))
            values = {name: np.asarray(f['vals_nod_var' + str(names.index(name) + 1)][-1])
                      for name in ['ux', 'uy', 'd', 'pw', 'sg']}
        assert np.max(abs(values['pw'])) == np.max(abs(values['sg'])) == 0
        if fields:
            np.testing.assert_array_equal(points, fields[0]['points'])
            np.testing.assert_array_equal(conn, fields[0]['conn'])
        fields.append(dict(points=points, conn=conn, values=values))
        runs.append(run)
        paths += [receipt, field]
    p = runs[0]['parameters']
    assert p['material'] == runs[1]['parameters']['material']
    assert p['beta_s'] == runs[1]['parameters']['beta_s']
    m = p['material']
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]),
        Ks=np.array([m['K_s'], 1.]), phi0=np.array([m['reference_solid_fraction'], 0.]),
        rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        fluid_bulk=np.array([m['gas_bulk'], m['water_bulk']]), Gc=np.array([m['toughness'], 0.]),
        ell=np.array([m['length'], 1.]), shape=np.array([m['degradation_shape'], 1.01]),
        capillary_offset=m['capillary_offset'], capillary_curvature=m['capillary_curvature'])
    assert data.capillary_offset == data.capillary_curvature == 0
    a, b = fields
    points, conn = a['points'], a['conn']
    u0 = np.column_stack([a['values']['ux'], a['values']['uy']])
    du = np.column_stack([b['values']['ux'], b['values']['uy']]) - u0
    d0 = a['values']['d']
    dd = b['values']['d'] - d0
    alphas = np.asarray(plan['amplitudes'])
    assert np.all((alphas >= 0) & (alphas <= 1))
    energies, slopes = np.zeros(len(alphas)), np.zeros(len(alphas))
    minimum_J = np.inf
    assert len(set(orders)) == 1
    quadrature_points = {'FIFTH': 3, 'SEVENTH': 4, 'NINTH': 5}[orders[0]]
    q, w = np.polynomial.legendre.leggauss(quadrature_points)
    for xi, wx in zip(q, w):
        for eta, wy in zip(q, w):
            N, G, P, B = [v[0] for v in basis(xi, eta)]
            jac = np.einsum('eni,nj->eij', points[conn], G)
            inverse = np.linalg.inv(jac)
            Gx, Bx = G @ inverse, B @ inverse
            dv = wx * wy * np.linalg.det(jac)
            F = np.broadcast_to(np.eye(3), (len(conn), 3, 3)).copy()
            F[:, :2, :2] += np.einsum('eni,enj->eij', u0[conn], Gx)
            dF = np.zeros_like(F)
            dF[:, :2, :2] = np.einsum('eni,enj->eij', du[conn], Gx)
            damage, ddamage = d0[conn[:, :4]] @ P, dd[conn[:, :4]] @ P
            gradient, dgradient = np.zeros((len(conn), 3)), np.zeros((len(conn), 3))
            gradient[:, :2] = np.einsum('en,enj->ej', d0[conn[:, :4]], Bx)
            dgradient[:, :2] = np.einsum('en,enj->ej', dd[conn[:, :4]], Bx)
            zero = np.zeros(len(conn))
            for i, alpha in enumerate(alphas):
                trial = F + alpha * dF
                trial_d, trial_g = damage + alpha * ddamage, gradient + alpha * dgradient
                minimum_J = min(minimum_J, float(np.min(np.linalg.det(trial))))
                energies[i] += dv @ energy(trial, trial_d, trial_g, zero, zero, data, p['beta_s'])
                slopes[i] += dv @ directional(trial, trial_d, trial_g, zero, data,
                    dF, ddamage, dgradient, p['beta_s'])
    endpoint_errors = [abs(energies[list(alphas).index(alpha)] / float(run['history'][-1]['energy']) - 1)
                       for alpha, run in zip([0., 1.], runs)]
    assert max(endpoint_errors) < 1e-10
    center = list(alphas).index(.5)
    curvatures = []
    for h in plan['difference_steps']:
        left = int(np.argmin(abs(alphas - (.5 - h))))
        right = int(np.argmin(abs(alphas - (.5 + h))))
        assert abs(alphas[left] - (.5 - h)) < 1e-15
        assert abs(alphas[right] - (.5 + h)) < 1e-15
        curvatures.append(dict(step=h,
            derivative_of_directional_force=float((slopes[right] - slopes[left]) / (2*h)),
            second_difference_of_energy=float((energies[right] - 2*energies[center] + energies[left]) / h**2),
            centered_energy_slope=float((energies[right] - energies[left]) / (2*h))))
    output.write_text(json.dumps(dict(scope=__doc__, diagnostic_completed=True,
        cases=plan['cases'], quadrature_order=orders[0], reference_energy_control=control, amplitudes=alphas.tolist(),
        energies=energies.tolist(), directional_derivatives=slopes.tolist(),
        midpoint_curvatures=curvatures, endpoint_compiled_energy_relative_errors=endpoint_errors,
        maximum_nodal_displacement_change=float(np.max(abs(du))),
        maximum_Q1_damage_change=float(np.max(abs(dd[np.unique(conn[:, :4])]))),
        minimum_sampled_J=minimum_J, sampled_energy_domains_valid=True,
        full_Hessian_certified=False, closed_mass_stability_verified=False,
        physical_acceptance_changed=False, physical_initialization_qualified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, curvatures, flush=True)


if __name__ == '__main__':
    main()
