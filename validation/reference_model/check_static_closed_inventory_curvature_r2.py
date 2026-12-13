"""Compare one selected static direction at fixed pressure and fixed inventory.

The latter eliminates one uniform water pressure, not spatial fluid degrees
of freedom. Neither path is an equilibrium or a propagating-flow validation.
"""
from pathlib import Path
import copy
import json
import os
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
from scipy.optimize import brentq
from scipy.special import lambertw

sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from model import Data
from circular_kgd_fields import basis
from batched_pressure_potential import evaluate as drained_energy
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {4})
    os.nice(10)
    E = Path('validation/evidence/reference-model')
    output = E / 'moving-water-static-closed-inventory-curvature-r2.json'
    assert not output.exists()
    source = E / 'moving-water-static-coupled-sweep-curvature-r2.json'
    previous = checked(source)
    assert previous['diagnostic_completed'] and previous['sampled_energy_domains_valid']
    paths = [Path(__file__), source,
             Path('validation/reference_model/wilson_landis/batched_pressure_potential.py'),
             Path('validation/reference_model/wilson_landis/circular_kgd_fields.py')]
    fields, runs = [], []
    for case in previous['cases']:
        receipt = E / (case + '.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        p = run['parameters']
        assert p['stage'] == 'static_partial_block_initializer'
        assert p['quadrature_order'] == previous['quadrature_order'] == 'SEVENTH'
        path = Path('build/reference-model') / (case + '.e')
        assert sha(path) == run['bindings'][str(path)]
        with Dataset(path) as f:
            points = np.column_stack([f['coordx'][:], f['coordy'][:]])
            conn = np.asarray(f['connect1'][:], int) - 1
            names = list(chartostring(f['name_nod_var'][:]))
            values = {n: np.asarray(f['vals_nod_var' + str(names.index(n) + 1)][-1])
                      for n in ['ux', 'uy', 'd', 'pw', 'sg']}
        assert np.max(abs(values['pw'])) == np.max(abs(values['sg'])) == 0
        if fields:
            np.testing.assert_array_equal(points, fields[0][0])
            np.testing.assert_array_equal(conn, fields[0][1])
        fields.append((points, conn, values))
        runs.append(run)
        paths += [receipt, path]
    p = runs[0]['parameters']
    assert p['material'] == runs[1]['parameters']['material']
    m = p['material']
    phi, K, Ks, beta = [m[k] for k in ['reference_solid_fraction', 'K', 'K_s', 'beta_s']]
    Kw = m['water_bulk']
    assert Kw > 0 and beta == 1 / Ks
    assert m['capillary_offset'] == m['capillary_curvature'] == 0
    data = Data(G=np.array([m['G'], 0.]), K=np.array([K, 0.]),
        Ks=np.array([Ks, 1.]), phi0=np.array([phi, 0.]),
        rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        fluid_bulk=np.zeros(2), Gc=np.zeros(2), ell=np.array([m['length'], 1.]),
        shape=np.array([m['degradation_shape'], 1.01]),
        capillary_offset=0., capillary_curvature=0.)
    points, conn, av = fields[0]
    bv = fields[1][2]
    u = np.column_stack([av['ux'], av['uy']])
    du = np.column_stack([bv['ux'], bv['uy']]) - u
    d, dd = av['d'], bv['d'] - av['d']
    a, c0 = K / Ks, (phi - K / Ks) / Ks
    q, w = np.polynomial.legendre.leggauss(4)
    states = {}
    amplitudes = [0., .4, .45, .49, .5, .51, .55, .6, 1.]
    for alpha in amplitudes:
        rows = []
        for xi, wx in zip(q, w):
            for eta, wy in zip(q, w):
                N, G, P, B = [v[0] for v in basis(xi, eta)]
                jac = np.einsum('eni,nj->eij', points[conn], G)
                inverse = np.linalg.inv(jac)
                Gx, Bx = G @ inverse, B @ inverse
                dv = wx * wy * np.linalg.det(jac)
                F = np.broadcast_to(np.eye(3), (len(conn), 3, 3)).copy()
                F[:, :2, :2] += np.einsum('eni,enj->eij', (u + alpha * du)[conn], Gx)
                dF = np.zeros_like(F)
                dF[:, :2, :2] = np.einsum('eni,enj->eij', du[conn], Gx)
                damage, delta = (d + alpha * dd)[conn[:, :4]] @ P, dd[conn[:, :4]] @ P
                gradient, delta_g = np.zeros((len(conn), 3)), np.zeros((len(conn), 3))
                gradient[:, :2] = np.einsum('en,enj->ej', (d + alpha * dd)[conn[:, :4]], Bx)
                delta_g[:, :2] = np.einsum('en,enj->ej', dd[conn[:, :4]], Bx)
                inverse_F = np.linalg.inv(F)
                z = np.einsum('eji,ej->ei', inverse_F, gradient)
                dz = np.einsum('eji,ej->ei', inverse_F,
                    delta_g - np.einsum('eji,ej->ei', dF, z))
                J = np.linalg.det(F)
                J_a = J * np.einsum('eji,eij->e', inverse_F, dF)
                chi = damage * damage * (3 - 2 * damage)
                chi_a = 6 * damage * (1 - damage) * delta
                C, x = c0 * (1 - chi) + phi * beta * chi, a * (1 - chi)
                h = m['toughness'] / 2 * (damage**2 / m['length'] + m['length'] * np.sum(z*z, axis=1))
                h_a = m['toughness'] * (damage*delta/m['length'] + m['length']*np.sum(z*dz, axis=1))
                r0 = np.exp(x * np.log(J) / phi)
                elastic = drained_energy(F, damage, np.zeros_like(gradient), np.zeros(len(conn)), data)['energy']
                rows.append(dict(dv=dv, J=J, J_a=J_a, C=C, x=x, h=h, h_a=h_a,
                    C_a=(phi*beta-c0)*chi_a, x_a=-a*chi_a, r0=r0, elastic=elastic))
        states[alpha] = rows
        print('prepared amplitude', alpha, flush=True)

    def evaluate(alpha, pressure):
        inventory = storage = inventory_a = total_energy = 0.
        for s in states[alpha]:
            load = pressure + s['h']
            argument = s['C'] * load * s['r0'] / phi
            assert np.all(argument > -1 / np.e)
            W = lambertw(argument)
            assert np.max(abs(W.imag)) < 1e-12
            r = s['r0'] * np.divide(W.real, argument, out=np.ones_like(argument), where=argument != 0)
            tangent = phi / r + s['C'] * load
            volume = s['J'] - phi * r
            ratio = 1 + pressure / Kw
            assert np.all(volume > 0) and np.all(tangent > 0) and ratio > 0
            r_p = -s['C'] * r / tangent
            r_a = (s['x_a']*np.log(s['J']) + s['x']*s['J_a']/s['J']
                   - s['C_a']*load*r - s['C']*s['h_a']*r) / tangent
            inventory += s['dv'] @ (volume * ratio)
            storage += s['dv'] @ (-phi * r_p * ratio + volume / Kw)
            inventory_a += s['dv'] @ ((s['J_a'] - phi * r_a) * ratio)
            fluid_energy = volume * Kw * ((1 + pressure/Kw) * np.log1p(pressure/Kw) - pressure/Kw)
            total_energy += s['dv'] @ (s['elastic'] + .5*s['C']*load**2*r**2 + phi*r*s['h'] + fluid_energy)
        return dict(inventory=float(inventory), storage=float(storage),
                    inventory_a=float(inventory_a), energy=float(total_energy))

    midpoint = evaluate(.5, 0.)
    assert midpoint['storage'] > 0
    target = midpoint['inventory']
    controls = []
    for h in [.01, .001]:
        derivative = (evaluate(.5, h)['inventory'] - evaluate(.5, -h)['inventory']) / (2*h)
        relative = abs(derivative / midpoint['storage'] - 1)
        assert relative < 1e-6
        controls.append(dict(pressure_step=h, numerical_storage=derivative, relative_error=relative))
    closed, fixed = {}, {}
    for alpha in amplitudes:
        fixed[alpha] = evaluate(alpha, 0.)
        pressure = 0. if alpha == .5 else brentq(
            lambda pressure: evaluate(alpha, pressure)['inventory'] - target, -.1, .1, xtol=1e-13)
        closed[alpha] = dict(pressure=pressure, **evaluate(alpha, pressure))
        assert abs(closed[alpha]['inventory'] - target) < 1e-12
    endpoint_errors = [abs(fixed[alpha]['energy'] / float(runs[i]['history'][-1]['energy']) - 1)
                       for i, alpha in enumerate([0., 1.])]
    assert max(endpoint_errors) < 1e-10
    correction = midpoint['inventory_a']**2 / midpoint['storage']
    curvatures = []
    for step in [.1, .05, .01]:
        left, right = round(.5-step, 2), round(.5+step, 2)
        fixed_curvature = (fixed[right]['energy'] - 2*fixed[.5]['energy'] + fixed[left]['energy']) / step**2
        closed_curvature = (closed[right]['energy'] - 2*closed[.5]['energy'] + closed[left]['energy']) / step**2
        numerical_inventory_a = (fixed[right]['inventory'] - fixed[left]['inventory']) / (2*step)
        print('curvature control', step, fixed_curvature, closed_curvature, correction, numerical_inventory_a, midpoint['inventory_a'], flush=True)
        assert abs(numerical_inventory_a / midpoint['inventory_a'] - 1) < 1e-5
        assert abs(closed_curvature - fixed_curvature - correction) < 1e-9
        curvatures.append(dict(step=step, fixed_pressure_energy_curvature=fixed_curvature,
            fixed_inventory_energy_curvature=closed_curvature,
            predicted_inventory_correction=correction,
            correction_absolute_error=abs(closed_curvature-fixed_curvature-correction),
            numerical_inventory_a=numerical_inventory_a))
    result = dict(scope=__doc__, diagnostic_completed=True, derivative_controls_passed=True,
        cases=previous['cases'], physical_beta_s=beta, water_bulk=Kw,
        ensemble='One uniform pressure chosen to preserve total water mass; not local mass constraints',
        mass_normalization='Water mass divided by reference intrinsic water density',
        midpoint=midpoint, storage_difference_controls=controls,
        endpoint_compiled_energy_relative_errors=endpoint_errors,
        fixed_pressure_samples=fixed, fixed_inventory_samples=closed,
        midpoint_curvatures=curvatures, predicted_positive_curvature_correction=correction,
        selected_direction_remains_negative_at_fixed_inventory=all(r['fixed_inventory_energy_curvature'] < 0 for r in curvatures),
        full_Hessian_certified=False, closed_mass_flow_stability_verified=False,
        physical_initialization_qualified=False, physical_acceptance_changed=False,
        bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, json.dumps(curvatures), flush=True)


if __name__ == '__main__':
    main()
