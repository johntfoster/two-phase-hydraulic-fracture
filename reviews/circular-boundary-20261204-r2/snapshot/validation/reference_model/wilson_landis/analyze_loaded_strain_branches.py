"""Measure strain sign crossings under exported loaded-state directions."""
from pathlib import Path
import csv
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from integration_rule import rule
from verify_fracture_transport import shapes


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def branches(F):
    eigenvalues = np.linalg.eigvalsh(np.swapaxes(F, -2, -1)@F)
    assert np.min(eigenvalues) > 0 and np.min(np.linalg.det(F)) > 0
    return np.column_stack([.5*np.log(eigenvalues), np.log(np.linalg.det(F))])


def main():
    case = 'kgd-lobatto7-jacobian-direction-branches'
    root = Path('validation/evidence/reference-model')
    receipt = root/(case+'.json')
    run = json.loads(receipt.read_text())
    assert run['diagnostic_completed'] and len(run['mapped_libraries']) == 4
    assert run['initial_nodal_field_continuity_defect'] == 0
    assert all(digest(p) == h for p, h in run['sha256'].items())
    exodus = Path('build/reference-model/wilson-landis')/(case+'.e')
    with Dataset(exodus) as mesh:
        names = list(chartostring(mesh['name_nod_var'][:]))
        xy = np.array([mesh['coordx'][:], mesh['coordy'][:]]).T
        conn = np.asarray(mesh['connect1'][:])-1
        ids = np.asarray(mesh['node_num_map'][:])-1
        u = np.stack([np.asarray(mesh[f'vals_nod_var{names.index(v)+1}'][0])
                      for v in ['ux', 'uy']], axis=-1)
        damage = np.asarray(mesh[f'vals_nod_var{names.index("d")+1}'][0])
    node_index = {int(v): i for i, v in enumerate(ids)}
    assert len(node_index) == len(xy)
    widths = np.ptp(xy[conn[:, :4]], axis=1)
    areas = widths.prod(axis=1)
    bindings = {str(receipt): digest(receipt), str(exodus): digest(exodus)}
    directions = {}
    for variable in ['ux', 'uy']:
        values = np.full(len(xy), np.nan)
        for rank in range(4):
            path = Path('.agent-runtime')/(case+f'-direction.{variable}.{rank}.csv')
            bindings[str(path)] = digest(path)
            for row in csv.DictReader(path.open()):
                index = node_index[int(row['node_id'])]
                assert np.isnan(values[index]), 'Exported nodal ownership overlaps'
                assert np.max(abs(xy[index]-[float(row['x']), float(row['y'])])) < 1e-13
                assert float(row['z']) == 0
                values[index] = float(row['direction'])
        assert np.all(np.isfinite(values)) and abs(max(abs(values))-1) < 1e-14
        directions[variable] = values
    # A zero principal strain crosses under a normal perturbation, while
    # the positive other strain and positive volumetric trace do not.
    base = np.diag([1., 1.001])[None]
    perturbation = np.diag([.1, 0.])[None]
    control = np.sign(branches(base+1e-8*perturbation)) != np.sign(branches(base-1e-8*perturbation))
    assert control.tolist() == [[True, False, False]]
    increments = sorted({float(r['step']) for r in run['rows']}, reverse=True)
    records = {(variable, h): dict(column=variable, increment=h, crossing_points=0,
        crossings_by_branch=[0, 0, 0], reference_volume_with_crossings=0.,
        degradation_weighted_crossing_volume=0., maximum_damage_at_crossing=0.,
        crossings_at_damage_above_0p1=0, elements=set())
        for variable in directions for h in increments}
    nodes, weights = rule('ELEVENTH', 'GAUSS_LOBATTO')
    total_points = 0
    for x, wx in zip(nodes, weights):
        for y, wy in zip(nodes, weights):
            _, g2, q1, _ = shapes(x, y, 2.)
            gradient = g2[None]*2/widths[:, None, :]
            F = np.eye(2)[None]+np.einsum('eai,eaj->eij', u[conn], gradient)
            d = damage[conn[:, :4]]@q1
            degradation = 1.01*(-np.expm1(np.log(.01/1.01)*(1-d)**2))
            assert d.min() >= -1e-12 and d.max() <= 1+1e-12
            weight = areas*wx*wy/4
            total_points += len(conn)
            for variable, values in directions.items():
                increment_F = np.zeros_like(F)
                increment_F[:, ['ux', 'uy'].index(variable), :] = np.einsum('ea,eaj->ej', values[conn], gradient)
                for h in increments:
                    crossing = np.sign(branches(F+h*increment_F)) != np.sign(branches(F-h*increment_F))
                    any_crossing = np.any(crossing, axis=1)
                    row = records[variable, h]
                    row['crossing_points'] += int(any_crossing.sum())
                    row['crossings_by_branch'] = list(np.array(row['crossings_by_branch'])+crossing.sum(axis=0))
                    row['reference_volume_with_crossings'] += float(weight[any_crossing].sum())
                    row['degradation_weighted_crossing_volume'] += float((weight*(1-degradation))[any_crossing].sum())
                    row['crossings_at_damage_above_0p1'] += int(np.sum(any_crossing & (d > .1)))
                    if any_crossing.any():
                        row['maximum_damage_at_crossing'] = max(row['maximum_damage_at_crossing'], float(d[any_crossing].max()))
                        row['elements'].update(map(int, np.flatnonzero(any_crossing)))
    result_rows = []
    for row in records.values():
        row['elements_with_crossings'] = len(row.pop('elements'))
        row['crossings_by_branch'] = list(map(int, row['crossings_by_branch']))
        row['fraction_of_quadrature_samples_with_crossings'] = row['crossing_points']/total_points
        result_rows.append(row)
    for path in [Path(__file__), Path('validation/reference_model/integration_rule.py'),
                 Path('validation/reference_model/verify_fracture_transport.py')]:
        bindings[str(path)] = digest(path)
    target = root/'kgd-loaded-strain-branch-analysis.json'
    assert not target.exists()
    target.write_text(json.dumps(dict(scope='Exact exported directions and restored Q2 field, '
        'numpy principal-strain and log-volume sign checks at recorded Lobatto7 volume points. '
        'A crossing is not a causal attribution of the assembled tangent difference; '
        'principal strains close to zero also have floating-point sign uncertainty.',
        branches=['minimum in-plane principal logarithmic strain', 'maximum in-plane principal logarithmic strain',
                  'log volume ratio'], total_quadrature_samples=total_points,
        plane_strain_qualification='The identically zero out-of-plane strain is omitted because the perturbations remain in-plane.',
        exact_diagonal_control_passed=True, measurements=result_rows, source_sha256=bindings), indent=2)+'\n')
    print(json.dumps(result_rows, indent=2))


if __name__ == '__main__':
    main()
