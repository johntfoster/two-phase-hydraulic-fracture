"""Every-saved-state admissibility with nodal or cell-constant phase fields.

Mechanical preparation stores prescribed pressure/saturation as constant Aux
fields. Flow stores CG1/P0 EG fields. Reconstruct each actual representation.
Positive samples are not a polynomial positivity certificate.
"""
from pathlib import Path
import json

import numpy as np
from netCDF4 import Dataset, chartostring
from model import Data
from damaged_grain_reference import evaluate
from transverse_mesh import reference_shapes


def diagnose(case):
    run = json.loads((Path('validation/evidence/reference-model')/(case+'.json')).read_text())
    p = run['parameters']; m = p['material']; beta = p['beta_s']
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]), Ks=np.array([m['K_s'], 1.]),
                phi0=np.array([m['reference_solid_fraction'], 0.]), rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
                fluid_bulk=np.array([m['gas_bulk'], m['water_bulk']]), Gc=np.array([m['toughness'], 0.]),
                ell=np.array([m['length'], 1.]), shape=np.array([m['degradation_shape'], 1.01]),
                capillary_offset=m['capillary_offset'], capillary_curvature=m['capillary_curvature'])
    with Dataset(Path('build/reference-model')/(case+'.e')) as f:
        decode = lambda values:list(chartostring(np.ma.filled(values, b'\x00')))
        conn = np.asarray(f['connect1'][:], dtype=int)-1; assert conn.shape[1]==9
        X = np.column_stack([f['coordx'][:], f['coordy'][:]])[conn]
        times = np.asarray(f['time_whole'][:]); names=decode(f['name_nod_var'][:])
        enames=decode(f['name_elem_var'][:]) if 'name_elem_var' in f.variables else []
        nod = {n:np.asarray(f[f'vals_nod_var{i+1}'][:])[:, conn] for i, n in enumerate(names)}
        cell = {n:np.asarray(f[f'vals_elem_var{i+1}eb1'][:]) for i, n in enumerate(enames)}
    nodes, _ = np.polynomial.legendre.leggauss({'FIFTH':3, 'SEVENTH':4, 'NINTH':5}[p['quadrature_order']])
    points = [(x, y, 'volume') for x in nodes for y in nodes]
    points += [(side, z, 'facet') for side in [-1., 1.] for z in nodes]
    points += [(z, side, 'facet') for side in [-1., 1.] for z in nodes]
    points += [(x, y, 'corner') for x in [-1., 1.] for y in [-1., 1.]]
    records=[]
    def phase(name, enrichment, k, e, P):
        value = P@nod[name][k, e, :4] if name in nod else cell[name][k, e]
        return value+(cell[enrichment][k, e] if enrichment in cell else 0.)
    for k, t in enumerate(times):
        minJ=np.inf; minrho=np.inf; minpore={kind:np.inf for kind in ['volume', 'facet', 'corner']}
        sbounds=[np.inf, -np.inf]; dbounds=[np.inf, -np.inf]
        for e in range(len(conn)):
            u=np.stack([nod['ux'][k, e], nod['uy'][k, e]], axis=-1)
            for x, y, entity in points:
                N, G, P, B, det=reference_shapes(X[e], x, y)
                F=np.eye(3);F[:2, :2]+=u.T@G;d=float(P@nod['d'][k, e, :4]);q=np.r_[B.T@nod['d'][k, e, :4], 0.]
                pw=float(phase('pw', 'pressure_cell', k, e, P));S=float(phase('sg', 'saturation_cell', k, e, P))
                state=evaluate(F, d, q, pw, S, data, beta)
                minJ=min(minJ, state['J']);minpore[entity]=min(minpore[entity], state['pore'])
                ratios=[1+pressure/bulk for pressure, bulk in zip([state['pg'], pw], data.fluid_bulk) if bulk>0]
                minrho=min(minrho, *ratios);sbounds=[min(sbounds[0], S), max(sbounds[1], S)];dbounds=[min(dbounds[0], d), max(dbounds[1], d)]
        tol=32*np.finfo(float).eps
        passed=minJ>0 and min(minpore.values())>0 and minrho>0 and sbounds[0]>=-tol and sbounds[1]<=1+tol and dbounds[0]>=-tol and dbounds[1]<=1+tol
        records.append(dict(time=float(t), minimum_J=float(minJ), minimum_pore_by_entity={k:float(v) for k,v in minpore.items()},
                            minimum_density_ratio=float(minrho), raw_saturation_bounds=sbounds, raw_damage_bounds=dbounds, passed=bool(passed)))
    return dict(case=case, passed=all(r['passed'] for r in records), history=records, every_saved_state=True,
                phase_field_storage={n:'nodal_CG1' if n in nod else 'cell_constant' for n in ['pw', 'sg']},
                polynomial_positivity_certificate=False)
