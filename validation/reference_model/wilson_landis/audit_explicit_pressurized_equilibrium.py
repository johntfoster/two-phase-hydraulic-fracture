"""Independent weak mechanics and damage inequality for the clamped fixture.

Use the actual reference QUAD9 map, recorded quadrature and previous accepted
damage. The initial saved guess is the lower bound, not an equilibrium claim.
No fluid mass or propagation acceptance follows from this mechanical audit.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from netCDF4 import Dataset, chartostring
import pressurized_explicit_grain
from model import Data
from damaged_grain_field_reference import directional
from circular_kgd_fields import basis
from integration_rule import rule


def inactive(residual, damage, lower, fixed):
    value = residual.copy()
    value[(damage <= lower+1e-8) & (value > 0)] = 0
    value[(damage >= 1-1e-8) & (value < 0)] = 0
    value[fixed] = 0
    return value


def assemble(X, conn, count_nodes, u, d, pressure, data, nodes, weights):
    count = len(conn)
    mechanics = np.zeros((count_nodes, 2))
    local = np.zeros(count_nodes)
    gradient_part = np.zeros(count_nodes)
    for xi, wx in zip(nodes, weights):
        for eta, wy in zip(nodes, weights):
            _, G, P, B = [v[0] for v in basis(xi, eta)]
            jac = np.einsum('eni,nj->eij', X, G)
            det = np.linalg.det(jac)
            assert np.all(det > 0)
            inverse = np.linalg.inv(jac)
            Gx, Bx = G@inverse, B@inverse
            F = np.broadcast_to(np.eye(3), (count, 3, 3)).copy()
            F[:, :2, :2] += np.einsum('eni,enj->eij', u[conn], Gx)
            damage = d[conn[:, :4]]@P
            gradient = np.zeros((count, 3))
            gradient[:, :2] = np.einsum('en,enj->ej', d[conn[:, :4]], Bx)
            pressure_q = pressure[conn[:, :4]]@P
            dv = wx*wy*det
            zF, zd, zg = np.zeros_like(F), np.zeros(count), np.zeros_like(gradient)
            for node in range(9):
                for component in range(2):
                    delta = zF.copy()
                    delta[:, component, :2] = Gx[:, node]
                    value = directional(F, damage, gradient, pressure_q, data,
                                        delta, zd, zg, beta_s=0.)
                    np.add.at(mechanics[:, component], conn[:, node], dv*value)
            for node in range(4):
                value = directional(F, damage, gradient, pressure_q, data,
                                    zF, np.full(count, P[node]), zg, beta_s=0.)
                np.add.at(local, conn[:, node], dv*value)
                delta = zg.copy()
                delta[:, :2] = Bx[:, node]
                value = directional(F, damage, gradient, pressure_q, data,
                                    zF, zd, delta, beta_s=0.)
                np.add.at(gradient_part, conn[:, node], dv*value)
    return mechanics, local, gradient_part


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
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
    assert p['beta_s'] == 0 and p['material_interface'] == 'one_solid_s_g_w'
    assert p['outer_boundary'] == 'clamped finite square quarter domain'
    assert not p['damage_frozen'] and p['target_half_opening'] > 0
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    field = Path('build/reference-model/wilson-landis')/(args.case+'.e')
    field_hash = sha(field)
    with Dataset(field) as f:
        assert f['connect1'].elem_type == 'QUAD9'
        conn = np.asarray(f['connect1'][:], int)-1
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        names = list(chartostring(f['name_nod_var'][:]))
        nod = {n: np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:])
               for n in ['ux', 'uy', 'd', 'p']}
        times = np.asarray(f['time_whole'][:])
        globals_ = list(chartostring(f['name_glo_var'][:]))
        loads = np.asarray(f['vals_glo_var'][:, globals_.index('pressure_load')])
    assert len(times) > 1 and np.all(np.diff(times) > 0) and times[0] == 0
    data = Data(G=np.array([p['G'], 0.]), K=np.array([p['K'], 0.]),
                Ks=np.array([p['K_s'], 1.]),
                phi0=np.array([p['calibration_solid_fraction'], 0.]),
                Gc=np.array([p['Gc_reference']/p['calibration_solid_fraction'], 0.]),
                ell=np.full(2, p['ell_s']), shape=np.full(2, 1.01),
                fluid_bulk=np.zeros(2), capillary_offset=0., capillary_curvature=0.)
    nodes, weights = rule(p['quadrature_order'], p['quadrature_type'])
    X = points[conn]
    outer = np.any(abs(points-p['radius']) < 1e-10, axis=1)
    free = np.stack([(abs(points[:, 0]) > 1e-10) & ~outer,
                     (abs(points[:, 1]) > 1e-10) & ~outer], axis=-1)
    vertices = np.unique(conn[:, :4])
    fixed = (abs(points[vertices, 1]) < 1e-10) & (points[vertices, 0] <= p['half_length']+1e-10)
    control = np.flatnonzero((abs(points[:, 0]) < 1e-10) &
                            (abs(points[:, 1]-p['ell_s']) < 1e-10))
    assert len(control) == 1
    rows = []
    for k in range(1, len(times)):
        u = np.stack([nod['ux'][k], nod['uy'][k]], axis=-1)
        Ru, local, gradient = assemble(X, conn, len(points), u, nod['d'][k],
                                       nod['p'][k], data, nodes, weights)
        d, lower = nod['d'][k, vertices], nod['d'][k-1, vertices]
        damage = inactive((local+gradient)[vertices], d, lower, fixed)
        mechanics = float(np.max(abs(Ru[free])))/p['small_opening_scale']
        kkt = float(np.max(abs(damage)))/p['Gc_reference']
        damage_l2 = float(np.linalg.norm(damage))
        bound = float(max(0, np.max(lower-d), np.max(d-1)))
        seed = float(np.max(abs(d[fixed]-1)))
        bc_error = float(np.max(abs(u[~free])))
        opening_error = abs(float(u[control[0], 1])-p['target_half_opening']*times[k])
        uniform_error = float(np.max(abs(nod['p'][k]-loads[k])))
        absolute_gate = 1e-10*p['small_opening_scale']
        passed = bool(mechanics < 1e-10 and kkt < 1e-4 and damage_l2 < absolute_gate
                      and bound <= 32*np.finfo(float).eps and seed == 0 and bc_error == 0
                      and opening_error < absolute_gate and uniform_error < absolute_gate)
        rows.append(dict(time=float(times[k]), passed=passed,
                         normalized_mechanical_max=mechanics, damage_KKT_divided_by_Gc=kkt,
                         inactive_damage_l2=damage_l2, bound_violation=bound, fixed_seed_error=seed,
                         essential_displacement_error=bc_error, opening_constraint_error=opening_error,
                         uniform_pressure_error=uniform_error))
    assert sha(field) == field_hash
    paths = [Path(__file__), receipt, field,
             Path(__file__).parents[1]/'damaged_grain_field_reference.py',
             Path(__file__).parents[1]/'model.py', Path(__file__).parents[1]/'integration_rule.py',
             Path(__file__).with_name('circular_kgd_fields.py'),
             Path(__file__).with_name('pressure_potential_direction.py'),
             Path(__file__).with_name('batched_pressure_potential.py')]
    passed = all(row['passed'] for row in rows)
    result = dict(scope=__doc__, case=args.case, passed=passed, records=rows,
                  all_noninitial_saved_states_audited=True,
                  initial_state_used_as_lower_bound_only=True,
                  gates=dict(normalized_mechanical_max=1e-10, damage_KKT_divided_by_Gc=1e-4,
                             inactive_damage_l2=1e-10*p['small_opening_scale'],
                             maximum_bound_violation=32*np.finfo(float).eps),
                  full_source_figure_or_propagation_verified=False,
                  bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, passed, rows, flush=True)
    assert passed, 'Preserve failed independent equilibrium evidence.'


if __name__ == '__main__':
    main()
