"""Stage full-profile circular KGD meshes without claiming coupled verification.

The journal Figure 7 shows approximate half-lengths25,50,75 and x/ell0 up to100.
Figure 6 uses h=ell0/5 near the crack. Candidate radii and core extent are
explicit numerical choices, not reported source-domain dimensions.
"""
from pathlib import Path
from types import SimpleNamespace
import argparse
import hashlib
import json

import numpy as np
from circular_kgd import decks, render
from circular_kgd_fields import basis
from kgd_reference import toughness_solution
from kgd import parameters


def geometry(points, cells, boundary, radius):
    X = points[cells]; minimum = float('inf'); area = 0.
    q, weights = np.polynomial.legendre.leggauss(9)
    for xi, wx in zip(q, weights):
        for eta, wy in zip(q, weights):
            _, G, _, _ = [v[0] for v in basis(xi, eta)]
            det = np.linalg.det(np.einsum('eni,nj->eij', X, G))
            minimum = min(minimum, float(det.min())); area += wx*wy*float(det.sum())
    edges = {}
    for ids in cells:
        for a, b, m in [(0,1,4),(1,2,5),(2,3,6),(3,0,7)]:
            edges.setdefault(tuple(sorted((int(ids[a]),int(ids[b])))), []).append(int(ids[m]))
    conforming = all(len(v) in (1,2) and len(set(v)) == 1 for v in edges.values())
    exterior = {tuple(sorted((ids[0]-1,ids[1]-1))) for _, ids in boundary}
    coverage = exterior == {k for k,v in edges.items() if len(v) == 1}
    arcs = points[np.array([ids for tag,ids in boundary if tag == 4])-1]
    radial_error = 0.
    for z in np.linspace(-1, 1, 101):
        N = np.array([z*(z-1)/2,z*(z+1)/2,1-z*z])
        radial_error = max(radial_error, float(np.max(abs(np.linalg.norm(N@arcs,axis=-1)-radius))))
    return dict(minimum_sampled_reference_jacobian=minimum,
                relative_area_error=abs(area/(np.pi*radius*radius/4)-1),
                relative_outer_radius_error=radial_error/radius,
                conforming_shared_midsides=conforming, complete_boundary_coverage=coverage)


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--name', required=True)
    args = parser.parse_args(); root = Path('build/reference-model/wilson-landis')/args.name
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not root.exists() and not output.exists(); root.mkdir(parents=True)
    p = parameters('toughness'); max_length = float(toughness_solution(3.5,p)['length'])
    records = []; paths = [Path(__file__)]
    # Same finite law and published matched-flow specialization in every case.
    for h, radius in [(.5,160.),(.2,160.),(.2,320.)]:
        runtime = root/f'h{h:g}-R{radius:g}'; runtime.mkdir()
        a = SimpleNamespace(opening_scale=.01, dt=1e-5, end=6., dtmax=.001,
            half_width=120., spacing=h, radius=radius, radial_cells=24, modes=4,
            darcy_exponent=8, regime='viscosity', porosity=.001, biot=.01,
            permeability=1e-12, exterior_bulk='drained', time_stepper='adaptive',
            nl_abs_tol=1e-12, nl_rel_tol=1e-11)
        parts, tail, model = decks(runtime,a)
        # Loading ICs are installed only after a completed same-library preparation.
        proposal = runtime/'loading-template-not-executable.i'; proposal.write_text(render(parts,tail))
        # Read the generated Gmsh mesh independently, without regenerating it.
        lines = (runtime/'disk.msh').read_text().splitlines(); k = lines.index('$Nodes')
        count = int(lines[k+1]); points = np.array([[float(v) for v in s.split()[1:3]] for s in lines[k+2:k+2+count]])
        k = lines.index('$Elements'); entries = [s.split() for s in lines[k+2:k+2+int(lines[k+1])]]
        cells = np.array([[int(v)-1 for v in row[5:]] for row in entries if row[1] == '10'])
        boundary = [(int(row[3]),[int(v) for v in row[5:]]) for row in entries if row[1] == '8']
        result = geometry(points,cells,boundary,radius)
        passed = bool(result['minimum_sampled_reference_jacobian'] > 0
            and result['relative_area_error'] < 1e-4 and result['relative_outer_radius_error'] < 1e-4
            and result['conforming_shared_midsides'] and result['complete_boundary_coverage'])
        vertices = len(np.unique(cells[:,:4])); outer_faces = sum(tag == 4 for tag,_ in boundary)
        records.append(dict(spacing=h,radius=radius,core_half_width=120.,core_height=4.,
            radial_layers=24,geometry_passed=passed,geometry=result,bulk_cells=len(cells),nodes=len(points),
            approximate_nonlinear_dofs=4*len(points)+2*vertices+len(cells)+outer_faces+10,
            target_profile_half_lengths=[25.,50.,75.],source_plot_x_extent=100.,source_viscosity_volume_end=6.,source_toughness_volume_end=3.5,
            inviscid_reference_length_at_volume3p5=max_length,
            minimum_core_margin_beyond_reference_tip=120.-max_length,
            model_parameters=model,prepared_equilibrium_available=False,coupled_flow_verified=False))
        paths.extend(sorted(runtime.glob('*')))
    paths += [Path(__file__).with_name(n+'.py') for n in
              ['circular_kgd','circular_kgd_fields','rectangular_circular_mesh','kgd','kgd_reference']]
    result = dict(scope=__doc__,geometry_passed=all(r['geometry_passed'] for r in records),records=records,
        source_reported_near_crack_spacing=.2,phase_field_length_ell0=1.,
        numerical_domain_choices_are_not_source_reported_dimensions=True,
        loading_templates_require_verified_preparation_transfer=True,
        approximation_warning='The inviscid reference is a domain-coverage estimate, not a bound on viscous or finite phase-field propagation.',
        full_source_figure_recovery='outstanding',opening_resolution_item9='separate outstanding physical-viscosity gate',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,result['geometry_passed'],flush=True)
    assert result['geometry_passed']


if __name__ == '__main__':
    main()
