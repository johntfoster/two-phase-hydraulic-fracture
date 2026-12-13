"""Independent opening-controlled mechanics, damage and pressure/exterior work.

Use the qualified finite-material envelope derivative and actual reference
quadrature. Signed finite-step energy remainders are measured, not asserted
to be dissipation. This mechanical bath solves no fluid mass transport.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from netCDF4 import Dataset
from model import Data
from stable_gradient_pressure_potential import directional, evaluate
from circular_kgd_fields import basis, edge_point
from integration_rule import rule
from verify_exterior_loaded_reference import stiffness, remote
from verify_explicit_circular_native_history import fields
from stable_gradient_circular_assembly import assemble
from audit_explicit_pressurized_equilibrium import inactive


def exterior(X, conn, u, amplitudes, p, pressure, q, w):
    radius, modes = p['radius'], p['modes']
    coefficient = p['reference_coefficients']
    D, norms = stiffness(coefficient['G'], coefficient['K'], radius, modes)
    affine, _ = remote(coefficient['G'], coefficient['K'], coefficient['B'], pressure, 0., 0.)
    R = np.zeros_like(u)
    moment, far = np.zeros(len(amplitudes)), np.zeros(len(amplitudes))
    faces = 0
    for side, ids in enumerate([(0, 1, 4), (1, 2, 5), (2, 3, 6), (3, 0, 7)]):
        elements = np.flatnonzero(np.max(abs(np.linalg.norm(X[:, ids], axis=-1)-radius), axis=1) < 1e-8)
        faces += len(elements)
        if not len(elements):
            continue
        tangent_direction = np.array([(1., 0.), (0., 1.), (-1., 0.), (0., -1.)][side])
        for z, weight in zip(q, w):
            N, G, _, _ = [v[0] for v in basis(*edge_point(side, z))]
            position = np.einsum('n,eni->ei', N, X[elements])
            radius_q = np.linalg.norm(position, axis=-1)
            jac = np.einsum('eni,nj->eij', X[elements], G)
            tangent = jac@tangent_direction
            ds = np.linalg.norm(tangent, axis=-1)
            normal = np.stack([tangent[:, 1], -tangent[:, 0]], axis=-1)/ds[:, None]
            er = position/radius_q[:, None]
            et = np.stack([-er[:, 1], er[:, 0]], axis=-1)
            theta = np.arctan2(position[:, 1], position[:, 0])
            H = np.zeros((len(elements), 2, len(amplitudes)))
            H[:, :, 0] = er
            for k in range(modes):
                H[:, :, 1+2*k] = er*np.cos(2*(k+1)*theta)[:, None]
                H[:, :, 2+2*k] = et*np.sin(2*(k+1)*theta)[:, None]
            measure = weight*ds*radius*np.einsum('ei,ei->e', position, normal)/(radius_q**2)
            traction = H@(D@amplitudes)
            for node in range(9):
                for component in range(2):
                    np.add.at(R[:, component], conn[elements, node], measure*N[node]*traction[:, component])
            displacement = np.einsum('n,eni->ei', N, u[conn[elements]])
            far_displacement = position@affine.T
            moment += np.einsum('e,eij,ei->j', measure, H, displacement)
            far += np.einsum('e,eij,ei->j', measure, H, far_displacement)
    assert faces == p['exterior_faces']
    return R, D@(moment-far-norms*amplitudes), moment, far, D, norms


def integrals(X, conn, u, d, old_u, old_d, pressure, data, q, w):
    energy = volume = work = 0.
    count = len(conn)
    for xi, wx in zip(q, w):
        for eta, wy in zip(q, w):
            _, G, P, B = [v[0] for v in basis(xi, eta)]
            jac = np.einsum('eni,nj->eij', X, G)
            inverse = np.linalg.inv(jac)
            Gx, Bx = G@inverse, B@inverse
            H = np.zeros((count, 3, 3))
            H[:, :2, :2] = np.einsum('eni,enj->eij', u[conn], Gx)
            dH = np.zeros_like(H)
            dH[:, :2, :2] = np.einsum('eni,enj->eij', (u-old_u)[conn], Gx)
            damage = d[conn[:, :4]]@P
            delta_d = (d-old_d)[conn[:, :4]]@P
            gradient, delta_g = np.zeros((count, 3)), np.zeros((count, 3))
            gradient[:, :2] = np.einsum('en,enj->ej', d[conn[:, :4]], Bx)
            delta_g[:, :2] = np.einsum('en,enj->ej', (d-old_d)[conn[:, :4]], Bx)
            dv = wx*wy*np.linalg.det(jac)
            state = evaluate(H, damage, gradient, pressure, data)
            energy += float(np.dot(dv, state['energy']))
            volume += float(np.dot(dv, state['water_volume']))
            work += float(np.dot(dv, directional(H, damage, gradient, pressure, data,
                                                 dH, delta_d, delta_g, beta_s=0.)))
    return energy, volume, work


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--history-gate', required=True)
    parser.add_argument('--domain-gate', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    receipt = E/(args.case+'.json')
    run = json.loads(receipt.read_text())
    p = run['parameters']
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert p['stage'] == 'opening_control_loading' and p['beta_s'] == 0
    assert p['remote_total_stress'] == 0 and p['quadrature_order'] in ['FIFTH', 'NINTH', 'ELEVENTH', 'FIFTEENTH']
    assert p['quadrature_type'] == 'GAUSS'
    gates = [E/(name+'.json') for name in [args.history_gate, args.domain_gate]]
    qualification = E/'circular-stable-gradient-assembly-controls-r1.json'
    point_qualification = E/'circular-stable-gradient-potential-controls-r2.json'
    for path in [receipt, qualification, point_qualification, *gates]:
        record = json.loads(path.read_text())
        if path != receipt:
            assert record['passed']
        if path in gates:
            assert record['case'] == args.case
        for bound, digest in record['bindings'].items():
            assert sha(bound) == digest, bound
    field = Path('build/reference-model/wilson-landis')/(args.case+'.e')
    points, conn, nod, glob, times = fields(field)
    with Dataset(field) as f:
        from netCDF4 import chartostring
        names = list(chartostring(f['name_glo_var'][:]))
        compiled_energy = np.asarray(f['vals_glo_var'][:, names.index('stored_energy')])
        solved_pressure = np.asarray(f['vals_glo_var'][:, names.index('pressure_load')])
    X = points[conn]
    data = Data(G=np.array([p['G'], 0.]), K=np.array([p['K'], 0.]),
                Ks=np.array([p['K_s'], 1.]), phi0=np.array([p['reference_solid_fraction'], 0.]),
                Gc=np.array([p['Gc']/p['reference_solid_fraction'], 0.]),
                ell=np.full(2, p['ell_s']), shape=np.full(2, 1.01),
                fluid_bulk=np.zeros(2), capillary_offset=0., capillary_curvature=0.)
    q, w = rule(p['quadrature_order'], p['quadrature_type'])
    vertices = np.unique(conn[:, :4])
    fixed = (abs(points[vertices, 1]) < 1e-10) & (points[vertices, 0] <= p['half_length']+1e-10)
    free = np.stack([abs(points[:, 0]) > 1e-10, abs(points[:, 1]) > 1e-10], axis=-1)
    states, records = [], []
    for k, time in enumerate(times):
        u = np.stack([nod['ux'][k], nod['uy'][k]], axis=-1)
        old_u = u if k == 0 else np.stack([nod['ux'][k-1], nod['uy'][k-1]], axis=-1)
        old_d = nod['d'][max(k-1, 0)]
        pressure = float(solved_pressure[k])
        c = np.array([glob['modal_'+str(i)][k] for i in range(1+2*p['modes'])])
        Re, modal, moment, far, D, norms = exterior(X, conn, u, c, p, pressure, q, w)
        energy, volume, work = integrals(X, conn, u, nod['d'][k], old_u, old_d, pressure, data, q, w)
        states.append(dict(energy=energy, volume=volume, work=work, moment=moment, far=far, c=c))
        if not k:
            continue
        Ru, local, gradient = assemble(X, conn, len(points), u, nod['d'][k], nod['pw'][k], data, q, w)
        damage = inactive((local+gradient)[vertices], nod['d'][k, vertices], old_d[vertices], fixed)
        mechanical = float(np.max(abs((Ru+Re)[free])))/p['opening_scale']
        modal_max = float(np.max(abs(modal)))/p['opening_scale']
        damage_max = float(np.max(abs(damage)))/p['Gc']
        damage_l2 = float(np.linalg.norm(damage))*p['damage_residual_scale']
        dt = float(time-times[k-1])
        old = states[k-1]
        dc = c-old['c']
        field_power = float((moment-old['moment'])@D@c)/dt
        far_power = float((far-old['far'])@D@c)/dt
        exterior_rate = float(.5*c@(norms*(D@c))-.5*old['c']@(norms*(D@old['c'])))/dt
        exterior_BE = float(.5*dc@(norms*(D@dc)))/dt
        pressure_power = pressure*(volume-old['volume'])/dt
        energy_rate = (energy-old['energy'])/dt
        endpoint_power = work/dt
        material_BE = endpoint_power-energy_rate+pressure_power
        defect = pressure_power-far_power-energy_rate-exterior_rate-material_BE-exterior_BE
        scale = max(abs(pressure_power), abs(far_power), abs(field_power), 1e-20)
        weak = abs(endpoint_power+field_power)/max(abs(endpoint_power), abs(field_power), 1e-20)
        identity = abs(field_power-far_power-exterior_rate-exterior_BE)/scale
        energy_error = abs(energy-compiled_energy[k])/max(abs(energy), 1e-20)
        passed = bool(mechanical < 1e-10 and modal_max < 1e-10 and damage_max < 1e-4
                      and damage_l2 < 1e-12 and energy_error < 2e-9
                      and weak < 2e-6 and abs(defect)/scale < 2e-6 and identity < 2e-8)
        records.append(dict(time=float(time), passed=passed, normalized_mechanical_max=mechanical,
            normalized_modal_max=modal_max, damage_KKT_divided_by_Gc=damage_max,
            common_scaled_inactive_damage_l2=damage_l2, relative_energy_error=energy_error,
            relative_weak_work_defect=weak, relative_combined_energy_defect=abs(defect)/scale,
            relative_exterior_identity_defect=identity, water_pressure_work=pressure_power,
            prescribed_far_motion_power=far_power, exterior_field_power=field_power,
            endpoint_pressure_transform_work=endpoint_power,
            signed_material_backward_Euler_remainder=material_BE,
            exterior_backward_Euler_remainder=exterior_BE))
    paths = [Path(__file__), receipt, field, qualification, point_qualification, *gates]
    paths += [Path(__file__).with_name(n+'.py') for n in
              ['verify_explicit_circular_native_history', 'audit_explicit_pressurized_equilibrium',
               'circular_kgd_fields', 'batched_pressure_potential', 'pressure_potential_direction',
               'verify_exterior_loaded_reference', 'stable_gradient_pressure_potential',
               'stable_gradient_circular_assembly']]
    paths += [Path(__file__).parents[1]/n for n in ['model.py', 'damaged_grain_field_reference.py', 'integration_rule.py']]
    result = dict(scope=__doc__, case=args.case, passed=all(r['passed'] for r in records),
        records=records, relative_work_gate=2e-6, relative_exterior_identity_gate=2e-8,
        numerical_primitive='displacement gradient H; unchanged finite energy and force gates',
        propagation_or_source_figure_recovery=False,
        bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, result['passed'], records, flush=True)
    assert result['passed'], 'Preserve failed independent loaded work/equilibrium gates.'


if __name__ == '__main__':
    main()
