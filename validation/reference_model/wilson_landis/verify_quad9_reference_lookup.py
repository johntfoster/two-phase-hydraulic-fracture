"""Qualify full-extent trace lookup without changing the hydraulic solution."""
from pathlib import Path
import hashlib
import json
import numpy as np
from quad9_reference_lookup import Quad9ReferenceLookup, read_quad9_mesh
from rectangular_core_lookup import RectangularCore
from circular_kgd_fields import Fields, basis
from circular_mesh import shape


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    record = json.loads(Path(path).read_text())
    for source, digest in record['bindings'].items():
        assert sha(source) == digest, source
    return record


def main():
    evidence = Path('validation/evidence/reference-model')
    output = evidence/'quad9-extended-reference-lookup-controls-r1.json'
    assert not output.exists()
    paths = [Path(__file__), *[Path(__file__).with_name(name+'.py') for name in
        ['quad9_reference_lookup', 'rectangular_core_lookup', 'circular_kgd_fields', 'circular_mesh']],
        *[Path(__file__).resolve().parents[1]/(name+'.py') for name in
        ['conditioned_opening_geometry', 'transverse_mesh']], Path(__file__).with_name('opening_geometry.py')]
    records = []
    for spacing in ['0p5', '0p2']:
        plan_path = evidence/f'KGD-target25-core40-h{spacing}-geometry-plan-r1-input.json'
        plan = checked(plan_path)
        mesh = Path(plan['parameters']['reference_mesh_runtime_path'])
        points, cells = read_quad9_mesh(mesh)
        X = points[cells]
        reader = Quad9ReferenceLookup(X, 40., 4.)
        x = np.tile(np.linspace(0, 100, 101), 4)
        y = np.repeat([.5, 1., 2., 4.], 101)
        ids, xi, eta = reader.locate(x, y)
        N = basis(xi, eta)[0]
        reconstructed = np.einsum('en,eni->ei', N, X[ids])
        geometry_error = float(np.max(abs(reconstructed-np.column_stack([x, y]))))
        affine_nodes = .003*X[:, :, 0]-.002*X[:, :, 1]+.01
        affine = np.einsum('en,en->e', N, affine_nodes[ids])
        affine_error = float(np.max(abs(affine-(.003*x-.002*y+.01))))
        assert geometry_error < 1e-9 and affine_error < 5e-11
        assert int(np.sum(x > 40)) > 0
        inverses = []
        for eid in np.linspace(plan['core_elements'], len(cells)-1, 24, dtype=int):
            point = shape(.23, -.31)[0]@X[eid]
            found, a, b = reader.locate(*point)
            assert int(found) == eid
            error = float(max(abs(a-.23), abs(b+.31)))
            assert error < 1e-9
            inverses.append(error)
        records.append(dict(spacing=plan['parameters']['spacing'], full_x_extent=[0., 100.],
            Cartesian_core_width=40., reconstructed_position_error=geometry_error,
            affine_field_error=affine_error, curved_cell_inverse_maximum_error=max(inverses),
            queries_outside_Cartesian_core=int(np.sum(x > 40))))
        paths += [plan_path, mesh]

    reference = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1],
        [0, -1], [1, 0], [0, 1], [-1, 0], [0, 0]], float)
    core = (reference+1)/2
    warped = np.column_stack([3+reference[:, 0],
        2+reference[:, 1]+.6*(1-reference[:, 0]**2)+.3*reference[:, 0]])
    point = shape(.25, .99)[0]@warped
    assert point[1] > warped[:, 1].max(), 'Control must leave the nodal bounding box.'
    found, xi, eta = Quad9ReferenceLookup(np.array([core, warped]), 1., 1.).locate(*point)
    assert int(found) == 1 and max(abs(xi-.25), abs(eta-.99)) < 1e-10
    grid = np.array([core+[i, j] for j in range(2) for i in range(2)])
    reader = Quad9ReferenceLookup(grid, 1., 1.)
    ids, _, _ = reader.locate([1.5, 1.], [1., 1.5])
    np.testing.assert_array_equal(ids, [3, 3])
    assert np.array_equal((np.arange(4)+1)[ids], [4, 4])
    rejected = 0
    for point in [(float('nan'), 1.), (-1., 1.), (1., -1.), (100., 100.)]:
        try:
            reader.locate(*point)
        except ValueError:
            rejected += 1
    assert rejected == 4

    case = 'KGD-constraint-profile-range-mpi4-t0p51002-r2'
    summary_path = evidence/(case+'-constraint-audits-r3-execution.json')
    summary = checked(summary_path)
    assert summary['passed']
    f = Fields(case)
    original = RectangularCore(f.X, 120., 4.)
    extended = Quad9ReferenceLookup(f.X, 40., 4.)
    x = np.tile(np.linspace(0, 100, 801), 4)
    y = np.repeat([.5, 1., 2., 4.], 801)
    selections = [reader.locate(x, y) for reader in [original, extended]]
    maximum = 0.
    for k in [0, 37, len(f.times)-1]:
        values = []
        for ids, xi, eta in selections:
            N = basis(xi, eta)[0]
            values.append(np.einsum('en,eni->ei', N, f.u[k, ids]))
        maximum = max(maximum, float(np.max(abs(values[0]-values[1])))/f.p['opening_scale'])
    assert maximum < 1e-12
    paths += [summary_path, f.receipt_path, f.exodus]
    result = dict(scope=__doc__, passed=True, generated_geometry_controls=records,
        Bernstein_bounds_retain_between_node_curved_extremum=True,
        explicit_unaveraged_cell_trace_control=True, malformed_queries_rejected=rejected,
        source_saved_field_case=case, source_saved_states=[0, 37, len(f.times)-1],
        source_displacement_trace_normalized_maximum_difference=maximum,
        source_pressure_trace_parity_claimed=False,
        solution_time_states_interpolated=False, candidate_hydraulic_solution_verified=False,
        complete_figure_agreement_verified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, records, maximum)


if __name__ == '__main__':
    main()
