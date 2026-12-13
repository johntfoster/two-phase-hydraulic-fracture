"""Compare a static solver's initial deformation with its source equilibrium.

Differentiate both Q2 fields on their actual reference maps. A nonmatching
nodal transfer can preserve displacement values while changing gradients.
No transferred solver guess is treated as a physical loading state.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring

from transverse_mesh import reference_shapes, rectangular_layout


def read(path, state):
    with Dataset(path) as f:
        conn = np.asarray(f['connect1'][:], int)-1
        X = np.column_stack([np.asarray(f['coordx'][:]), np.asarray(f['coordy'][:])])[conn]
        names = list(chartostring(f['name_nod_var'][:]))
        u = np.stack([np.asarray(f[f'vals_nod_var{names.index(n)+1}'][state])[conn] for n in ['ux', 'uy']], axis=-1)
    return X, u


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('case'); parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json'); assert not output.exists()
    run_path = E/(args.case+'.json'); run = json.loads(run_path.read_text()); p = run['parameters']
    assert p['stage'] == 'mechanical_preparation' and p['initial_guess_is_not_a_loading_history']
    old_path = E/(p['preparation_initial_guess']+'.json'); old = json.loads(old_path.read_text()); assert old['exit_code'] == 0
    child_field = Path('build/reference-model')/(args.case+'.e'); parent_field = Path('build/reference-model')/(p['preparation_initial_guess']+'.e')
    for r, f in [(run, child_field), (old, parent_field)]: assert r['bindings'][str(f)] == hashlib.sha256(f.read_bytes()).hexdigest()
    X, u = read(child_field, 0); parent_X, parent_u = read(parent_field, -1); layout = rectangular_layout(parent_X)
    nodes, _ = np.polynomial.legendre.leggauss({'FIFTH': 3, 'SEVENTH': 4, 'NINTH': 5}[p['quadrature_order']])
    points = [(x, y) for x in nodes for y in nodes]
    maximum_value_error = 0.; maximum_gradient_error = 0.; minimum = None; minimum_parent_J = np.inf
    def source(point):
        ij = [min(max(int(np.searchsorted(layout[axis+'_edges'], point[i], side='right')-1), 0), len(layout[axis+'_edges'])-2) for i, axis in enumerate(['x', 'y'])]
        e = layout['grid'][tuple(ij)]; local = 2*(point-parent_X[e, 0])/np.array([layout['widths'][e], layout['heights'][e]])-1
        assert np.max(abs(local)) <= 1+1e-10
        N, G, _, _, _ = reference_shapes(parent_X[e], *local)
        return N@parent_u[e], np.eye(2)+parent_u[e].T@G
    for e in range(len(X)):
        for local in points:
            N, G, _, _, _ = reference_shapes(X[e], *local); point = N@X[e]
            expected, old_F = source(point); new_F = np.eye(2)+u[e].T@G
            J = float(np.linalg.det(new_F)); parent_J = float(np.linalg.det(old_F)); minimum_parent_J = min(minimum_parent_J, parent_J)
            value_error = float(np.max(abs(N@u[e]-expected))); gradient_error = float(np.max(abs(new_F-old_F)))
            maximum_value_error = max(maximum_value_error, value_error); maximum_gradient_error = max(maximum_gradient_error, gradient_error)
            if minimum is None or J < minimum['target_initial_J']:
                minimum = dict(target_initial_J=J, source_final_J_at_same_reference_point=parent_J,
                    reference_point=point.tolist(), target_element=e, target_local_coordinate=list(local),
                    target_F=new_F.tolist(), source_F=old_F.tolist(), displacement_error=value_error, gradient_error=gradient_error)
    paths = [Path(__file__), run_path, old_path, child_field, parent_field, Path(__file__).with_name('transverse_mesh.py'), Path(__file__).parent/'wilson_landis/circular_mesh.py']
    output.write_text(json.dumps(dict(scope=__doc__, case=args.case, source_case=p['preparation_initial_guess'],
        target_execution_exit_code=run['exit_code'], volume_sample_points_per_element=len(points),
        minimum_target_initial_J_witness=minimum, minimum_source_final_J_at_target_volume_samples=minimum_parent_J,
        maximum_displacement_difference=maximum_value_error, maximum_deformation_gradient_difference=maximum_gradient_error,
        physical_loading_history=False, coupled_flow_verified=False,
        bindings={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n'); print(output, minimum)


if __name__ == '__main__':
    main()
