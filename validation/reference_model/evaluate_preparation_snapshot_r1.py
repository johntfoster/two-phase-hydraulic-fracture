"""Evaluate independent physical rows on a saved or reconstructed static state.

A captured nonlinear iterate is diagnostic only. Preserve the original force,
damage and sampled-domain limits; no successful application exit or compiled
energy comparison is invented for that iterate.
"""
from pathlib import Path
import argparse
import json
import re
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from model import Data
from circular_kgd_fields import basis
from damaged_grain_field_reference import mineral, directional
from verify_traction_free_preparation_equilibrium_r2 import energy
from verify_kgd_bracket_prefix import checked, sha


def assemble(points, conn, u, d, material, beta):
    m = material
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]),
        Ks=np.array([m['K_s'], 1.]), phi0=np.array([m['reference_solid_fraction'], 0.]),
        rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        fluid_bulk=np.array([m['gas_bulk'], m['water_bulk']]),
        Gc=np.array([m['toughness'], 0.]), ell=np.array([m['length'], 1.]),
        shape=np.array([m['degradation_shape'], 1.01]),
        capillary_offset=m['capillary_offset'], capillary_curvature=m['capillary_curvature'])
    assert data.capillary_offset == data.capillary_curvature == 0
    X, U, D = points[conn], u[conn], d[conn[:, :4]]
    count = len(conn)
    Ru = np.zeros((len(points), 2))
    local, gradient_residual = np.zeros(len(points)), np.zeros(len(points))
    total_energy = 0.
    q, w = np.polynomial.legendre.leggauss(4)

    def state(xi, eta):
        N, G, P, B = [v[0] for v in basis(xi, eta)]
        jac = np.einsum('eni,nj->eij', X, G)
        det = np.linalg.det(jac)
        assert np.all(det > 0)
        inverse = np.linalg.inv(jac)
        Gx, Bx = G @ inverse, B @ inverse
        F = np.broadcast_to(np.eye(3), (count, 3, 3)).copy()
        F[:, :2, :2] += np.einsum('eni,enj->eij', U, Gx)
        damage = D @ P
        gradient = np.zeros((count, 3))
        gradient[:, :2] = np.einsum('en,enj->ej', D, Bx)
        return F, damage, gradient, det, Gx, Bx, P

    zero = np.zeros(count)
    zero_F = np.zeros((count, 3, 3))
    zero_g = np.zeros((count, 3))
    for xi, wx in zip(q, w):
        for eta, wy in zip(q, w):
            F, damage, gradient, det, Gx, Bx, P = state(xi, eta)
            dv = wx * wy * det
            for node in range(9):
                for component in range(2):
                    delta = np.zeros_like(F)
                    delta[:, component, :2] = Gx[:, node]
                    value = dv * directional(F, damage, gradient, zero, data, delta, zero, zero_g, beta)
                    np.add.at(Ru[:, component], conn[:, node], value)
            for node in range(4):
                value = dv * directional(F, damage, gradient, zero, data, zero_F,
                                         np.full(count, P[node]), zero_g, beta)
                np.add.at(local, conn[:, node], value)
                delta = np.zeros_like(gradient)
                delta[:, :2] = Bx[:, node]
                value = dv * directional(F, damage, gradient, zero, data, zero_F, zero, delta, beta)
                np.add.at(gradient_residual, conn[:, node], value)
            total_energy += float(dv @ energy(F, damage, gradient, zero, zero, data, beta))
    origin = np.all(abs(points - [0., 0.]) < 1e-10, axis=1)
    rotation = np.all(abs(points - [6., 0.]) < 1e-10, axis=1)
    assert origin.sum() == rotation.sum() == 1
    fixed = np.zeros_like(Ru, dtype=bool)
    fixed[origin, :] = True
    fixed[rotation, 1] = True
    vertices = np.unique(conn[:, :4])
    damage = d[vertices]
    seed = ((abs(points[vertices, 1] - 3) < 1e-10) &
            (points[vertices, 0] >= 2 - 1e-10) & (points[vertices, 0] <= 4 + 1e-10))
    assert seed.any()
    lower, upper = damage < 1e-8, damage > 1 - 1e-8

    def kkt(residual):
        r = residual[vertices]
        value = abs(r)
        value[lower] = np.maximum(-r[lower], 0.)
        value[upper] = np.maximum(r[upper], 0.)
        value[seed] = 0.
        return float(value.max()) / (m['reference_solid_fraction'] * m['toughness'])

    domains = {}
    locations = dict(volume=[(a, b) for a in q for b in q],
        facet=[(a, b) for z in q for a, b in [(z, -1), (1, z), (z, 1), (-1, z)]],
        corner=[(-1, -1), (1, -1), (1, 1), (-1, 1)])
    for entity, locations_ in locations.items():
        min_J, min_pore = float('inf'), float('inf')
        for xi, eta in locations_:
            F, damage_, gradient, *_ = state(xi, eta)
            result = mineral(F, damage_, gradient, zero, data, beta)
            min_J = min(min_J, float(np.min(result['J'])))
            min_pore = min(min_pore, float(np.min(result['J'] - data.phi0[0] * result['r'])))
        domains[entity] = dict(minimum_J=min_J, minimum_reference_pore_volume=min_pore,
                               passed=min_J > 0 and min_pore > 0)
    force = float(np.max(abs(Ru[~fixed]))) / m['G']
    damage_defect = kkt(local + gradient_residual)
    bound = 32 * np.finfo(float).eps
    return dict(free_displacement_residual_divided_by_G=force,
        damage_KKT_divided_by_reference_effective_Gc=damage_defect,
        energy=total_energy, omission_controls=dict(without_gradient=kkt(local), without_local=kkt(gradient_residual)),
        damage_bounds_passed=bool(damage.min() >= -bound and damage.max() <= 1 + bound),
        fixed_seed_error=float(np.max(abs(damage[seed] - 1))),
        maximum_pin_displacement_error=max(float(abs(u[origin]).max()), float(abs(u[rotation, 1]).max())),
        sampled_domain=domains, force_gate=1e-10, damage_KKT_gate=1e-4,
        force_gate_passed=force < 1e-10, damage_KKT_gate_passed=damage_defect < 1e-4)


