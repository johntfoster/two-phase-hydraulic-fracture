"""Independent equilibrium of a completed zero-pressure circular preparation.

Trace: ct-native-wl-specific-energy, active-constituent-piola,
active-constituent-damage-force and the conservative circular exterior.
This checks the saved finite-material state, not propagation or global stability.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data
from circular_kgd_fields import basis, edge_point
from stable_gradient_pressure_potential import directional, evaluate
from integration_rule import rule
from verify_circular_exterior import restoring_matrix


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(case):
    receipt = Path('validation/evidence/reference-model')/(case+'.json')
    run = json.loads(receipt.read_text()); p = run['parameters']
    assert run['exit_code'] == 0 and p['stage'] == 'mechanical_preparation'
    assert p['material_interface'] == 'one_solid_s_g_w'
    assert p['remote_total_stress'] == p['exterior_pressure_perturbation'] == 0
    exodus = Path('build/reference-model/wilson-landis')/(case+'.e')
    assert sha(exodus) == run['bindings'][str(exodus)]
    with Dataset(exodus) as f:
        assert f['connect1'].elem_type == 'QUAD9'
        conn = np.asarray(f['connect1'][:], int)-1
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        names = list(chartostring(f['name_nod_var'][:]))
        nodal = {n: np.asarray(f[f'vals_nod_var{names.index(n)+1}'][-1])
                 for n in ['ux', 'uy', 'd']}
        gnames = list(chartostring(f['name_glo_var'][:]))
        global_values = dict(zip(gnames, np.asarray(f['vals_glo_var'][-1])))
    X = points[conn]; u = np.stack([nodal['ux'], nodal['uy']], axis=-1)[conn]
    d = nodal['d'][conn[:, :4]]; count = len(conn)
    data = Data(G=np.array([p['G'], 0.]), K=np.array([p['K'], 0.]),
        Ks=np.array([p['K_s'], 1.]), phi0=np.array([p['reference_solid_fraction'], 0.]),
        Gc=np.array([p['Gc']/p['reference_solid_fraction'], 0.]),
        ell=np.full(2, p['ell_s']), shape=np.full(2, 1.01),
        fluid_bulk=np.zeros(2), capillary_offset=0., capillary_curvature=0.)
    Ru = np.zeros((len(points), 2)); local = np.zeros(len(points)); grad = np.zeros(len(points))
    energy = 0.; q, weights = rule(p['quadrature_order'], p['quadrature_type'])
    for xi, wx in zip(q, weights):
        for eta, wy in zip(q, weights):
            N, G, P, B = [v[0] for v in basis(xi, eta)]
            jac = np.einsum('eni,nj->eij', X, G)
            det = np.linalg.det(jac); assert det.min() > 0
            inverse = np.linalg.inv(jac); Gx = G@inverse; Bx = B@inverse
            F = np.zeros((count, 3, 3))  # Primitive displacement gradient H.
            F[:, :2, :2] += np.einsum('eni,enj->eij', u, Gx)
            damage = d@P; gradient = np.zeros((count, 3))
            gradient[:, :2] = np.einsum('en,enj->ej', d, Bx)
            zero_F = np.zeros_like(F); zero_d = np.zeros(count); zero_g = np.zeros_like(gradient)
            dv = wx*wy*det
            for node in range(9):
                for component in range(2):
                    delta = np.zeros_like(F); delta[:, component, :2] = Gx[:, node]
                    value = dv*directional(F, damage, gradient, 0., data, delta, zero_d, zero_g)
                    np.add.at(Ru[:, component], conn[:, node], value)
            for node in range(4):
                v = dv*directional(F, damage, gradient, 0., data, zero_F,
                                   np.full(count, P[node]), zero_g)
                np.add.at(local, conn[:, node], v)
                delta = np.zeros_like(gradient); delta[:, :2] = Bx[:, node]
                v = dv*directional(F, damage, gradient, 0., data, zero_F, zero_d, delta)
                np.add.at(grad, conn[:, node], v)
            energy += float(dv@evaluate(F, damage, gradient, 0., data)['energy'])

    radius = p['radius']; modes = p['modes']; size = 2*modes+1
    D = np.zeros((size, size)); lam = p['exterior_K']-2*p['exterior_G']/3
    D[0, 0] = restoring_matrix(0, p['exterior_G'], lam, radius)[0, 0]
    for h in range(modes):
        D[1+2*h:3+2*h, 1+2*h:3+2*h] = restoring_matrix(2*(h+1), p['exterior_G'], lam, radius)
    amplitudes = np.array([global_values['modal_'+str(i)] for i in range(size)])
    norms = np.full(size, np.pi*radius/4); norms[0] *= 2
    moments = np.zeros(size); exterior_faces = 0
    for side, ids in enumerate([(0, 1, 4), (1, 2, 5), (2, 3, 6), (3, 0, 7)]):
        e = np.flatnonzero(np.max(abs(np.linalg.norm(X[:, ids], axis=-1)-radius), axis=1) < 1e-8)
        exterior_faces += len(e)
        if not len(e):
            continue
        tangent_direction = np.array([(1., 0.), (0., 1.), (-1., 0.), (0., -1.)][side])
        for z, w in zip(q, weights):
            xi, eta = edge_point(side, z); N, G, _, _ = [v[0] for v in basis(xi, eta)]
            x = np.einsum('n,eni->ei', N, X[e]); r = np.linalg.norm(x, axis=-1)
            jac = np.einsum('eni,nj->eij', X[e], G)
            tangent = jac@tangent_direction; ds = np.linalg.norm(tangent, axis=-1)
            normal = np.stack([tangent[:, 1], -tangent[:, 0]], axis=-1)/ds[:, None]
            radial = x/r[:, None]; azimuthal = np.stack([-radial[:, 1], radial[:, 0]], axis=-1)
            theta = np.arctan2(x[:, 1], x[:, 0]); V = np.zeros((len(e), 2, size)); V[:, :, 0] = radial
            for h in range(modes):
                V[:, :, 1+2*h] = radial*np.cos(2*(h+1)*theta)[:, None]
                V[:, :, 2+2*h] = azimuthal*np.sin(2*(h+1)*theta)[:, None]
            weight = w*ds*radius*np.einsum('ei,ei->e', x, normal)/(r*r)
            traction = V@(D@amplitudes)
            for node in range(9):
                for component in range(2):
                    np.add.at(Ru[:, component], conn[e, node], weight*N[node]*traction[:, component])
            displacement = np.einsum('n,eni->ei', N, u[e])
            moments += np.einsum('e,eij,ei->j', weight, V, displacement)
    assert exterior_faces == p['exterior_faces']
    modal_residual = D@(moments-norms*amplitudes)
    eta = p.get('opening_scale', 1.)
    free = np.stack([abs(points[:, 0]) > 1e-12, abs(points[:, 1]) > 1e-12], axis=-1)
    mechanics = float(np.max(abs(Ru[free])))/eta
    modal = float(np.max(abs(modal_residual)))/eta
    vertices = np.unique(conn[:, :4]); damage = nodal['d'][vertices]
    starter = (abs(points[vertices, 1]) < 1e-10)&(points[vertices, 0] <= p['initial_half_length']+1e-10)
    lower, upper = damage < 1e-8, damage > 1-1e-8
    def kkt(residual):
        v = abs(residual[vertices]); r = residual[vertices]
        v[lower] = np.maximum(-r[lower], 0.); v[upper] = np.maximum(r[upper], 0.)
        v[starter] = 0.
        return float(v.max())/p['Gc']
    defect = kkt(local+grad)
    bounds = damage.min() >= -32*np.finfo(float).eps and damage.max() <= 1+32*np.finfo(float).eps
    fixed_error = float(np.max(abs(damage[starter]-1)))
    compiled = float(run['history'][-1]['energy']); relative_energy = abs(energy-compiled)/abs(compiled)
    passed = bool(mechanics < 1e-10 and modal < 1e-10 and defect < 1e-4
                  and bounds and fixed_error == 0. and relative_energy < 1e-10)
    dependencies = [Path(__file__), receipt, exodus, Path(__file__).parents[1]/'model.py', Path(__file__).parents[1]/'integration_rule.py', Path(__file__).parents[1]/'damaged_grain_field_reference.py']
    dependencies += [Path(__file__).with_name(n+'.py') for n in
                     ['circular_kgd_fields', 'stable_gradient_pressure_potential', 'verify_circular_exterior']]
    return dict(scope=__doc__, case=case, passed=passed,
        comparison_normalized_displacement_residual=mechanics,
        comparison_normalized_modal_residual=modal, damage_KKT_divided_by_Gc=defect,
        omission_controls=dict(without_gradient=kkt(local), without_local=kkt(grad)),
        relative_energy_difference=relative_energy, reference_energy=energy,
        damage_bounds_passed=bool(bounds), fixed_seed_error=fixed_error,
        solver_residual_row_scaling=p.get('residual_row_scaling'),
        gates=dict(normalized_displacement_and_modal=1e-10, damage_KKT_divided_by_Gc=1e-4,
                   relative_energy=1e-10),
        propagation_or_global_stability_verified=False,
        bindings={str(p): sha(p) for p in dependencies})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True); args = parser.parse_args()
    out = Path('validation/evidence/reference-model')/(args.name+'.json'); assert not out.exists()
    result = audit(args.case); out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, result['passed'], result['damage_KKT_divided_by_Gc'], flush=True)
    assert result['passed'], 'Preserve failed preparation audit without weakening gates.'


if __name__ == '__main__':
    main()
