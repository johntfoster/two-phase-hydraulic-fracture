"""Insert a nested initialization grid without changing the final opening mesh.

Retain every qualified parent edge and every third final normal edge. This
changes the initialization path, not material data or the final target.
"""
from pathlib import Path
import json
import sys

import numpy as np
from netCDF4 import Dataset
from nested_opening_mesh import write_grid
from transverse_mesh import rectangular_layout
sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    parent = 'moving-water-normal106-traction-free-preparation-r1-prepare'
    final = 'moving-water-normal8-candidate-traction-free-preparation-r1-prepare'
    paths = [Path(__file__), Path(__file__).with_name('nested_opening_mesh.py'),
             Path(__file__).with_name('transverse_mesh.py')]
    layouts = []
    for case in [parent, final]:
        path = E / (case + '.json')
        run = checked(path)
        assert run['all_ranks_library_verified']
        exodus = Path('build/reference-model') / (case + '.e')
        assert sha(exodus) == run['bindings'][str(exodus)]
        with Dataset(exodus) as f:
            conn = np.asarray(f['connect1'][:], int) - 1
            points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        layouts.append(rectangular_layout(points[conn]))
        paths.extend([path, exodus])
    eq = E / 'moving-water-normal106-traction-free-preparation-r1-equilibrium-r1.json'
    domain = E / 'moving-water-normal106-traction-free-preparation-r1-domain-r1.json'
    assert checked(eq)['passed'] and checked(domain)['passed']
    paths.extend([eq, domain])
    old, target = layouts
    np.testing.assert_array_equal(old['x_edges'], target['x_edges'])
    assert np.all(np.isin(old['y_edges'], target['y_edges']))
    y = np.unique(np.r_[old['y_edges'], target['y_edges'][::3], target['y_edges'][-1]])
    assert np.all(np.isin(old['y_edges'], y)) and np.all(np.isin(y, target['y_edges']))
    for value in [0, 2.25, 2.875, 3, 3.125, 3.75, 6]:
        assert np.min(abs(y - value)) < 1e-12
    root = Path('build/reference-model/moving-water-normal-bridge3-mesh-r1')
    assert not root.exists()
    root.mkdir()
    mesh = root / 'bridge3.msh'
    cells = write_grid(mesh, old['x_edges'], y)
    assert 12384 < cells < 65376
    paths.append(mesh)
    output = E / 'moving-water-normal-bridge3-mesh-r1.json'
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, all_levels_nested=True,
        parent_case=parent, final_candidate_case=final, final_candidate_geometry_unchanged=True,
        tangential_edges_unchanged=True, source_support_edges_retained=True,
        parent_normal_cells=len(old['y_edges']) - 1, bridge_normal_cells=len(y) - 1,
        final_normal_cells=len(target['y_edges']) - 1,
        records=[dict(level=3, mesh=str(mesh), mesh_sha256=sha(mesh), elements=cells,
                      normal_cells=len(y) - 1, all_parent_edges_retained=True)],
        physical_current_opening_counts_verified=False, equilibrium_or_flow_verified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output, cells, flush=True)


if __name__ == '__main__':
    main()
