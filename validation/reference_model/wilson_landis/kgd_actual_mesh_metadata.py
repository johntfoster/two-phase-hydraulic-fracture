"""Measure KGD mesh counts and check declared Cartesian core coordinates."""
from pathlib import Path
import hashlib
import numpy as np
from netCDF4 import Dataset
from quad9_reference_lookup import read_quad9_mesh
from rectangular_core_lookup import RectangularCore


def measured_metadata(parameters, prepared_field=None):
    mesh = Path(parameters['reference_mesh_runtime_path'])
    points, cells = read_quad9_mesh(mesh)
    assert np.unique(cells).size == len(points)
    core = RectangularCore(points[cells], parameters['core_half_width'], parameters['core_height'])
    for actual, declared in [(core.x, parameters['core_x_edges']), (core.y, parameters['core_y_edges'])]:
        np.testing.assert_allclose(actual, declared, rtol=0, atol=1e-10)
    if prepared_field is not None:
        with Dataset(prepared_field) as fields:
            assert fields['connect1'].elem_type == 'QUAD9'
            assert fields['connect1'].shape == cells.shape
            assert len(fields['coordx']) == len(points)
    updates = dict(bulk_cells=len(cells), mesh_nodes=len(points), core_elements=len(core.elements),
        reference_mesh_sha256=hashlib.sha256(mesh.read_bytes()).hexdigest(),
        mesh_counts_measured_from_file=True)
    return dict(parameters=updates, inherited_bulk_cells=parameters.get('bulk_cells'),
        inherited_count_agreed=parameters.get('bulk_cells') == len(cells),
        declared_core_edges_verified=True, prepared_field_counts_verified=prepared_field is not None,
        physical_input_bytes_changed=False)


def dependencies():
    root = Path(__file__).resolve().parent
    return [Path(__file__), root/'quad9_reference_lookup.py', root/'rectangular_core_lookup.py',
        root.parent/'transverse_mesh.py']
