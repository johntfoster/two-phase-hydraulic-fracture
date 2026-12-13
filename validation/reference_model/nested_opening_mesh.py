"""Nested reference subdivision selected from a measured current opening candidate.

All parent edges and source-support faces are preserved. Predicted counts use
exact restriction of the parent's Q2 current map, not a prescribed aperture.
They remain geometry predictions until the target coupled fields are verified.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np

from diagnose_static_mesh_transfer import read
from transverse_mesh import rectangular_layout
sys.path.insert(0, str(Path(__file__).parent/'wilson_landis'))
from circular_mesh import shape
from opening_geometry import mesh_section


LOCAL = [(-1,-1),(1,-1),(1,1),(-1,1),(0,-1),(1,0),(0,1),(-1,0),(0,0)]


def restricted_cells(parent_cells, factor):
    result = []
    for cell in parent_cells:
        edges = np.linspace(-1., 1., factor+1)
        for lo, hi in zip(edges[:-1], edges[1:]):
            result.append([shape(x, (lo+hi)/2+(hi-lo)/2*y)[0]@cell for x, y in LOCAL])
    return np.asarray(result)


def write_grid(path, x, y):
    """Write conforming Cartesian QUAD9 cells with the active domain/boundary names."""
    def quadratic_axis(edges):
        out = np.empty(2*len(edges)-1); out[::2] = edges; out[1::2] = (edges[:-1]+edges[1:])/2
        return out
    xx, yy = np.meshgrid(quadratic_axis(x), quadratic_axis(y)); points = np.column_stack([xx.ravel(), yy.ravel()])
    nx, ny = len(x)-1, len(y)-1; stride = 2*nx+1; cells = []; boundary = []
    def node(i,j): return j*stride+i
    for j in range(ny):
        for i in range(nx):
            ids = [node(2*i,2*j),node(2*i+2,2*j),node(2*i+2,2*j+2),node(2*i,2*j+2),node(2*i+1,2*j),node(2*i+2,2*j+1),node(2*i+1,2*j+2),node(2*i,2*j+1),node(2*i+1,2*j+1)]
            cells.append(ids)
            for selected, tag, indices in [(i==0,2,[0,3,7]),(i==nx-1,3,[1,2,5]),(j==0,4,[0,1,4]),(j==ny-1,5,[3,2,6])]:
                if selected: boundary.append((tag,[ids[k] for k in indices]))
    cells = np.asarray(cells); rectangular_layout(points[cells])
    assert not path.exists()
    with path.open('w') as f:
        f.write('$MeshFormat\n2.2 0 8\n$EndMeshFormat\n$PhysicalNames\n5\n2 1 "domain"\n1 2 "left"\n1 3 "right"\n1 4 "bottom"\n1 5 "top"\n$EndPhysicalNames\n')
        f.write(f'$Nodes\n{len(points)}\n')
        for i,(a,b) in enumerate(points,1): f.write(f'{i} {a:.17g} {b:.17g} 0\n')
        f.write(f'$EndNodes\n$Elements\n{len(cells)+len(boundary)}\n'); i = 1
        for tag,ids in boundary:
            f.write(f'{i} 8 2 {tag} {tag} '+' '.join(str(k+1) for k in ids)+'\n'); i += 1
        for ids in cells:
            f.write(f'{i} 10 2 1 1 '+' '.join(str(k+1) for k in ids)+'\n'); i += 1
        f.write('$EndElements\n')
    return len(cells)


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('case')
    for key in ['opening','equilibrium','admissibility','name']: parser.add_argument('--'+key, required=True)
    parser.add_argument('--station', type=float, default=3.5); parser.add_argument('--core-half-width', type=float, default=.05); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json'); assert not output.exists()
    run_path = E/(args.case+'.json'); run = json.loads(run_path.read_text()); assert run['exit_code'] == 0 and run['parameters']['stage'] == 'mechanical_preparation'
    evidence_paths = [E/(getattr(args,key)+'.json') for key in ['opening','equilibrium','admissibility']]
    opening, equilibrium, audit = [json.loads(p.read_text()) for p in evidence_paths]
    assert equilibrium['passed'] and audit['sampled_admissibility_passed']
    assert all(d['case'] == args.case for d in [opening,equilibrium,audit])
    exodus = Path('build/reference-model')/(args.case+'.e'); digest = hashlib.sha256(exodus.read_bytes()).hexdigest()
    assert run['bindings'][str(exodus)] == opening['bindings'][str(exodus)] == equilibrium['bindings'][str(exodus)] == audit['exodus_sha256'] == digest
    X, u = read(exodus,-1); layout = rectangular_layout(X); current = X+u
    candidates = [r for r in opening['records'] if r['reference_station'] == args.station]; assert len(candidates) == 1
    record = candidates[0]; geometry = record['candidate_opening_current_geometry']; interval = geometry['opening_interval']; origin = record['current_section_origin']
    ids = sorted({c['cell'] for c in geometry['chords']}); parent_cells = current[ids]
    assert all(X[e,0,1] < 3+args.core_half_width and X[e,2,1] > 3-args.core_half_width for e in ids)
    predictions = []
    for factor in range(1,17):
        section = mesh_section(restricted_cells(parent_cells,factor), origin, [0.,1.], interval)
        predictions.append((abs(np.log(section['effective_current_elements']/8.)), factor, section))
    _, base, _ = min(predictions,key=lambda r:r[0])
    root = Path('build/reference-model')/args.name; assert not root.exists(); root.mkdir()
    rows = []; paths = [Path(__file__),run_path,exodus,*evidence_paths,Path(__file__).with_name('diagnose_static_mesh_transfer.py'),Path(__file__).with_name('transverse_mesh.py'),Path(__file__).parent/'wilson_landis/circular_mesh.py',Path(__file__).parent/'wilson_landis/opening_geometry.py']
    for target, factor in zip([8,16,32],[base,2*base,4*base]):
        y = [layout['y_edges'][0]]
        for lo,hi in zip(layout['y_edges'][:-1],layout['y_edges'][1:]):
            count = factor if lo < 3+args.core_half_width and hi > 3-args.core_half_width else 1
            y.extend(np.linspace(lo,hi,count+1)[1:])
        y = np.asarray(y); assert np.all(np.isin(layout['y_edges'],y))
        for edge in [2.25,3.75]: assert np.min(abs(y-edge)) < 1e-12
        path = root/f'target{target}.msh'; count = write_grid(path,layout['x_edges'],y); paths.append(path)
        predicted = mesh_section(restricted_cells(parent_cells,factor),origin,[0.,1.],interval)
        rows.append(dict(target_current_elements=target,parent_row_subdivision=factor,elements=count,mesh=str(path),mesh_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),predicted_geometry_at_unchanged_parent_state=predicted))
    output.write_text(json.dumps(dict(scope=__doc__,case=args.case,reference_station=args.station,reference_refined_half_width=args.core_half_width,
        records=rows,prediction_is_not_re_equilibrated_or_coupled_evidence=True,physical_side_identification_accepted=False,
        physical_viscosity_opening_range_established=False,item9='outstanding',bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    for row in rows: print(row['mesh'],row['elements'],row['predicted_geometry_at_unchanged_parent_state']['effective_current_elements'])


if __name__ == '__main__':
    main()
