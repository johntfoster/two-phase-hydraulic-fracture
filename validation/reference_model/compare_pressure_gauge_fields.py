"""Compare physical fields under two equivalent sealed-water EG gauges.

The reconstructed pressure and its gradient retain the existing field gate.
Only opposite global shifts of the CG/P0 components are factored out.
Conservation and work qualification remain separate requirements.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
from transverse_mesh import reference_shapes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference'); parser.add_argument('case'); parser.add_argument('--name', required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    paths = [E/(name+'.json') for name in [args.reference, args.case]]
    runs = [json.loads(p.read_text()) for p in paths]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for run in runs:
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        for p, digest in run['bindings'].items(): assert sha(p) == digest, p
    assert runs[0]['library_sha256'] == runs[1]['library_sha256']
    for key in ['material', 'gas', 'rate', 'dt', 'source_start_time', 'well_half_width', 'quadrature_order']:
        assert runs[0]['parameters'][key] == runs[1]['parameters'][key], key
    assert runs[1]['parameters']['pressure_trial_test_space_unchanged']
    fields = [Path('build/reference-model')/(n+'.e') for n in [args.reference, args.case]]
    records = []
    for path in fields:
        with Dataset(path) as f:
            nodal_names, cell_names, global_names = [list(chartostring(f[k][:])) for k in
                ['name_nod_var', 'name_elem_var', 'name_glo_var']]
            records.append(dict(time=np.asarray(f['time_whole'][:]),
                conn=np.asarray(f['connect1'][:], int)-1,
                points=np.column_stack([f['coordx'][:], f['coordy'][:]]),
                nodal={n: np.asarray(f[f'vals_nod_var{j+1}'][:]) for j,n in enumerate(nodal_names)},
                cell={n: np.asarray(f[f'vals_elem_var{j+1}eb1'][:]) for j,n in enumerate(cell_names)},
                glob=dict(zip(global_names, np.asarray(f['vals_glo_var'][:]).T))))
    a,b = records
    for key in ['time', 'conn', 'points']: np.testing.assert_array_equal(a[key], b[key])
    assert set(a['nodal']) == set(b['nodal']) and set(a['cell']) == set(b['cell'])
    errors = {n: float(np.max(abs(a['nodal'][n]-b['nodal'][n]))) for n in a['nodal'] if n != 'pw'}
    errors.update({n: float(np.max(abs(a['cell'][n]-b['cell'][n]))) for n in a['cell'] if n != 'pressure_cell'})
    delta = b['nodal']['pw']-a['nodal']['pw']; shifts = delta.mean(axis=1)
    errors['CG_shift_spatial_variation'] = float(np.max(abs(delta-shifts[:,None])))
    errors['opposite_P0_shift_defect'] = float(np.max(abs(b['cell']['pressure_cell']-a['cell']['pressure_cell']+shifts[:,None])))
    p = [r['nodal']['pw'][:,r['conn'][:,:4]]+r['cell']['pressure_cell'][:,:,None] for r in records]
    errors['reconstructed_pressure'] = float(np.max(abs(p[0]-p[1])))
    X = a['points'][a['conn']]; gradient_error = 0.
    for e, cell in enumerate(X):
        for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]:
            B = reference_shapes(cell,x,y)[3]
            gradient_error = max(gradient_error, float(np.max(abs((a['nodal']['pw'][:,a['conn'][e,:4]]-b['nodal']['pw'][:,b['conn'][e,:4]])@B))))
    errors['reconstructed_pressure_gradient'] = gradient_error
    corners = np.flatnonzero(np.linalg.norm(b['points'],axis=1) < 1e-12); assert len(corners) == 1
    assert np.max(abs(b['nodal']['pw'][:,corners])) < 1e-13
    for n in set(a['glob'])&set(b['glob'])-{'integral_pressure_cell', 'linear_iterations', 'nonlinear_iterations'}:
        errors['global_'+n] = float(np.max(abs(a['glob'][n]-b['glob'][n])))
    maximum = max(errors.values()); passed = maximum < 5e-11
    paths += fields+[Path(__file__),Path(__file__).with_name('transverse_mesh.py')]
    result = dict(scope=__doc__,passed=passed,reference=args.reference,case=args.case,
        absolute_field_gate=5e-11,maximum_physical_field_difference=maximum,errors=errors,
        CG_pressure_shifts=shifts.tolist(),continuous_corner_condition_verified=True,
        pressure_decomposition_comparison_is_gauge_aware=True,
        cell_mass_and_work_gates_established=False,physical_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n'); print(output,passed,maximum,flush=True)
    assert passed


if __name__ == '__main__': main()
