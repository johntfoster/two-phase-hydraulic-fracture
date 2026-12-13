"""Reconstruct admissibility margins in accepted sealed-fracture fields."""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring

from model import Data, evaluate
from verify_fracture_transport import shapes


def diagnose(name, samples=12):
    receipt_path = Path('validation/evidence/reference-model')/(name+'.json')
    receipt = json.loads(receipt_path.read_text())
    p = receipt['parameters']
    assert not p['matched'] and p['condense_solid_velocity']
    base = Path('build/reference-model')/name
    with Dataset(base.with_suffix('.e')) as mesh:
        nn = list(chartostring(mesh['name_nod_var'][:]))
        en = list(chartostring(mesh['name_elem_var'][:]))
        conn = np.asarray(mesh['connect1'][:])-1
        xy = np.array([mesh['coordx'][:], mesh['coordy'][:]]).T[conn]
        times = np.asarray(mesh['time_whole'][:])
        selected = np.unique(np.r_[np.linspace(0, len(times)-1, samples).astype(int),
                                   np.arange(max(0, len(times)-8), len(times))])
        nod = {n: np.asarray(mesh[f'vals_nod_var{nn.index(n)+1}'][selected])[:, conn]
               for n in ('ux', 'uy', 'd', 'pw', 'sg')}
        elem = {n: np.asarray(mesh[f'vals_elem_var{en.index(n)+1}eb1'][selected])
                for n in ('pressure_cell', 'saturation_cell') if n in en}
        ids = np.asarray(mesh['elem_num_map'][:])-1
    data = Data(G=np.array([.3, .3]), K=np.array([.6, .6]), Ks=np.array([3., 3.]),
                phi0=np.array([.4, .4]), rho0=np.ones(4),
                fluid_bulk=np.array([1., p['water_bulk']]), Gc=np.array([.0025, .0025]),
                ell=np.array([.5, .5]), shape=np.array([1.01, 1.01]),
                capillary_offset=0., capillary_curvature=p['capillary_curvature'])
    h = 6/p['cells']
    nodes, _ = np.polynomial.legendre.leggauss(3)
    quadrature = [(x, y, 'volume') for x in nodes for y in nodes]
    quadrature += [(side, t, 'facet') for side in (-1., 1.) for t in nodes]
    quadrature += [(t, side, 'facet') for side in (-1., 1.) for t in nodes]
    saturation_cell = elem.get('saturation_cell', np.zeros_like(elem['pressure_cell']))
    history = []
    for saved, t in enumerate(selected):
        minimum = None
        minimum_J = np.inf
        minimum_pore = dict(volume=np.inf, facet=np.inf)
        for e in range(len(conn)):
            u = np.stack([nod['ux'][saved, e], nod['uy'][saved, e]], axis=-1)
            for x, y, entity in quadrature:
                    q2, g2, q1, g1 = shapes(x, y, h)
                    F = np.eye(3)
                    F[:2, :2] += u.T@g2
                    J = float(np.linalg.det(F))
                    d = float(q1@nod['d'][saved, e, :4])
                    pressure = float(q1@nod['pw'][saved, e, :4]+elem['pressure_cell'][saved, e])
                    S = float(q1@nod['sg'][saved, e, :4]+saturation_cell[saved, e])
                    state = evaluate(F, d, np.r_[g1.T@nod['d'][saved, e, :4], 0.], pressure, S, data)
                    pore = float(1-np.sum(state['solid_phi']))
                    minimum_J = min(minimum_J, J)
                    minimum_pore[entity] = min(minimum_pore[entity], pore)
                    if minimum is None or pore < minimum['pore_fraction']:
                        minimum = dict(pore_fraction=pore, J=J, damage=d, water_pressure=pressure,
                                       gas_saturation=S, element_global_id=int(ids[e]),
                                       quadrature_entity=entity,
                                       reference_position=(q1@xy[e, :4]).tolist())
        history.append(dict(time=float(times[t]), minimum_J=minimum_J,
                            minimum_pore_by_entity=minimum_pore,
                            minimum_pore_state=minimum))
    return dict(scope='Independent reconstruction at volume and facet three-point quadrature in selected accepted states; diagnoses admissibility margins, not propagation convergence',
                case=name, execution_exit_code=receipt['exit_code'], final_time=float(times[-1]),
                requested_end_time=p['end'], history=history,
                execution_receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
                exodus_sha256=hashlib.sha256(base.with_suffix('.e').read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('case')
    parser.add_argument('--samples', type=int, default=12)
    args = parser.parse_args()
    result = diagnose(args.case, args.samples)
    result['driver_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    target = Path('validation/evidence/reference-model')/(args.case+'-admissibility.json')
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
