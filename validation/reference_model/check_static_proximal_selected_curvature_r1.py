"""Check the proximal mass contribution on the observed failed sweep direction.

Use an independent rectangular Q1 mass integral and the recorded four-point
QUAD9 geometry. Positivity concerns one direction, not the complete Hessian.
"""
from pathlib import Path
import json
import os
import sys
import numpy as np
from netCDF4 import Dataset, chartostring
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from circular_kgd_fields import basis
from verify_kgd_bracket_prefix import checked, sha


def main():
    os.sched_setaffinity(0, {2})
    E = Path('validation/evidence/reference-model')
    source = E / 'moving-water-static-coupled-sweep-curvature-r2.json'
    plan_path = E / 'moving-water-static-proximal-controls-r1-plan.json'
    previous, plan = checked(source), checked(plan_path)
    paths = [Path(__file__), source, plan_path,
             Path('validation/reference_model/wilson_landis/circular_kgd_fields.py')]
    fields = []
    for case in previous['cases']:
        receipt = E / (case + '.json')
        run = checked(receipt)
        field = Path('build/reference-model') / (case + '.e')
        assert run['exit_code'] == 0 and sha(field) == run['bindings'][str(field)]
        with Dataset(field) as f:
            points = np.column_stack([f['coordx'][:], f['coordy'][:]])
            conn = np.asarray(f['connect1'][:], int) - 1
            names = list(chartostring(f['name_nod_var'][:]))
            damage = np.asarray(f['vals_nod_var' + str(names.index('d') + 1)][-1])
        if fields:
            np.testing.assert_array_equal(points, fields[0][0])
            np.testing.assert_array_equal(conn, fields[0][1])
        fields.append((points, conn, damage))
        paths += [receipt, field]
    points, conn = fields[0][:2]
    delta = (fields[1][2] - fields[0][2])[conn[:, :4]]
    X = points[conn]
    width = X[:, 1, 0] - X[:, 0, 0]
    height = X[:, 3, 1] - X[:, 0, 1]
    assert np.all(width > 0) and np.all(height > 0)
    M = np.array([[4, 2, 1, 2], [2, 4, 2, 1],
                  [1, 2, 4, 2], [2, 1, 2, 4]]) / 36
    exact = float(np.sum(width * height * np.einsum('ei,ij,ej->e', delta, M, delta)))
    q, w = np.polynomial.legendre.leggauss(4)
    numerical = 0.
    for xi, wx in zip(q, w):
        for eta, wy in zip(q, w):
            N, G, P, B = [a[0] for a in basis(xi, eta)]
            jac = np.einsum('eni,nj->eij', X, G)
            np.testing.assert_allclose(np.linalg.det(jac), width * height / 4, rtol=1e-10, atol=1e-18)
            numerical += float(wx * wy * np.linalg.det(jac) @ (delta @ P)**2)
    relative = abs(numerical / exact - 1)
    assert exact > 0 and relative < 1e-11
    stiffness = plan['numerical_rate_coefficient'] / plan['numerical_pseudo_dt']
    records = [dict(step=row['step'], fixed_pressure_curvature=row['derivative_of_directional_force'],
        predicted_proximal_curvature=row['derivative_of_directional_force'] + stiffness * exact,
        maximum_numerical_dt_for_positive_curvature=plan['numerical_rate_coefficient'] * exact / -row['derivative_of_directional_force'])
        for row in previous['midpoint_curvatures']]
    positive = all(row['predicted_proximal_curvature'] > 0 for row in records)
    output = E / 'moving-water-static-proximal-selected-curvature-r1.json'
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, passed=positive,
        mass_quadrature_control_passed=True, exact_reference_damage_increment_L2_squared=exact,
        quadrature_reference_damage_increment_L2_squared=numerical, relative_mass_integral_error=relative,
        numerical_stiffness=stiffness, selected_direction_positive=positive, midpoint_curvatures=records,
        complete_Hessian_positive=False, numerical_or_physical_equilibrium_qualified=False,
        physical_opening_gate9_qualified=False, bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output, records, flush=True)


if __name__ == '__main__':
    main()
