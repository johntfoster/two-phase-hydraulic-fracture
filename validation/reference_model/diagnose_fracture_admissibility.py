"""Reconstruct admissibility margins in accepted sealed-fracture fields."""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring

from model import Data, evaluate
from transverse_mesh import reference_shapes


def diagnose(name, samples=12):
    receipt_path = Path('validation/evidence/reference-model')/(name+'.json')
    receipt = json.loads(receipt_path.read_text())
    p = receipt['parameters']
    assert not p['matched'] and p['condense_solid_velocity'] and p['material_interface']=='one_solid_s_g_w'
    base = Path('build/reference-model')/name
    with Dataset(base.with_suffix('.e')) as mesh:
        nn = list(chartostring(mesh['name_nod_var'][:]))
        en = list(chartostring(mesh['name_elem_var'][:])) if 'name_elem_var' in mesh.variables else []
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
    m = p['material']
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]), Ks=np.array([m['K_s'], 1.]),
                phi0=np.array([m['reference_solid_fraction'], 0.]),
                rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
                fluid_bulk=np.array([p.get('gas_bulk',1.),p['water_bulk']]), Gc=np.array([m['toughness'], 0.]),
                ell=np.array([m['length'], 1.]), shape=np.array([m['degradation_shape'], 1.01]),
                capillary_offset=p.get('capillary_offset',0.), capillary_curvature=p['capillary_curvature'])
    quadrature_order=p.get('quadrature_order','FIFTH')
    quadrature_points={'FIFTH':3,'SEVENTH':4,'NINTH':5}[quadrature_order]
    nodes, _ = np.polynomial.legendre.leggauss(quadrature_points)
    quadrature = [(x, y, 'volume') for x in nodes for y in nodes]
    quadrature += [(side, t, 'facet') for side in (-1., 1.) for t in nodes]
    quadrature += [(t, side, 'facet') for side in (-1., 1.) for t in nodes]
    quadrature += [(x, y, 'corner') for x in (-1., 1.) for y in (-1., 1.)]
    preparation=p.get('stage')=='mechanical_preparation'
    if not preparation:assert 'pressure_cell' in elem, 'Coupled production flow requires EG pressure enrichment.'
    pressure_cell=elem.get('pressure_cell',np.zeros((len(selected),len(conn))))
    saturation_cell = elem.get('saturation_cell', np.zeros_like(pressure_cell))
    history = []
    for saved, t in enumerate(selected):
        minimum = None
        minimum_J = np.inf
        minimum_pore = dict(volume=np.inf, facet=np.inf, corner=np.inf)
        raw_saturation = [np.inf, -np.inf]
        raw_damage = [np.inf, -np.inf]
        minimum_density_ratio = np.inf
        for e in range(len(conn)):
            u = np.stack([nod['ux'][saved, e], nod['uy'][saved, e]], axis=-1)
            for x, y, entity in quadrature:
                    q2, g2, q1, g1, _ = reference_shapes(xy[e], x, y)
                    F = np.eye(3)
                    F[:2, :2] += u.T@g2
                    J = float(np.linalg.det(F))
                    d = float(q1@nod['d'][saved, e, :4])
                    pressure = float(q1@nod['pw'][saved, e, :4]+pressure_cell[saved, e])
                    S = float(q1@nod['sg'][saved, e, :4]+saturation_cell[saved, e])
                    state = evaluate(F, d, np.r_[g1.T@nod['d'][saved, e, :4], 0.], pressure, S, data)
                    pore = float(1-np.sum(state['solid_phi']))
                    raw_saturation = [min(raw_saturation[0], S), max(raw_saturation[1], S)]
                    raw_damage = [min(raw_damage[0], d), max(raw_damage[1], d)]
                    ratios = [1+state[key]/bulk for key, bulk in zip(['pg', 'pw'], data.fluid_bulk) if bulk>0]
                    minimum_density_ratio = min(minimum_density_ratio, *ratios)
                    minimum_J = min(minimum_J, J)
                    minimum_pore[entity] = min(minimum_pore[entity], pore)
                    if minimum is None or pore < minimum['pore_fraction']:
                        minimum = dict(pore_fraction=pore, J=J, damage=d, water_pressure=pressure,
                                       gas_saturation=S, element_global_id=int(ids[e]),
                                       quadrature_entity=entity,
                                       reference_position=(q2@xy[e]).tolist())
        history.append(dict(time=float(times[t]), minimum_J=minimum_J,
                            minimum_pore_by_entity=minimum_pore,
                            minimum_pore_state=minimum, raw_saturation_bounds=raw_saturation, raw_damage_bounds=raw_damage, minimum_density_ratio=minimum_density_ratio))
    tolerance=32*np.finfo(float).eps
    passed=all(row['minimum_J']>0 and min(row['minimum_pore_by_entity'].values())>0 and row['minimum_density_ratio']>0 and row['raw_saturation_bounds'][0]>=-tolerance and row['raw_saturation_bounds'][1]<=1+tolerance and row['raw_damage_bounds'][0]>=-tolerance and row['raw_damage_bounds'][1]<=1+tolerance for row in history)
    return dict(quadrature_order=quadrature_order,quadrature_points_per_axis=quadrature_points,sampled_admissibility_passed=passed, global_polynomial_positivity_certificate=False, scope='Independent reconstruction on actual reference QUAD9 maps at recorded volume/facet quadrature and corners in selected accepted states; diagnoses admissibility margins, not propagation convergence',
                case=name, execution_exit_code=receipt['exit_code'], final_time=float(times[-1]),
                stage=p.get('stage','coupled_loading'),
                static_preparation_converged=bool(preparation and receipt['exit_code']==0 and len(times)>1),
                requested_end_time=None if preparation else p['end'], history=history,
                execution_receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
                exodus_sha256=hashlib.sha256(base.with_suffix('.e').read_bytes()).hexdigest(),
                reference_gradient_measure='actual_QUAD9_reference_map',
                reference_shape_bindings={str(q):hashlib.sha256(q.read_bytes()).hexdigest() for q in [Path(__file__).with_name('transverse_mesh.py'),Path(__file__).parent/'wilson_landis/circular_mesh.py']})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('case')
    parser.add_argument('--samples', type=int, default=12)
    parser.add_argument('--name')
    args = parser.parse_args()
    result = diagnose(args.case, args.samples)
    result['driver_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    target = Path('validation/evidence/reference-model')/((args.name or args.case+'-admissibility')+'.json')
    assert not target.exists(), 'Use a fresh case name.'
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
