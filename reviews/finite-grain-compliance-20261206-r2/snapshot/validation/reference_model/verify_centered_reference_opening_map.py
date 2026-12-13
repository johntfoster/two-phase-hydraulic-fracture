"""Qualify the centered reference position without changing physical fields.

Recover the saved false rejection, check its exact map with70-digit arithmetic,
and replay all reference-patch points of the passed normal8/16 preparations.
Keep the original1e-10 times minimum-spacing tolerance. Displacement, damage
and F must replay bitwise; only the reference position sum may change.
"""
from pathlib import Path
import argparse, ast, hashlib, json
import numpy as np
import mpmath as mp
from netCDF4 import Dataset, chartostring
import measure_centered_reference_opening as centered
from transverse_mesh import rectangular_layout
from wilson_landis.circular_mesh import shape


def interpolation(path, context):
    tree = ast.parse(Path(path).read_text())
    function = next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == 'interpolate')
    module = ast.Module(body=[function], type_ignores=[]); ast.fix_missing_locations(module)
    namespace = dict(context); exec(compile(module, str(path), 'exec'), namespace)
    return namespace['interpolate'], function


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--name', required=True); a = p.parse_args()
    E = Path('validation/evidence/reference-model'); out = E/(a.name+'.json'); assert not out.exists()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    old_path = Path(__file__).with_name('measure_intrinsic_opening.py')
    new_path = Path(centered.__file__)
    failure = E/'physical-water-normal16-static-opening-r1-analysis-failure.json'
    witness = json.loads(failure.read_text())['witness']
    mp.mp.dps = 70; x, y = map(lambda value: mp.mpf(float(value)), witness['natural_coordinates'])
    one = lambda z: [z*(z-1)/2, z*(z+1)/2, 1-z*z]
    A, B = one(x), one(y)
    indices = [(0,0),(1,0),(1,1),(0,1),(2,0),(1,2),(2,1),(0,2),(2,2)]
    exact = [sum(A[i]*B[j]*mp.mpf(float(witness['nodes'][k][axis])) for k,(i,j) in enumerate(indices)) for axis in range(2)]
    exact_error = max(abs(value-mp.mpf(float(target))) for value,target in zip(exact,witness['point']))
    assert exact_error < mp.mpf('1e-60')
    paths = [Path(__file__), old_path, new_path, failure]
    records = []
    for target in [8, 16]:
        case = f'physical-water-normal{target}-preparation-r1-prepare'
        receipt = E/(case+'.json'); run = json.loads(receipt.read_text())
        assert run['exit_code'] == 0 and run['all_ranks_library_verified']
        for path,digest in run['bindings'].items(): assert sha(path) == digest, path
        field = Path('build/reference-model')/(case+'.e'); paths += [receipt, field]
        with Dataset(field) as f:
            conn = np.asarray(f['connect1'][:], int)-1
            X = np.column_stack([np.asarray(f['coordx'][:]), np.asarray(f['coordy'][:])])[conn]
            names = list(chartostring(f['name_nod_var'][:]))
            nod = {name: np.asarray(f[f'vals_nod_var{names.index(name)+1}'][-1])[conn] for name in ['ux','uy','d']}
        u = np.stack([nod['ux'],nod['uy']], axis=-1); layout = rectangular_layout(X)
        context = dict(np=np, shape=shape, X=X, u=u, nod=nod, centered_position=centered.centered_position)
        old, old_ast = interpolation(old_path, context); new, new_ast = interpolation(new_path, context)
        assert ast.dump(ast.Module(body=old_ast.body[:-1], type_ignores=[])) == ast.dump(ast.Module(body=new_ast.body[:-1], type_ignores=[]))
        assert all(ast.dump(a) == ast.dump(b) for a,b in zip(old_ast.body[-1].value.elts[:3],new_ast.body[-1].value.elts[:3]))
        old_failures = new_failures = samples = 0; maximum_physical_field_difference = 0.
        for station in [3.5,3.875]:
            for dx in np.linspace(-.05,.05,7):
                for dy in np.linspace(-.55,.55,321):
                    point = np.array([station+dx,3+dy])
                    key = tuple(int(np.searchsorted(layout[name],point[i],side='right')-1) for i,name in enumerate(['x_edges','y_edges']))
                    e = layout['grid'][key]; spacing = np.array([layout['widths'][e],layout['heights'][e]])
                    z = 2*(point-X[e,0])/spacing-1
                    before, after = old(e,z), new(e,z)
                    for v,w in zip(before[:3],after[:3]):
                        np.testing.assert_array_equal(v,w)
                        maximum_physical_field_difference = max(maximum_physical_field_difference,float(np.max(abs(np.asarray(v)-w))))
                    tol = 1e-10*min(spacing)
                    old_failures += np.linalg.norm(before[3]-point) > tol
                    new_failures += np.linalg.norm(after[3]-point) > tol
                    samples += 1
        assert new_failures == 0
        records.append(dict(case=case,reference_patch_points=samples,old_guard_rejections=int(old_failures),
                            centered_guard_rejections=int(new_failures),maximum_physical_field_difference=maximum_physical_field_difference))
    assert records[1]['old_guard_rejections'] > 0
    result = dict(scope=__doc__, passed=True, records=records, high_precision_witness_error=float(exact_error),
                  reference_mapping_tolerance_unchanged=True, physical_interpolants_unchanged=True,
                  coupled_source_or_scientific_gate_changed=False, bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n'); print(out,records,flush=True)


if __name__ == '__main__':
    main()
