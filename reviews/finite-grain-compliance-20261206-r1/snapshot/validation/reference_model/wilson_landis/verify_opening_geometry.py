"""Verify objective side traces and actual current-cell opening measurements.

Analytic geometry controls only: no propagation, fluid closure or resolution
range is certified by this receipt. GOAL item 9 remains outstanding.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np

from opening_geometry import (MeasurementError, cell_chords, inverse_map,
                              mesh_section, side_traces)


SQUARE = np.array([[-1., -1.], [1., -1.], [1., 1.], [-1., 1.],
                   [0., -1.], [1., 0.], [0., 1.], [-1., 0.], [0., 0.]])


def rotation(angle):
    return np.array([[np.cos(angle), -np.sin(angle)],
                     [np.sin(angle), np.cos(angle)]])


def rows(count, mapping):
    edges = np.linspace(-.2, .2, count+1)
    cells = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        points = SQUARE.copy()
        points[:, 1] = (lo+hi)/2+(hi-lo)/2*points[:, 1]
        cells.append(mapping(points))
    return np.asarray(cells)


def trace_controls():
    r = np.linspace(-1, 1, 401)
    X = np.column_stack([np.full_like(r, .3), r])
    damage = np.exp(-abs(r)/.07)
    records = []
    for angle in [0., .71, 1.8]:
        Q = rotation(angle)
        F = np.array([[1.2, 0.], [0., .9]])
        translation = np.array([2.1, -1.3])
        background = X@F.T
        background[:, 1] += .08*r*r
        for opening in [0., .13, -.04]:
            z = np.clip(r/.12, -1, 1)
            transition = (3*z-z**3)/2
            physical = background.copy()
            physical[:, 1] += opening/2*transition
            u = physical@Q.T+translation-X
            fits = []
            for threshold in [.025, .05, .1]:
                for window in [(.35, .7), (.4, .8), (.5, .9)]:
                    fits.append(side_traces(r, u, damage, Q[:, 1], degree=2,
                                           damage_threshold=threshold, window=window))
            maximum_error = max(abs(f['opening']-opening) for f in fits)
            assert maximum_error < 1e-12, maximum_error
            if opening < 0:
                assert all(f['status']=='closed_or_negative' for f in fits)
            # The separated-point difference includes affine/background motion.
            raw = float(Q[:, 1]@(u[300]-u[100]))
            records.append(dict(angle=angle, exact_opening=opening,
                                maximum_trace_error=maximum_error,
                                side_selection_spread=float(np.ptp([f['opening'] for f in fits])),
                                raw_separated_point_difference=raw))
    assert abs(records[3]['raw_separated_point_difference']) > .1
    # Missing intact sides must not silently return a width.
    try:
        side_traces(r, u, np.ones_like(r), [0, 1])
    except MeasurementError:
        pass
    else:
        raise AssertionError('No intact-side samples were accepted.')
    return dict(records=records, fit_variants=81, missing_sides_rejected=True)


def affine_control():
    F = np.array([[1.1, .2], [.15, .95]])
    cells = SQUARE@F.T+np.array([.2, -.4])
    # A line parallel to F e_y through a noncentral reference xi has endpoints
    # F (xi,+/-1), separated by exactly 2 ||F e_y||.
    xi = .173
    origin = F@np.array([xi, 0.])+np.array([.2, -.4])
    n = F[:, 1]/np.linalg.norm(F[:, 1])
    expected = 2*np.linalg.norm(F[:, 1])
    differences = []
    for angle in [0., .49, 1.43]:
        Q = rotation(angle)
        chord = cell_chords(cells@Q.T, origin@Q.T, n@Q.T)
        assert len(chord)==1
        differences.append(abs(chord[0][1]-chord[0][0]-expected))
    assert max(differences)<1e-12
    return dict(exact_chord=expected, maximum_rigid_rotation_error=max(differences))


def bowed_control():
    c, xi = .3, .23
    cells = SQUARE.copy()
    cells[:, 1] += c*(1-cells[:, 0]**2)*(1+cells[:, 1])/2
    chord = cell_chords(cells, [xi, 0.], [0., 1.])
    expected = 2+c*(1-xi*xi)
    assert len(chord)==1
    error = abs(chord[0][1]-chord[0][0]-expected)
    assert error<1e-12
    corner_only_error = expected-2
    assert corner_only_error>.28
    return dict(exact_chord=expected, current_Q2_chord=chord[0][1]-chord[0][0],
                maximum_error=error, corner_only_chord=2.,
                corner_only_error=corner_only_error)


def bubble_control():
    c, xi, y = .2, .31, .18
    cells = SQUARE.copy()
    cells[:, 1] += c*(1-cells[:, 0]**2)*(1-cells[:, 1]**2)
    a = c*(1-xi*xi)
    exact_eta = (1-np.sqrt(1-4*a*(y-a)))/(2*a)
    z = inverse_map(cells, [xi, y])
    assert z is not None and np.linalg.norm(z-[xi, exact_eta])<1e-11
    assert abs(z[1]-y)>.15
    chord = cell_chords(cells, [xi, 0.], [0., 1.])
    assert np.max(abs(np.asarray(chord)-[[-1., 1.]]))<1e-12
    return dict(exact_reference_point=[xi, exact_eta], recovered_reference_point=z.tolist(),
                straight_reference_inverse_error=abs(z[1]-y), boundary_chord=chord)


def current_refinement_controls():
    records = []
    for target in [8, 16, 32]:
        # Known current uniform spacing a/N over a measured opening a=.2.
        current = rows(4*target, lambda p:p*np.array([1., 2.]))
        result = mesh_section(current, [.137, 0.], [0., 1.], [-.1, .1])
        assert result['intersecting_cells']==target
        assert abs(result['effective_current_elements']-target)<1e-10
        records.append(dict(target=target, **result))
    return dict(records=records)


def localized_refinement_control():
    records = []
    for nominal in [8, 16, 32]:
        count = 2*nominal
        h = .4/count
        def deform(points):
            x = points.copy()
            x[:, 1] += .1*np.clip(x[:, 1]/h, -1, 1)
            return x
        result = mesh_section(rows(count, deform), [.137, 0.], [0., 1.], [-.1, .1])
        assert result['intersecting_cells']==2
        assert 1<result['effective_current_elements']<2
        assert abs(.2/h-nominal)<1e-12
        records.append(dict(reference_spacing=h,
                            nominal_reference_elements_across_opening=nominal, **result))
    return dict(records=records,
                reference_refinement_rejected_as_current_resolution=True)


def rejection_controls():
    rejected = []
    separated = []
    for lo, hi in [(-1., -2.5e-8), (2.5e-8, 1.)]:
        points = SQUARE.copy()
        points[:, 0] *= 20
        points[:, 1] = (lo+hi)/2+(hi-lo)/2*points[:, 1]
        separated.append(points)
    cases = [('inverted_cell', lambda:cell_chords(SQUARE*[1., -1.], [0., 0.], [0., 1.])),
             ('coincident_edge', lambda:cell_chords(SQUARE, [1., 0.], [0., 1.])),
             ('missing_coverage', lambda:mesh_section(np.array([SQUARE]), [0., 0.], [0., 1.], [-2., 2.])),
             ('overlap', lambda:mesh_section(np.array([SQUARE, SQUARE]), [0., 0.], [0., 1.], [-.5, .5])),
             ('negative_opening', lambda:mesh_section(np.array([SQUARE]), [0., 0.], [0., 1.], [.1, -.1])),
             ('gap_inside_tiny_opening', lambda:mesh_section(np.array(separated), [.137, 0.], [0., 1.], [-1e-6, 1e-6]))]
    for name, call in cases:
        try:
            call()
        except MeasurementError as error:
            rejected.append(dict(case=name, reason=str(error)))
        else:
            raise AssertionError('Expected rejection: '+name)
    return dict(rejected=rejected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    if output.exists():
        raise FileExistsError(output)
    records = []
    for label, action in [('side_traces', trace_controls), ('affine_and_rotation', affine_control),
                          ('curved_edge', bowed_control), ('interior_bubble', bubble_control),
                          ('current_refinement', current_refinement_controls),
                          ('localized_reference_refinement', localized_refinement_control),
                          ('rejections', rejection_controls)]:
        try:
            records.append(dict(case=label, passed=True, **action()))
        except Exception as error:
            records.append(dict(case=label, passed=False, error=repr(error)))
    paths = [Path(__file__), Path(__file__).with_name('opening_geometry.py'),
             Path(__file__).with_name('circular_mesh.py'),
             Path(__file__).with_name('OPENING_RESOLUTION.md'), Path('GOAL.md')]
    output.write_text(json.dumps(dict(scope=__doc__, passed=all(r['passed'] for r in records),
        records=records, opening_resolution_item9='outstanding',
        verified_propagating_opening_range=None, near_tip_resolution_limit=None,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(output, [(r['case'], r['passed']) for r in records])
    assert all(r['passed'] for r in records), 'Failed measurement controls preserved; do not relax gates.'


if __name__=='__main__':
    main()
