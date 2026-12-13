"""Prepare a shorter Cartesian mesh core inside the unchanged quarter disk.

This is an input/geometry cost candidate. It preserves the physical data and
local core spacing, but coarsens part of the outer mesh. Its own equilibrium,
matched loading comparisons and complete profile sampling remain required.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import numpy as np
from graded_circular_core import quarter_disk_axes
from stage_full_kgd_domains import geometry


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--half-width', type=float, required=True)
    parser.add_argument('--target-half-length', type=float, required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    source = evidence/(args.source+'.json')
    run = json.loads(source.read_text())
    assert run['exit_code'] == 0 and run['all_ranks_library_verified'] and run['library_unchanged']
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    p = run['parameters']
    assert p['stage'] == 'mechanical_preparation' and p['beta_s'] == 0
    assert p['material_interface'] == 'one_solid_s_g_w'
    assert p['initial_half_length'] < args.target_half_length < args.half_width < p['core_half_width']
    intervals = round(args.half_width/p['spacing'])
    assert abs(intervals*p['spacing']-args.half_width) < 1e-12
    runtime = Path('.agent-runtime/reference-model/wilson-landis')/args.name
    runtime.mkdir(exist_ok=False)
    source_mesh = Path(p['reference_mesh_runtime_path'])
    reproduction = runtime/'source-reproduction.msh'
    source_points, source_cells, source_boundary = quarter_disk_axes(reproduction,
        p['core_x_edges'], p['core_y_edges'], p['radius'], p['radial_cells'])
    assert sha(reproduction) == sha(source_mesh)
    x = np.linspace(0, args.half_width, intervals+1)
    y = np.asarray(p['core_y_edges'], float)
    mesh = runtime/'disk.msh'
    points, cells, boundary = quarter_disk_axes(mesh, x, y, p['radius'], p['radial_cells'])
    metrics = geometry(points, cells, boundary, p['radius'])
    assert metrics['minimum_sampled_reference_jacobian'] > 0
    assert metrics['relative_area_error'] < 1e-4 and metrics['relative_outer_radius_error'] < 1e-4
    assert metrics['conforming_shared_midsides'] and metrics['complete_boundary_coverage']
    # Match complete Q2 node coordinates, including their local ordering.
    # No source solution is copied or interpolated.
    source_core_count = (len(p['core_x_edges'])-1)*(len(y)-1)
    core_count = intervals*(len(y)-1)
    source_geometry = {tuple(row.ravel()) for row in source_points[source_cells[:source_core_count]]}
    assert all(tuple(row.ravel()) in source_geometry for row in points[cells[:core_count]])
    source_deck = Path(run['command'][run['command'].index('-i')+1])
    old = source_deck.read_text()
    match = re.search(r'^    file = (.+)$', old, re.M)
    assert match and Path(match[1]).resolve() == source_mesh.resolve()
    text = old[:match.start(1)]+str(mesh.resolve())+old[match.end(1):]
    assert text.replace(str(mesh.resolve()), match[1]) == old
    deck = runtime/'prepare.i'
    deck.write_text(text)
    parameters = dict(p, name=args.name, core_half_width=args.half_width,
        core_x_edges=x.tolist(), reference_mesh_runtime_path=str(mesh))
    counts = []
    for pts, con, faces in [(source_points, source_cells, source_boundary), (points, cells, boundary)]:
        vertices = len(np.unique(con[:, :4]))
        exterior = sum(tag == 4 for tag, _ in faces)
        counts.append(dict(bulk_elements=len(con), nodes=len(pts), outer_faces=exterior,
            approximate_loading_nonlinear_dofs=4*len(pts)+2*vertices+len(con)+exterior+10))
    paths = [Path(__file__), source, source_deck, source_mesh, reproduction, mesh, deck,
        *[Path(__file__).with_name(name+'.py') for name in
          ['graded_circular_core', 'stage_full_kgd_domains', 'circular_kgd_fields']]]
    result = dict(scope=__doc__, input_and_geometry_preflight_passed=True,
        application_executed=False, parameters=parameters, deck=str(deck),
        source_preparation=args.source, exact_source_mesh_reproduced=True,
        common_Cartesian_Q2_cells_identical=True,
        only_preparation_input_change='Mesh file; material, quadrature, boundary conditions and solver retained',
        source_field_used_as_initial_guess=False, source_solution_transferred=False,
        bulk_elements=len(cells), nodes=len(points), core_elements=core_count,
        outer_faces=counts[1]['outer_faces'], geometry=metrics,
        source_counts=counts[0], candidate_counts=counts[1],
        approximate_loading_dof_ratio=counts[1]['approximate_loading_nonlinear_dofs']/counts[0]['approximate_loading_nonlinear_dofs'],
        target_profile_half_length=args.target_half_length,
        core_margin_beyond_target=args.half_width-args.target_half_length,
        full_published_profile_x_extent=100.,
        sampling_outside_core_requires_qualification=args.half_width < 100.,
        smaller_mesh_core_is_not_a_smaller_physical_radius=True,
        coupled_outer_mesh_error_verified=False, timing_speedup_verified=False,
        own_equilibrium_and_domain_audits_required=True,
        hydraulic_loading_qualified=False, spatial_convergence_established=False,
        required_before_use=['Own same-library equilibrium and original domain/work audits',
            'Matched startup and growth comparisons against the existing longer-core mesh',
            'Qualified profile sampling over the full published x extent, including the curved outer mesh'],
        bindings={str(path):sha(path) for path in paths})
    output = evidence/(args.name+'-input.json')
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, counts, result['approximate_loading_dof_ratio'])


if __name__ == '__main__':
    main()
