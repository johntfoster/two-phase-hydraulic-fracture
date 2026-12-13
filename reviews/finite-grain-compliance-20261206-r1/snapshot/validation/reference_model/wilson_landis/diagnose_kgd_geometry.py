"""Compare actual Q2 seed geometry with the benchmark Q1 viscosity proxy.

These are saved-field measurements, not a change to the flow closure or a
verification of the physical admissibility of the measured trajectory.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_fracture_transport import shapes


def measure(reference, displacement):
    widths = np.ptp(reference[:4], axis=0)
    area = float(np.prod(widths))
    current = reference + displacement
    points, weights = np.polynomial.legendre.leggauss(3)
    mean_J, boundary_area = 0., 0.
    corners = []
    for x, wx in zip(points, weights):
        for y, wy in zip(points, weights):
            _, gradient, _, _ = shapes(x, y, 2.)
            F = np.eye(2) + displacement.T @ (gradient * 2 / widths)
            mean_J += wx * wy * np.linalg.det(F) / 4
    for side in range(4):
        for t, weight in zip(points, weights):
            x, y, direction = [(t, -1., (1., 0.)), (1., t, (0., 1.)),
                               (-t, 1., (-1., 0.)), (-1., -t, (0., -1.))][side]
            q2, gradient, _, _ = shapes(x, y, 2.)
            position = q2 @ current
            tangent = current.T @ gradient @ np.asarray(direction)
            boundary_area += weight * np.linalg.det(np.stack([position, tangent])) / 2
    for x in (-1., 1.):
        for y in (-1., 1.):
            _, gradient, _, g1 = shapes(x, y, 2.)
            actual = np.linalg.det(np.eye(2) + displacement.T @ (gradient * 2 / widths))
            proxy = np.linalg.det(np.eye(2) + displacement[:4].T @ (g1 * 2 / widths))
            corners.append(dict(reference_point=[x, y], actual_Q2_J=float(actual), Q1_J=float(proxy)))
    polygon = current[:4]
    polygon_area = .5 * np.sum(polygon[:, 0] * np.roll(polygon[:, 1], -1)
                              - polygon[:, 1] * np.roll(polygon[:, 0], -1))
    q1_mean = float(polygon_area / area)
    q1_max = max(c['Q1_J'] for c in corners)
    effective = .7 * q1_mean + .3 * q1_max
    assert abs(boundary_area / area - mean_J) < 2e-11
    return dict(Q2_mean_J=float(mean_J), Q2_area_from_boundary=float(boundary_area),
                reference_area=area, Q1_polygon_mean_J=q1_mean, Q1_maximum_corner_J=q1_max,
                benchmark_effective_J=effective,
                Q2_area_relative_to_Q1_polygon=float(mean_J / q1_mean - 1),
                corners=corners,
                Q2_minimum_sampled_corner_J=min(c['actual_Q2_J'] for c in corners),
                maximum_midside_deviation_from_vertex_chord=float(max(
                    np.linalg.norm(current[4+i] - (current[i]+current[(i+1) % 4])/2)
                    for i in range(4))))


def independent_controls():
    xy = np.array([[-1., -1.], [1., -1.], [1., 1.], [-1., 1.],
                   [0., -1.], [1., 0.], [0., 1.], [-1., 0.], [0., 0.]])
    F = np.array([[1.1, .2], [.1, .95]])
    affine = measure(xy, xy @ (F-np.eye(2)).T)
    assert abs(affine['Q2_mean_J'] - np.linalg.det(F)) < 2e-14
    assert abs(affine['Q1_polygon_mean_J'] - np.linalg.det(F)) < 2e-14
    c = .3
    u = np.zeros_like(xy)
    u[:, 1] = c * (1-xy[:, 0]**2) * (1+xy[:, 1]) / 2
    bowed = measure(xy, u)
    assert abs(bowed['Q2_mean_J'] - (1+c/3)) < 2e-14
    assert abs(bowed['benchmark_effective_J'] - 1) < 2e-14
    u[:, 1] = c * (1-xy[:, 0]**2) * (1-xy[:, 1]**2)
    interior = measure(xy, u)
    assert abs(interior['Q2_mean_J'] - 1) < 2e-14
    assert abs(interior['maximum_midside_deviation_from_vertex_chord']) < 2e-14
    return dict(affine=affine, bowed_top_edge=bowed, interior_bubble=interior,
                passed=True, references='Affine determinant; analytic bowed-edge area 4+4c/3; zero-boundary bubble area 4')


def diagnose(name, element_id=0):
    receipt = Path('validation/evidence/reference-model') / (name+'.json')
    run = json.loads(receipt.read_text())
    exodus = Path('build/reference-model/wilson-landis') / (name+'.e')
    with Dataset(exodus) as mesh:
        ids = np.asarray(mesh['elem_num_map'][:])-1
        element = int(np.flatnonzero(ids == element_id)[0])
        conn = np.asarray(mesh['connect1'][element])-1
        reference = np.asarray(np.stack([mesh['coordx'][:], mesh['coordy'][:]], axis=-1))[conn]
        names = list(chartostring(mesh['name_nod_var'][:]))
        u = np.stack([np.asarray(mesh[f'vals_nod_var{names.index(n)+1}'][:])[:, conn]
                      for n in ('ux', 'uy')], axis=-1)
        damage = np.asarray(mesh[f'vals_nod_var{names.index("d")+1}'][:])[:, conn[:4]]
        times = np.asarray(mesh['time_whole'][:])
    assert np.max(abs(damage-1)) < 1e-12, 'Select a fully damaged seed cell'
    controls = independent_controls()
    history = [dict(time=float(t), **measure(reference, displacement)) for t, displacement in zip(times, u)]
    result = dict(case=name, execution_exit_code=run['exit_code'], element_global_id=element_id,
                  scope='Every saved time in one fully damaged seed cell; actual Q2 area and corner determinants versus the Q1 vertex-based benchmark viscosity estimator',
                  history=history, independent_controls=controls,
                  limitation='A different area or determinant is not by itself a measured flux or inlet-pressure error. No physical admissibility or convergence claim follows from these geometric measurements.',
                  sha256={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in
                          (receipt, exodus, Path(__file__), Path(__file__).resolve().parents[1]/'verify_fracture_transport.py',
                           Path('moose_app/src/materials/ADQ1ApparentViscosityStretch.C'))})
    output = receipt.with_name(name+'-geometry.json')
    assert not output.exists(), 'Preserve an existing diagnostic receipt'
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(case=name, final=history[-1], controls_passed=controls['passed']), indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('case')
    parser.add_argument('--element', type=int, default=0)
    args = parser.parse_args()
    diagnose(args.case, args.element)
