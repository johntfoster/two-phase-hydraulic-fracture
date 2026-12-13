"""Check every saved finite-well state at volume, face and corner samples.

The scalar selected-time diagnostic remains unchanged. Positive sampled
values do not certify positivity between samples or establish convergence.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring

from model import Data, evaluate
from verify_fracture_transport import shapes
from verify_finite_well_transport_batched import phase_masses


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def diagnose(name):
    root = Path('validation/evidence/reference-model')
    receipt_path = root/(name+'.json')
    receipt = json.loads(receipt_path.read_text())
    p = receipt['parameters']
    assert receipt['exit_code'] == 0 and not p['matched'] and p['condense_solid_velocity']
    assert p['well_half_width'] > 0
    input_path = Path('.agent-runtime/reference-model')/(name+'.i')
    assert digest(input_path) == receipt['input_sha256']
    regression = root/'batched-finite-well-auditor-regression-r1.json'
    checks = json.loads(regression.read_text())
    for path, sha in checks['implementation_sha256'].items():
        assert digest(path) == sha
    exodus = Path('build/reference-model')/(name+'.e')
    before = digest(exodus)
    with Dataset(exodus) as mesh:
        nn, en = [list(chartostring(mesh[k][:])) for k in ['name_nod_var', 'name_elem_var']]
        conn = np.asarray(mesh['connect1'][:])-1
        assert conn.shape[1] == 9
        xy = np.stack([np.asarray(mesh['coordx'][:]), np.asarray(mesh['coordy'][:])], axis=-1)[conn[:, :4]]
        times = np.asarray(mesh['time_whole'][:])
        ids = np.asarray(mesh['elem_num_map'][:])-1
        nod = {n:np.asarray(mesh[f'vals_nod_var{nn.index(n)+1}'][:])[:, conn]
               for n in ['ux', 'uy', 'd', 'pw', 'sg']}
        pc = np.asarray(mesh[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][:])
        sc = (np.asarray(mesh[f'vals_elem_var{en.index("saturation_cell")+1}eb1'][:])
              if 'saturation_cell' in en else np.zeros_like(pc))
        compiled = {f:np.asarray(mesh[f'vals_elem_var{en.index(kind+"_mass_cell")+1}eb1'][:])
                    for f, kind in [('g', 'gas'), ('w', 'water')] if f == 'w' or p['gas']}
    assert abs(times[-1]-p['end']) < 1e-12
    h = 6/p['cells']
    np.testing.assert_allclose(xy.max(axis=1)-xy.min(axis=1), h, rtol=0, atol=1e-12)
    data = Data(G=np.array([.3, .3]), K=np.array([.6, .6]), Ks=np.array([3., 3.]),
        phi0=np.array([.4, .4]), rho0=np.ones(4), fluid_bulk=np.array([1., p['water_bulk']]),
        Gc=np.array([.0025, .0025]), ell=np.array([.5, .5]), shape=np.array([1.01, 1.01]),
        capillary_offset=0., capillary_curvature=p['capillary_curvature'])
    nodes, weights = np.polynomial.legendre.leggauss(3)
    points = [(x, y, 'volume', wx*wy/4) for x, wx in zip(nodes, weights) for y, wy in zip(nodes, weights)]
    points += [(side, t, 'facet', 0.) for side in [-1., 1.] for t in nodes]
    points += [(t, side, 'facet', 0.) for side in [-1., 1.] for t in nodes]
    points += [(x, y, 'corner', 0.) for x in [-1., 1.] for y in [-1., 1.]]
    history, brent_defect, inventory_defect = [], 0., 0.
    for t, time in enumerate(times):
        u = np.stack([nod['ux'][t], nod['uy'][t]], axis=-1)
        minimum, minJ = {}, {kind:np.inf for kind in ['volume', 'facet', 'corner']}
        mindensity, minphase = np.inf, np.inf
        inventories = {f:np.zeros(len(conn)) for f in compiled}
        for x, y, entity, weight in points:
            _, g2, q1, g1 = shapes(x, y, h)
            F = np.broadcast_to(np.eye(3), (len(conn), 3, 3)).copy()
            F[:, :2, :2] += np.einsum('eni,nj->eij', u, g2)
            J = np.linalg.det(F)
            assert np.min(J) > 0, (name, float(time), entity, 'J', float(np.min(J)))
            inverse = np.linalg.inv(F)
            d = nod['d'][t, :, :4]@q1
            pw = nod['pw'][t, :, :4]@q1+pc[t]
            S = nod['sg'][t, :, :4]@q1+sc[t]
            gradient = np.zeros((len(conn), 3))
            gradient[:, :2] = nod['d'][t, :, :4]@g1
            physical = phase_masses(F, inverse, J, d, gradient, pw, S, data)
            pore = physical['pore']
            minJ[entity] = min(minJ[entity], float(J.min()))
            mindensity = min(mindensity, float(physical['density'].min()))
            phases = physical['fractions'] if p['gas'] else physical['fractions'][:, 1:]
            minphase = min(minphase, float(phases.min()))
            e = int(np.argmin(pore))
            if entity not in minimum or pore[e] < minimum[entity]['pore_fraction']:
                minimum[entity] = dict(pore_fraction=float(pore[e]), J=float(J[e]),
                    damage=float(d[e]), water_pressure=float(pw[e]), gas_saturation=float(S[e]),
                    element_global_id=int(ids[e]), reference_position=(q1@xy[e]).tolist(),
                    element_reference_point=[float(x), float(y)])
            for f in compiled:
                inventories[f] += weight*physical['masses'][:, 0 if f == 'g' else 1]
            # Each sample type at each saved time includes scalar Brent
            # checks of a fixed cell, an interior cell and the worst pore cell.
            for e in sorted({0, len(conn)//2, e}):
                scalar = evaluate(F[e], d[e], gradient[e], pw[e], S[e], data)
                brent_defect = max(brent_defect, abs(float(pore[e]-(1-scalar['solid_phi'].sum()))))
        for f in compiled:
            inventory_defect = max(inventory_defect, float(np.max(abs(inventories[f]-compiled[f][t]))))
        history.append(dict(time=float(time), minimum_J_by_entity=minJ, minimum_pore_by_entity=minimum,
                            minimum_density_ratio=mindensity, minimum_active_fluid_fraction=minphase))
    rawS = nod['sg'][:, :, :4]+sc[:, :, None]
    rawD = nod['d'][:, :, :4]
    saturation_bounds, damage_bounds = [float(rawS.min()), float(rawS.max())], [float(rawD.min()), float(rawD.max())]
    minimum_pore = min(v['pore_fraction'] for f in history for v in f['minimum_pore_by_entity'].values())
    passed = (minimum_pore > 0 and min(f['minimum_active_fluid_fraction'] for f in history) >= 0
        and saturation_bounds[0] >= -1e-10 and saturation_bounds[1] <= 1+1e-10
        and damage_bounds[0] >= -1e-10 and damage_bounds[1] <= 1+1e-10)
    assert brent_defect < 2e-12 and inventory_defect < 2e-10
    assert digest(exodus) == before
    return dict(scope='Every saved accepted finite-well state; three-point volume/face quadrature and separately sampled corners, with scalar Brent checks',
        case=name, execution_exit_code=receipt['exit_code'], sampled_admissibility_passed=passed,
        states=len(times), steps=len(times)-1, final_time=float(times[-1]), samples_per_cell_per_state=len(points),
        minimum_sampled_pore_fraction=minimum_pore, raw_enriched_saturation_bounds=saturation_bounds,
        raw_damage_bounds=damage_bounds, maximum_scalar_Brent_pore_difference=brent_defect,
        maximum_compiled_phase_inventory_defect=inventory_defect, history=history,
        limitation='No certificate between these spatial samples; no propagation or mesh/time convergence claim',
        source_sha256={str(receipt_path):digest(receipt_path), str(input_path):digest(input_path),
                      str(exodus):before, str(regression):digest(regression)})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='+')
    parser.add_argument('--evidence-name', required=True)
    args = parser.parse_args()
    path = Path('validation/evidence/reference-model')/(args.evidence_name+'.json')
    assert not path.exists()
    cases = []
    for name in args.names:
        result = diagnose(name)
        cases.append(result)
        print(name, 'sampled admissibility', result['sampled_admissibility_passed'],
              'minimum pore', result['minimum_sampled_pore_fraction'], flush=True)
    result = dict(scope='Saved-field admissibility diagnostic, separate from phase/cell conservation and convergence',
        cases=cases, implementation_sha256={str(Path(__file__)):digest(__file__),
        'validation/reference_model/verify_finite_well_transport_batched.py':digest('validation/reference_model/verify_finite_well_transport_batched.py'),
        'validation/reference_model/model.py':digest('validation/reference_model/model.py'),
        'validation/reference_model/verify_fracture_transport.py':digest('validation/reference_model/verify_fracture_transport.py')})
    path.write_text(json.dumps(result, indent=2)+'\n')
    assert all(c['sampled_admissibility_passed'] for c in cases)


if __name__ == '__main__':
    main()
