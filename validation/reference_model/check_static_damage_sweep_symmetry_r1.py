"""Measure reflection parity of the actual fine-mesh damage update.

This diagnoses a numerical initializer path. It neither certifies stability
nor authorizes accepting an unconverged state or suppressing a physical mode.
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
    os.sched_setaffinity(0, {4})
    E = Path('validation/evidence/reference-model')
    cases = ['moving-water-normal8-staggered-mechanics-r1',
             'moving-water-normal8-second-sweep-mechanics-r1']
    states, paths = [], [Path(__file__)]
    for case in cases:
        receipt = E / (case + '.json')
        run = checked(receipt)
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        field = Path('build/reference-model') / (case + '.e')
        assert sha(field) == run['bindings'][str(field)]
        with Dataset(field) as f:
            points = np.column_stack([f['coordx'][:], f['coordy'][:]])
            conn = np.asarray(f['connect1'][:], int) - 1
            names = list(chartostring(f['name_nod_var'][:]))
            damage = np.asarray(f['vals_nod_var' + str(names.index('d') + 1)][-1])
        if states:
            np.testing.assert_array_equal(points, states[0]['points'])
            np.testing.assert_array_equal(conn, states[0]['conn'])
        states.append(dict(points=points, conn=conn, damage=damage))
        paths += [receipt, field]
    vertices = np.unique(conn[:, :4])
    lookup = {tuple(np.round(points[i], 12)): i for i in vertices}
    assert len(lookup) == len(vertices)
    center = .5 * (points.min(axis=0) + points.max(axis=0))
    np.testing.assert_array_equal(center, [3., 3.])
    change = states[1]['damage'] - states[0]['damage']
    q, w = np.polynomial.legendre.leggauss(3)

    def norm2(values):
        result = 0.
        for xi, wx in zip(q, w):
            for eta, wy in zip(q, w):
                _, G, P, _ = [v[0] for v in basis(xi, eta)]
                jac = np.einsum('eni,nj->eij', points[conn], G)
                value = values[conn[:, :4]] @ P
                result += float((wx * wy * np.linalg.det(jac)) @ (value * value))
        return result

    total = norm2(change)
    assert total > 0
    records = []
    for label, axes in [('x', [0]), ('y', [1]), ('both', [0, 1])]:
        reflected = points[vertices].copy()
        reflected[:, axes] = 2 * center[axes] - reflected[:, axes]
        ids = np.asarray([lookup[tuple(np.round(point, 12))] for point in reflected])
        coordinate_error = float(np.max(abs(points[ids] - reflected)))
        assert coordinate_error < 1e-12
        mirror = np.zeros_like(change)
        mirror[vertices] = change[ids]
        even, odd = .5 * (change + mirror), .5 * (change - mirror)
        even2, odd2 = norm2(even), norm2(odd)
        records.append(dict(reflection=label, paired_Q1_vertices=len(vertices),
            maximum_coordinate_pairing_error=coordinate_error,
            even_update_squared_L2_fraction=even2 / total,
            odd_update_squared_L2_fraction=odd2 / total,
            decomposition_relative_error=abs((even2 + odd2) / total - 1),
            state_reflection_maximum_errors=[float(np.max(abs(s['damage'][vertices] - s['damage'][ids])))
                                             for s in states]))
    output = E / 'moving-water-static-damage-sweep-symmetry-r1.json'
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, diagnostic_completed=True,
        cases=cases, reference_center=center.tolist(), update_squared_reference_L2=total,
        records=records, physical_initialization_qualified=False,
        physical_symmetry_constraints_changed=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output, records, flush=True)


if __name__ == '__main__':
    main()
