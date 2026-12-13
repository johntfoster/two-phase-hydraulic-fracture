"""Check nonmatching-grid integration against independent exact integrals.

The quadratic displacement is exactly represented on both grids. Distinct
EG cell constants place unit pressure jumps at x=0.5 and x=0.4, so their
squared difference integrates to0.1. These prescribed fields test the
reader and integration rule, not a coupled hydraulic calculation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from circular_kgd_fields import basis
from rectangular_core_lookup import RectangularCore
from common_core_quadrature import common_quadrature


def mesh(x, y):
    cells = []
    for b, t in zip(y[:-1], y[1:]):
        for l, r in zip(x[:-1], x[1:]):
            c, m = (l+r)/2, (b+t)/2
            cells.append([(l,b),(r,b),(r,t),(l,t),(c,b),(r,m),(c,t),(l,m),(c,m)])
    return np.asarray(cells)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    a = parser.parse_args()
    grids = [mesh(np.linspace(0,1,3),np.linspace(0,1,3)),
             mesh(np.linspace(0,1,6),np.linspace(0,1,4))]
    cores = [RectangularCore(g,1,1) for g in grids]
    area = error = fine_norm = polynomial_norm = 0.
    maximum = 0.
    for x, y, dv in common_quadrature(*cores):
        area += float(dv.sum())
        pressure = []
        u = []
        for g, core, jump in zip(grids,cores,[.5,.4]):
            e, xi, eta = core.locate(x,y)
            N = basis(xi,eta)[0]
            X, Y = g[e,:,0], g[e,:,1]
            nodal = X*X+X*Y+2*Y*Y
            value = np.einsum('en,en->e',N,nodal)
            exact = x*x+x*y+2*y*y
            maximum = max(maximum,float(np.max(abs(value-exact))))
            u.append(value)
            centers = g[e,:,0].mean(axis=1)
            pressure.append((centers>=jump).astype(float))
        maximum = max(maximum,float(np.max(abs(u[0]-u[1]))))
        error += float(dv@(pressure[0]-pressure[1])**2)
        fine_norm += float(dv@pressure[1]**2)
        polynomial_norm += float(dv@u[1]**2)
    passed = (maximum < 1e-13 and abs(area-1) < 1e-13 and abs(error-.1) < 1e-13
              and abs(fine_norm-.6) < 1e-13 and abs(polynomial_norm-83/36) < 1e-13)
    paths = [Path(__file__), Path(__file__).with_name('common_core_quadrature.py'),
        Path(__file__).with_name('rectangular_core_lookup.py'),
        Path(__file__).with_name('circular_kgd_fields.py'),
        Path(__file__).resolve().parents[1]/'transverse_mesh.py']
    out = Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not out.exists()
    result = dict(scope=__doc__, passed=bool(passed), prescribed_fields_only=True,
        area=area, maximum_Q2_error=maximum, squared_pressure_error_integral=error,
        exact_squared_pressure_error_integral=.1, fine_pressure_squared_norm=fine_norm,
        quadratic_squared_norm=polynomial_norm, exact_quadratic_squared_norm=83/36,
        coupled_KGD_or_spatial_convergence_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out, result['passed'], flush=True)
    assert passed


if __name__ == '__main__':
    main()
