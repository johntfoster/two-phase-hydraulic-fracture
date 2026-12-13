"""Separate growth and healing forces in the saved static damage residual.

Keep the existing free-healing preparation verdict unchanged. A hypothetical
initial-history bound is a diagnostic, not a newly qualified initial state.
"""
from pathlib import Path
import json
import os
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from model import Data
from circular_kgd_fields import basis
from damaged_grain_field_reference import directional
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {4})
    os.nice(10)
    E = Path('validation/evidence/reference-model')
    case = 'moving-water-normal8-second-sweep-mechanics-r1'
    receipt = E / (case + '.json')
    run = checked(receipt)
    audit_path = E / 'moving-water-normal8-second-sweep-full-rows-r1.json'
    audit = checked(audit_path)
    assert audit['selected_original_state_gates']['force']
    assert not audit['selected_original_state_gates']['damage_KKT']
    p, m = run['parameters'], run['parameters']['material']
    field = Path('build/reference-model') / (case + '.e')
    assert sha(field) == run['bindings'][str(field)]
    with Dataset(field) as f:
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        conn = np.asarray(f['connect1'][:], int) - 1
        names = list(chartostring(f['name_nod_var'][:]))
        values = {name: np.asarray(f['vals_nod_var' + str(names.index(name) + 1)][-1])
                  for name in ['ux', 'uy', 'd', 'pw', 'sg']}
    assert np.max(abs(values['pw'])) == np.max(abs(values['sg'])) == 0
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]),
        Ks=np.array([m['K_s'], 1.]), phi0=np.array([m['reference_solid_fraction'], 0.]),
        rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        fluid_bulk=np.array([m['gas_bulk'], m['water_bulk']]),
        Gc=np.array([m['toughness'], 0.]), ell=np.array([m['length'], 1.]),
        shape=np.array([m['degradation_shape'], 1.01]), capillary_offset=0., capillary_curvature=0.)
    u = np.column_stack([values['ux'], values['uy']])
    residual = np.zeros(len(points))
    q, w = np.polynomial.legendre.leggauss(4)
    zero = np.zeros(len(conn))
    zero_F = np.zeros((len(conn), 3, 3))
    for xi, wx in zip(q, w):
        for eta, wy in zip(q, w):
            N, G, P, B = [v[0] for v in basis(xi, eta)]
            jac = np.einsum('eni,nj->eij', points[conn], G)
            inverse = np.linalg.inv(jac)
            Gx, Bx = G @ inverse, B @ inverse
            dv = wx * wy * np.linalg.det(jac)
            F = np.broadcast_to(np.eye(3), (len(conn), 3, 3)).copy()
            F[:, :2, :2] += np.einsum('eni,enj->eij', u[conn], Gx)
            damage = values['d'][conn[:, :4]] @ P
            gradient = np.zeros((len(conn), 3))
            gradient[:, :2] = np.einsum('en,enj->ej', values['d'][conn[:, :4]], Bx)
            for node in range(4):
                direction = np.zeros_like(gradient)
                direction[:, :2] = Bx[:, node]
                value = dv * directional(F, damage, gradient, zero, data, zero_F,
                    np.full(len(conn), P[node]), direction, p['beta_s'])
                np.add.at(residual, conn[:, node], value)
    vertices = np.unique(conn[:, :4])
    r, d = residual[vertices], values['d'][vertices]
    seed = ((abs(points[vertices, 1] - 3) < 1e-10)
            & (points[vertices, 0] >= 2 - 1e-10) & (points[vertices, 0] <= 4 + 1e-10))
    lower, upper = d < 1e-8, d > 1 - 1e-8
    original = abs(r)
    original[lower] = np.maximum(-r[lower], 0.)
    original[upper] = np.maximum(r[upper], 0.)
    original[seed] = 0.
    normalization = m['reference_solid_fraction'] * m['toughness']
    original_norm = float(original.max()) / normalization
    known = audit['independent_state']['damage_KKT_divided_by_reference_effective_Gc']
    assert abs(original_norm - known) < 1e-10
    growth = np.maximum(-r, 0.)
    growth[upper | seed] = 0.
    healing = np.maximum(r, 0.)
    healing[lower | seed] = 0.

    def worst(array):
        i = int(np.argmax(array))
        return dict(normalized_force=float(array[i]) / normalization,
            node_id=int(vertices[i] + 1), reference_coordinates=points[vertices[i]].tolist(),
            damage=float(d[i]), signed_residual=float(r[i]))

    output = E / 'moving-water-second-sweep-damage-sign-r1.json'
    assert not output.exists()
    paths = [Path(__file__), receipt, audit_path, field,
        Path('validation/reference_model/evaluate_preparation_snapshot_r1.py'),
        Path('validation/reference_model/damaged_grain_field_reference.py')]
    output.write_text(json.dumps(dict(scope=__doc__, diagnostic_completed=True,
        case=case, original_KKT_reproduction_passed=True, original_KKT=original_norm,
        original_free_healing_preparation_gate_passed=False,
        largest_growth_force=worst(growth), largest_healing_force=worst(healing),
        hypothetical_initial_history_no_growth_KKT=float(growth.max()) / normalization,
        hypothetical_initial_history_no_growth_gate_passed=bool(growth.max() / normalization < 1e-4),
        original_damage_KKT_gate=1e-4, initial_condition_or_bounds_changed=False,
        physical_initialization_qualified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, 'growth', worst(growth), 'healing', worst(healing), flush=True)


if __name__ == '__main__':
    main()
