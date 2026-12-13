"""Independent scalar-potential damage KKT check on the final EDGE3 state."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate


def verify(name):
    evidence = Path('validation/evidence/reference-model')/(name+'.json')
    receipt = json.loads(evidence.read_text())
    assert receipt['exit_code'] == 0 and receipt['files_unchanged']
    p = receipt['parameters']
    exodus = Path('build/reference-model/wilson-landis')/(name+'.e')
    with Dataset(exodus) as mesh:
        names = list(chartostring(mesh['name_nod_var'][:]))
        fields = {v: np.asarray(mesh[f'vals_nod_var{names.index(v)+1}'][:]) for v in ('u', 'pw', 'damage')}
        enames = list(chartostring(mesh['name_elem_var'][:]))
        pc = np.asarray(mesh[f'vals_elem_var{enames.index("pressure_cell")+1}eb1'][-1])
        coordinates = np.asarray(mesh['coordx'][:])
        conn = np.asarray(mesh['connect1'][:])-1
    data = Data(G=np.array([1., 0.]), K=np.array([p['K'], 0.]),
                Ks=np.array([p['Ks'], 1.]), phi0=np.array([.9, 0.]),
                rho0=np.ones(4), fluid_bulk=np.array([0., p['Kfluid']]),
                Gc=np.array([p['toughness'], 0.]), ell=np.array([2., 2.]),
                capillary_offset=0, capillary_curvature=0)
    residual = np.zeros_like(coordinates)
    local_only = residual.copy()
    points, weights = np.polynomial.legendre.leggauss(3)
    eps = 1e-5
    for element, ids in enumerate(conn):
        ends = ids[:2]
        width = coordinates[ends[1]]-coordinates[ends[0]]
        for xi, weight in zip(points, weights):
            N = np.array([(1-xi)/2, (1+xi)/2])
            B = np.array([-1., 1.])/width
            B2 = np.array([xi-.5, xi+.5, -2*xi])*2/width
            F = np.diag([1+B2@fields['u'][-1, ids], 1., 1.])
            d = N@fields['damage'][-1, ends]
            q = np.array([B@fields['damage'][-1, ends], 0., 0.])
            pressure = N@fields['pw'][-1, ends]+pc[element]
            potential = lambda d0, q0: evaluate(F, d0, q0, pressure, 0., data)['potential']
            force = (potential(d+eps, q)-potential(d-eps, q))/(2*eps)
            dq = np.array([eps, 0., 0.])
            micro = (potential(d, q+dq)-potential(d, q-dq))/(2*eps)
            measure = weight*width/2
            residual[ends] += measure*(N*force+B*micro)
            local_only[ends] += measure*N*force
    vertices = np.unique(conn[:, :2])
    vertices = vertices[coordinates[vertices] > 1e-12]
    current = fields['damage'][-1, vertices]
    lower = fields['damage'][-2, vertices]
    assert np.min(current-lower) > -1e-10

    def kkt_error(r):
        values = r[vertices]
        lower_active = current-lower < 1e-8
        upper_active = 1-current < 1e-8
        violations = np.where(lower_active, np.minimum(values, 0.),
                              np.where(upper_active, np.maximum(values, 0.), values))
        return float(np.max(abs(violations)))

    error = kkt_error(residual)
    wrong = kkt_error(local_only)
    result = dict(scope='independent final-step damage variation at fixed F and EG pressure; rate-independent bounds',
                  maximum_KKT_force_defect=error, omitted_microstress_KKT_defect=wrong,
                  finite_difference_increment=eps, tolerance=3e-9,
                  free_vertices=int(np.sum((current-lower >= 1e-8) & (1-current >= 1e-8))),
                  sha256={str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in (evidence, exodus, Path(__file__), Path('validation/reference_model/model.py'))})
    result['passed'] = error < result['tolerance']
    result['omitted_microstress_control_is_sensitive'] = wrong > result['tolerance']
    if result['free_vertices'] == 0:
        result['limitation'] = ('All tested vertices are on an irreversible bound. '
                                'This checks admissible force signs, not free damage equilibrium; '
                                'an insensitive omitted-microstress control is not a successful negative test.')
    Path('validation/evidence/reference-model', name+'-damage-KKT.json').write_text(json.dumps(result, indent=2)+'\n')
    assert result['passed'], result
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('case')
    verify(parser.parse_args().case)
