"""Inspect the actual near-plateau state without rerunning the preparation.

Reconstruct the PETSc monitor vectors using exported nodal DOF maps. Check
the initial vector against both saved initial fields and identify the last
vector through the bounded damage direction. Count principal-strain and volumetric tension/compression switches under
the measured probes. Preserve the earlier principal-only evidence.
These statistics do not certify the matrix or prove a stagnation mechanism.
"""
from pathlib import Path
import json
import re
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from circular_kgd_fields import basis
from verify_kgd_bracket_prefix import checked, sha


def main():
    name = 'localwell-normal658-late-tangent-r1'
    E = Path('validation/evidence/reference-model')
    root = Path('.agent-runtime/reference-model') / name
    output = E / (name + '-volumetric-crossings-r1.json')
    assert not output.exists()
    diagnostic = E / (name + '-diagnostic-r1.json')
    assert checked(diagnostic)['diagnostic_completed']
    receipt = E / (name + '.json')
    run = checked(receipt)
    assert run['all_ranks_library_verified'] and run['exit_code'] != 0
    source = run['parameters']['source_case']
    fields = [Path('build/reference-model') / (case + '.e') for case in [source, name]]
    nodals = []
    for field in fields:
        with Dataset(field) as f:
            X = np.column_stack([f['coordx'][:], f['coordy'][:]])
            names = list(chartostring(f['name_nod_var'][:]))
            values = {v: np.asarray(f['vals_nod_var' + str(names.index(v) + 1)][0])
                      for v in ['ux', 'uy', 'd']}
            connection = np.asarray(f['connect1'][:], int) - 1
        nodals.append((X, values, connection))
    np.testing.assert_array_equal(nodals[0][0], nodals[1][0])
    np.testing.assert_array_equal(nodals[0][2], nodals[1][2])
    points, initial, conn = nodals[1]
    initial_field_errors = {}
    for variable in initial:
        initial_field_errors[variable] = float(np.max(abs(initial[variable] - nodals[0][1][variable])))
        np.testing.assert_array_equal(initial[variable], nodals[0][1][variable])
    monitor = root / 'nonlinear-solution.m'
    text = monitor.read_text()
    matches = list(re.finditer(r'= \[\s*\n(.*?)\n\];', text, re.S))
    assert len(matches) > 1
    first = np.fromstring(matches[0][1], sep='\n')
    last = np.fromstring(matches[-1][1], sep='\n')
    assert len(first) == len(last) and np.isfinite(last).all()
    log = root / 'rank-logs/rank0.log'
    content = re.sub(r'\x1b\[[0-9;]*m', '', log.read_text())
    iterations = re.findall(r'^\s*(\d+) Nonlinear \|R\| = (\S+)', content, re.M)
    assert len(matches) == len(iterations)
    assert int(iterations[-1][0]) == 4
    lookup = {tuple(point): i for i, point in enumerate(points)}
    u = np.full((len(points), 2), np.nan)
    damage = np.full(len(points), np.nan)
    directions = {}
    visited = []
    paths = [Path(__file__), diagnostic, receipt, monitor, log, *fields,
             Path(__file__).parent / 'wilson_landis/circular_kgd_fields.py']
    vector_field_errors = {}
    for variable in ['ux', 'uy', 'd']:
        exports = sorted(root.glob('direction.' + variable + '.*.csv'))
        assert len(exports) == 4
        rows = np.concatenate([np.loadtxt(p, delimiter=',', skiprows=1, ndmin=2) for p in exports])
        assert rows.shape[1] == 6
        dofs = rows[:, 1].astype(int)
        ids = np.array([lookup[tuple(point)] for point in rows[:, 2:4]])
        assert len(np.unique(dofs)) == len(dofs)
        visited.extend(dofs.tolist())
        vector_field_errors[variable] = float(np.max(abs(first[dofs] - initial[variable][ids])))
        assert vector_field_errors[variable] < 2e-11
        if variable == 'd':
            damage[ids] = last[dofs]
            expected = last[dofs] * (1 - last[dofs]) * np.sin(.73 * (dofs + 1))
            expected /= abs(expected).max()
            np.testing.assert_allclose(rows[:, 5], expected, rtol=0, atol=2e-14)
        else:
            component = ['ux', 'uy'].index(variable)
            u[ids, component] = last[dofs]
            directions[variable] = np.full(len(points), np.nan)
            directions[variable][ids] = rows[:, 5]
        paths += exports
    np.testing.assert_array_equal(np.sort(visited), np.arange(len(last)))
    assert np.isfinite(u).all() and np.isfinite(damage[np.unique(conn[:, :4])]).all()
    assert damage[np.unique(conn[:, :4])].min() >= 0
    assert damage[np.unique(conn[:, :4])].max() <= 1
    X = points[conn]
    U = u[conn]
    D = damage[conn[:, :4]]
    shape = run['parameters']['material']['degradation_shape']
    steps = [1e-7, 1e-9, 1e-11, 1e-13]
    records = {(v, h): dict(variable=v, step=h, crossing_points=0,
        crossing_points_damage_above_0p01=0, crossed_stiffness_contrast_measure=0.)
        for v in ['ux', 'uy'] for h in steps}
    volume_records = {key: dict(value) for key, value in records.items()}
    union_records = {key: dict(value) for key, value in records.items()}
    q, w = np.polynomial.legendre.leggauss(4)
    total_measure = 0.
    contrast_measure = 0.
    minimum_J = float('inf')
    thresholds = [1e-6, 1e-8, 1e-10, 1e-12]
    near_zero = {str(h): 0 for h in thresholds}

    near_zero_volume = {str(h): 0 for h in thresholds}
    volume_sign_disagreements = 0
    maximum_trace_difference = 0.

    def strains(H):
        shifted = H + H.swapaxes(1, 2) + H.swapaxes(1, 2) @ H
        eigenvalues = np.linalg.eigvalsh(shifted)
        assert eigenvalues.min() > -1
        return .5 * np.log1p(eigenvalues)

    for i, xi in enumerate(q):
        for j, eta in enumerate(q):
            N, G, P, B = [r[0] for r in basis(xi, eta)]
            jac = np.einsum('eni,nj->eij', X, G)
            det = np.linalg.det(jac)
            assert np.all(det > 0)
            Gx = G @ np.linalg.inv(jac)
            H = np.einsum('eni,enj->eij', U, Gx)
            J = np.linalg.det(H + np.eye(2))
            minimum_J = min(minimum_J, float(J.min()))
            assert J.min() > 0
            d = D @ P
            g = -shape * np.expm1(np.log((shape - 1) / shape) * (1 - d)**2)
            contrast = 1 - g
            assert contrast.min() >= 0
            weight = det * w[i] * w[j]
            total_measure += float(weight.sum())
            contrast_measure += float(weight @ contrast)
            base = strains(H)
            trace = base.sum(axis=1)
            direct = np.log1p(H[:,0,0]+H[:,1,1]+H[:,0,0]*H[:,1,1]-H[:,0,1]*H[:,1,0])
            maximum_trace_difference = max(maximum_trace_difference, float(abs(trace-direct).max()))
            volume_sign_disagreements += int(np.count_nonzero(np.sign(trace)!=np.sign(direct)))
            for h in thresholds:
                near_zero_volume[str(h)] += int(np.count_nonzero((abs(trace)<h) & (d>.01)))
                near_zero[str(h)] += int(np.count_nonzero((abs(base) < h) & (d[:, None] > .01)))
            for variable in ['ux', 'uy']:
                delta = np.zeros_like(H)
                delta[:, ['ux', 'uy'].index(variable), :] = np.einsum(
                    'en,enj->ej', directions[variable][conn], Gx)
                for h in steps:
                    plus, minus = strains(H + h * delta), strains(H - h * delta)
                    crossing = np.any((np.sign(plus) != np.sign(base)) |
                                      (np.sign(minus) != np.sign(base)), axis=1)
                    record = records[variable, h]
                    record['crossing_points'] += int(np.count_nonzero(crossing))
                    record['crossing_points_damage_above_0p01'] += int(np.count_nonzero(crossing & (d > .01)))
                    record['crossed_stiffness_contrast_measure'] += float(weight @ (contrast * crossing))
                    volume_cross = (np.sign(plus.sum(axis=1))!=np.sign(trace)) | (np.sign(minus.sum(axis=1))!=np.sign(trace))
                    for collection, selected in [(volume_records, volume_cross), (union_records, crossing | volume_cross)]:
                        row = collection[variable,h]
                        row['crossing_points'] += int(np.count_nonzero(selected))
                        row['crossing_points_damage_above_0p01'] += int(np.count_nonzero(selected & (d>.01)))
                        row['crossed_stiffness_contrast_measure'] += float(weight @ (contrast * selected))
    for record in [*records.values(), *volume_records.values(), *union_records.values()]:
        record['fraction_of_stiffness_contrast_measure_crossed'] = (
            record['crossed_stiffness_contrast_measure'] / contrast_measure)
    result = dict(scope=__doc__, analysis_completed=True,
        nonlinear_state_index=int(iterations[-1][0]), state_residual=float(iterations[-1][1]),
        jacobian_call=6, initial_scaling_jacobian_counted=True,
        correction='Jacobian call6 is at nonlinear state4; the initial scaling Jacobian is also counted.',
        monitored_vectors=len(matches), physical_dofs=len(last),
        original_and_probe_initial_field_errors=initial_field_errors,
        initial_monitor_vector_field_errors=vector_field_errors,
        bounded_damage_direction_identifies_last_vector=True,
        damage_range=[float(D.min()), float(D.max())], minimum_J=minimum_J,
        quadrature_points=len(conn) * 16, reference_measure=total_measure,
        stiffness_contrast_measure=contrast_measure,
        damaged_region_inplane_strains_near_zero=near_zero,
        volumetric_crossings=list(volume_records.values()),
        all_split_crossings=list(union_records.values()),
        damaged_region_volumetric_strains_near_zero=near_zero_volume,
        direct_and_spectral_logJ_sign_disagreements=volume_sign_disagreements,
        maximum_direct_and_spectral_logJ_difference=maximum_trace_difference,
        crossings=list(records.values()), constant_out_of_plane_zero_strain_excluded=True,
        material_law_changed=False, stagnation_cause_proved=False,
        full_matrix_certified=False, physical_equilibrium_qualified=False,
        bindings={str(p): sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output, flush=True)
    print('state', result['nonlinear_state_index'], 'Jmin', minimum_J, 'near zero', near_zero, flush=True)
    for record in volume_records.values():
        print(record, flush=True)


if __name__ == '__main__':
    main()