def reconstruct(root, points, conn, initial):
    monitor = root / 'nonlinear-solution.m'
    vectors = re.findall(r'= \[\s*\n(.*?)\n\];', monitor.read_text(), re.S)
    assert len(vectors) > 1
    first, last = [np.fromstring(vectors[i], sep='\n') for i in [0, -1]]
    assert len(first) == len(last) and np.isfinite(last).all()
    lookup = {tuple(point): i for i, point in enumerate(points)}
    values, visited, paths, errors = {}, [], [monitor], {}
    for variable in ['ux', 'uy', 'd']:
        exports = sorted(root.glob('direction.' + variable + '.*.csv'))
        assert len(exports) == 4
        rows = np.concatenate([np.loadtxt(path, delimiter=',', skiprows=1, ndmin=2) for path in exports])
        dofs = rows[:, 1].astype(int)
        ids = np.array([lookup[tuple(point)] for point in rows[:, 2:4]])
        assert len(np.unique(dofs)) == len(dofs)
        visited.extend(dofs.tolist())
        errors[variable] = float(np.max(abs(first[dofs] - initial[variable][ids])))
        assert errors[variable] < 2e-11
        values[variable] = np.full(len(points), np.nan)
        values[variable][ids] = last[dofs]
        if variable == 'd':
            expected = last[dofs] * (1 - last[dofs]) * np.sin(.73 * (dofs + 1))
            expected /= abs(expected).max()
            np.testing.assert_allclose(rows[:, 5], expected, rtol=0, atol=2e-14)
        paths.extend(exports)
    np.testing.assert_array_equal(np.sort(visited), np.arange(len(last)))
    assert all(np.isfinite(values[v]).all() for v in ['ux', 'uy'])
    assert np.isfinite(values['d'][np.unique(conn[:, :4])]).all()
    return values, paths, dict(initial_vector_field_errors=errors,
        monitored_vectors=len(vectors), bounded_damage_direction_identifies_last_vector=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--control-equilibrium')
    group.add_argument('--probe-diagnostic')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E / (args.name + '.json')
    assert not output.exists()
    receipt = E / (args.case + '.json')
    run = checked(receipt)
    assert run['all_ranks_library_verified']
    exodus = Path('build/reference-model') / (args.case + '.e')
    assert sha(exodus) == run['bindings'][str(exodus)]
    with Dataset(exodus) as f:
        conn = np.asarray(f['connect1'][:], int) - 1
        assert conn.shape[1] == 9
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        names = list(chartostring(f['name_nod_var'][:]))
        state = -1 if args.control_equilibrium else 0
        values = {v: np.asarray(f['vals_nod_var' + str(names.index(v) + 1)][state])
                  for v in ['ux', 'uy', 'd', 'pw', 'sg']}
    assert np.max(abs(values['pw'])) == np.max(abs(values['sg'])) == 0
    paths = [Path(__file__), receipt, exodus,
        Path(__file__).with_name('verify_traction_free_preparation_equilibrium_r2.py'),
        Path(__file__).with_name('damaged_grain_field_reference.py'),
        Path(__file__).parent / 'wilson_landis/circular_kgd_fields.py']
    reconstruction = None
    if args.probe_diagnostic:
        path = E / (args.probe_diagnostic + '.json')
        assert checked(path)['diagnostic_completed'] and run['exit_code'] != 0
        root = Path('.agent-runtime/reference-model') / args.case
        values, exports, reconstruction = reconstruct(root, points, conn, values)
        paths.extend([path, *exports])
    else:
        assert run['exit_code'] == 0
    result = assemble(points, conn, np.stack([values['ux'], values['uy']], axis=-1),
                      values['d'], run['parameters']['material'], run['parameters']['beta_s'])
    if args.control_equilibrium:
        path = E / (args.control_equilibrium + '.json')
        reference = checked(path)
        assert reference['passed'] and reference['case'] == args.case
        for key in ['free_displacement_residual_divided_by_G',
                    'damage_KKT_divided_by_reference_effective_Gc', 'energy', 'omission_controls']:
            assert result[key] == reference[key], key
        paths.append(path)
    record = dict(scope=__doc__, diagnostic_completed=True, case=args.case,
        original_equilibrium_control_exact=bool(args.control_equilibrium),
        actual_iterate_reconstruction=reconstruction, independent_state=result,
        compiled_energy_at_captured_iterate_available=False,
        captured_iterate_is_not_a_converged_application=True,
        full_equilibrium_qualified=False, propagation_or_opening_verified=False,
        bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(record, indent=2) + '\n')
    print(output, result['free_displacement_residual_divided_by_G'],
          result['damage_KKT_divided_by_reference_effective_Gc'], flush=True)


if __name__ == '__main__':
    main()
