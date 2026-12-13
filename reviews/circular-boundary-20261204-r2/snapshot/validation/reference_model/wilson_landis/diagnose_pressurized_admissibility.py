"""Check mineral and pore volumes in the prescribed-pressure crack fixture.

This is a field-domain diagnostic. The fixture solves mechanics and damage,
so these measurements are not a conservative fluid-flow verification.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring
from scipy.special import lambertw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data, evaluate
from integration_rule import rule
from verify_fracture_transport import shapes


def reconstruct(F, d, gradient, pressure, data):
    J = np.linalg.det(F)
    assert np.min(J) > 0
    spatial = np.einsum('eji,ej->ei', np.linalg.inv(F), gradient)
    phi0, K, Ks = data.phi0[0], data.K[0], data.Ks[0]
    h = data.Gc[0]/2*(d*d/data.ell[0]+data.ell[0]*np.sum(spatial*spatial, axis=1))
    chi = d*d*(3-2*d)
    coefficient = (phi0-K/Ks)/Ks*(1-chi)
    target = K/Ks*(1-chi)*np.log(J)
    W = lambertw(coefficient*(pressure+h)/phi0*np.exp(target/phi0))
    assert np.max(abs(W.imag)) < 1e-13
    mineral = np.exp(target/phi0-W.real)
    assert np.min(phi0+coefficient*(pressure+h)*mineral) > 0
    residual = abs(phi0*np.log(mineral)+coefficient*(pressure+h)*mineral-target)
    return mineral, 1-phi0*mineral/J, residual


def controls(data):
    maximum = 0.
    for stretch in (.98, 1., 1.02):
        for d in (0., .4, 1.):
            for pressure in (-.001, .002):
                F = np.array([[stretch, .003], [0., 1.001]])
                gradient = np.array([.01, -.02])
                mineral, pore, residual = reconstruct(F[None], np.array([d]), gradient[None], np.array([pressure]), data)
                tensor = np.eye(3)
                tensor[:2, :2] = F
                scalar = evaluate(tensor, d, np.r_[gradient, 0.], pressure, 0., data)
                maximum = max(maximum, float(abs(mineral[0]-scalar['volumes'][0])))
                assert residual[0] < 2e-13
                if d == 1:
                    assert abs(np.linalg.det(F)*pore[0]-(np.linalg.det(F)-data.phi0[0])) < 2e-14
    assert maximum < 2e-12
    # A fully damaged compressed state must be reported as negative pore
    # volume; a positive determinant alone is insufficient.
    F = np.eye(2)[None]
    F[0, 1, 1] = data.phi0[0]/1.001
    _, pore, _ = reconstruct(F, np.ones(1), np.zeros((1, 2)), np.zeros(1), data)
    assert pore[0] < 0
    return dict(scalar_Brent_cases=18, maximum_root_difference=maximum,
                fully_damaged_volume_identity_passed=True,
                positive_J_negative_pore_control_detected=True)


def diagnose(name):
    receipt_path = Path('validation/evidence/reference-model')/(name+'.json')
    run = json.loads(receipt_path.read_text())
    p = run['parameters']
    phi0 = p['calibration_solid_fraction']
    data = Data(G=np.array([p['G'], 0.]), K=np.array([p['K'], 0.]),
        Ks=np.array([p['K_s'], 1.]), phi0=np.array([phi0, 0.]), rho0=np.ones(4),
        fluid_bulk=np.zeros(2), Gc=np.array([p['Gc_reference']/phi0, 0.]),
        ell=np.repeat(p['ell_s'], 2), shape=np.repeat(1.01, 2),
        capillary_offset=0., capillary_curvature=0.)
    independent = controls(data)
    exodus = Path('build/reference-model/wilson-landis')/(name+'.e')
    before = hashlib.sha256(exodus.read_bytes()).hexdigest()
    with Dataset(exodus) as mesh:
        names = list(chartostring(mesh['name_nod_var'][:]))
        times = np.asarray(mesh['time_whole'][:])
        conn = np.asarray(mesh['connect1'][:])-1
        xy = np.stack([np.asarray(mesh['coordx'][:]), np.asarray(mesh['coordy'][:])], axis=-1)[conn]
        nod = {n: np.asarray(mesh[f'vals_nod_var{names.index(n)+1}'][:])[:, conn] for n in ('ux', 'uy', 'd', 'p')}
        ids = np.asarray(mesh['elem_num_map'][:])-1
    widths = np.ptp(xy[:, :4], axis=1)
    nodes, _ = rule(p.get('quadrature_order','FIFTH'),p.get('quadrature_type','GAUSS'))
    points = [(x, y, 'volume') for x in nodes for y in nodes]
    points += [(x, y, 'facet') for x in (-1., 1.) for y in nodes]
    points += [(x, y, 'facet') for y in (-1., 1.) for x in nodes]
    points += [(x, y, 'corner') for x in (-1., 1.) for y in (-1., 1.)]
    history, reference_defect, root_defect = [], 0., 0.
    for frame, time in enumerate(times):
        u = np.stack([nod['ux'][frame], nod['uy'][frame]], axis=-1)
        minimum = {}
        for x, y, entity in points:
            _, raw_g2, q1, raw_g1 = shapes(x, y, 2.)
            g2 = raw_g2[None]*2/widths[:, None, :]
            g1 = raw_g1[None]*2/widths[:, None, :]
            F = np.eye(2)[None]+np.einsum('eai,eaj->eij', u, g2)
            J = np.linalg.det(F)
            damage = nod['d'][frame, :, :4]@q1
            assert damage.min() > -1e-12 and damage.max() < 1+1e-12
            gradient = np.einsum('eai,ea->ei', g1, nod['d'][frame, :, :4])
            pressure = nod['p'][frame, :, :4]@q1
            mineral, pore, residual = reconstruct(F, damage, gradient, pressure, data)
            root_defect = max(root_defect, float(np.max(residual)))
            e = int(np.argmin(pore))
            if entity not in minimum or pore[e] < minimum[entity]['pore_fraction']:
                minimum[entity] = dict(pore_fraction=float(pore[e]), J=float(J[e]),
                    damage=float(damage[e]), pressure=float(pressure[e]),
                    mineral_volume=float(mineral[e]), element_global_id=int(ids[e]),
                    reference_position=(q1@xy[e, :4]).tolist(),
                    element_reference_point=[float(x), float(y)], F=F[e].tolist())
            for e in sorted({0, len(conn)//2, int(np.argmin(pore))}):
                tensor = np.eye(3)
                tensor[:2, :2] = F[e]
                scalar = evaluate(tensor, damage[e], np.r_[gradient[e], 0.], pressure[e], 0., data)
                reference_defect = max(reference_defect, float(abs(scalar['volumes'][0]-mineral[e])))
        history.append(dict(time=float(time), frame=frame, minimum_pore_by_entity=minimum))
    assert reference_defect < 2e-12 and root_defect < 2e-13
    assert hashlib.sha256(exodus.read_bytes()).hexdigest() == before
    minimum = min(v['pore_fraction'] for h in history for v in h['minimum_pore_by_entity'].values())
    result = dict(scope='Prescribed-pressure mechanical/damage fixture; independent finite mineral and pore volumes at every saved time, Gauss volume/face points and separate corners',
        case=name, execution_exit_code=run['exit_code'], final_time=float(times[-1]),
        all_saved_accepted_states_included=True, initial_saved_field_included=True,
        quadrature_type=p.get('quadrature_type','GAUSS'), quadrature_points_per_axis=len(nodes),
        history=history, minimum_sampled_pore_fraction=minimum,
        sampled_pore_admissibility_passed=minimum>0,
        maximum_Brent_root_difference=reference_defect, maximum_mineral_root_residual=root_defect,
        independent_controls=independent,
        limitation='No positivity certification between spatial samples, quadrature convergence, equilibrium/KKT verification, or conservative fluid-flow balance follows from this diagnostic. Initial saved fields need not be equilibrated.',
        sha256={str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in
            (receipt_path, exodus, Path(__file__), Path(__file__).resolve().parents[1]/'model.py',
             Path(__file__).resolve().parents[1]/'verify_fracture_transport.py',
             Path(__file__).resolve().parents[1]/'integration_rule.py')})
    target = receipt_path.with_name(name+'-mechanical-admissibility-all-states.json')
    assert not target.exists(), 'Preserve an existing diagnostic receipt'
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(case=name, frames=len(history), minimum_pore_fraction=minimum,
                         maximum_Brent_root_difference=reference_defect), indent=2), flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('cases', nargs='+')
    for case in parser.parse_args().cases:
        diagnose(case)
