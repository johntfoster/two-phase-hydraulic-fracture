"""Check the imported initial guess against the source Q2 field independently.

The two Cartesian grids share every tangential nodal coordinate. Reconstruct
the source's quadratic normal restriction at every target node, including
nodes that were not source nodes. Retain a linear-interpolation control.
"""
from pathlib import Path
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    source = 'moving-water-normal106-traction-free-preparation-r1-prepare'
    target = 'moving-water-normal8-candidate-traction-free-preparation-r1-prepare'
    paths = [Path(__file__)]
    rows = []
    for case, state in [(source, -1), (target, 0)]:
        receipt = E / (case + '.json')
        run = checked(receipt)
        assert run['all_ranks_library_verified']
        exodus = Path('build/reference-model') / (case + '.e')
        assert sha(exodus) == run['bindings'][str(exodus)]
        with Dataset(exodus) as f:
            points = np.column_stack([f['coordx'][:], f['coordy'][:]])
            names = list(chartostring(f['name_nod_var'][:]))
            u = np.stack([f['vals_nod_var' + str(names.index(v) + 1)][state]
                          for v in ['ux', 'uy']], axis=-1)
            conn = np.asarray(f['connect1'][:], int) - 1
        rows.append((points, u, conn))
        paths.extend([receipt, exodus])
    old, new = rows
    xx, ix = np.unique(old[0][:, 0], return_inverse=True)
    yy, iy = np.unique(old[0][:, 1], return_inverse=True)
    assert len(xx) * len(yy) == len(old[0])
    table = np.full((len(yy), len(xx), 2), np.nan)
    table[iy, ix] = old[1]
    assert np.isfinite(table).all()
    edges = np.unique(old[0][old[2][:, :4], 1])
    j = np.clip(np.searchsorted(edges, new[0][:, 1], side='right') - 1, 0, len(edges) - 2)
    z = 2 * (new[0][:, 1] - edges[j]) / (edges[j + 1] - edges[j]) - 1
    col = np.searchsorted(xx, new[0][:, 0])
    np.testing.assert_array_equal(xx[col], new[0][:, 0])
    lo, hi = np.searchsorted(yy, edges[j]), np.searchsorted(yy, edges[j + 1])
    mid = np.searchsorted(yy, (edges[j] + edges[j + 1]) / 2)
    np.testing.assert_allclose(yy[mid], (edges[j] + edges[j + 1]) / 2, rtol=0, atol=1e-14)
    q2 = (table[lo, col] * (z * (z - 1) / 2)[:, None] +
          table[mid, col] * (1 - z * z)[:, None] +
          table[hi, col] * (z * (z + 1) / 2)[:, None])
    q1 = table[lo, col] * ((1 - z) / 2)[:, None] + table[hi, col] * ((1 + z) / 2)[:, None]
    error = np.max(abs(new[1] - q2), axis=0)
    linear_difference = np.max(abs(new[1] - q1), axis=0)
    assert np.all(error < 2e-11)
    output = E / 'moving-water-nested-quadratic-initial-guess-r1.json'
    assert not output.exists()
    output.write_text(json.dumps(dict(passed=True, scope=__doc__, source_case=source,
        target_case=target, target_nodes=len(new[0]),
        target_nodes_outside_source_normal_nodes=int((~np.isin(new[0][:, 1], yy)).sum()),
        maximum_Q2_restriction_errors=error.tolist(),
        maximum_linear_normal_interpolation_differences=linear_difference.tolist(),
        actual_import_preserves_quadratic_displacement=True,
        lower_order_initial_guess_defect_demonstrated=False,
        static_equilibrium_or_opening_qualified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, error.tolist(), flush=True)


if __name__ == '__main__':
    main()
