"""Verify nodal damage constraints and retain finite-step endpoint work.

Assemble the manuscript pressure-potential derivative and viscous damage row
before applying bounds. Report upper-bound reactions and their backward-Euler
endpoint work. The nodal constraint gate is separate from the existing mechanical work gate.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import numpy as np
from netCDF4 import Dataset, chartostring
from batched_compliant_essential_work import Reference
from damaged_grain_field_reference import directional
from damage_bound_ledger import measure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--mechanical', required=True)
    parser.add_argument('--states', type=int, nargs='+', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    os.sched_setaffinity(0, {6})
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    receipt = E/(args.case+'.json'); run = json.loads(receipt.read_text())
    mechanical_path = E/(args.mechanical+'.json'); mechanical = json.loads(mechanical_path.read_text())
    assert mechanical['case'] == args.case
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for result in [run, mechanical]:
        for p, h in result['bindings'].items(): assert sha(p) == h, p
    field = Path('build/reference-model')/(args.case+'.e')
    with Dataset(field) as f:
        conn = np.asarray(f['connect1'][:], int)-1
        points = np.column_stack([np.asarray(f['coordx'][:]), np.asarray(f['coordy'][:])])
        names = list(chartostring(f['name_nod_var'][:]))
        en = list(chartostring(f['name_elem_var'][:]))
        nod = {n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:]) for n in ['ux', 'uy', 'd', 'pw', 'sg']}
        elem = {n:np.asarray(f[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in ['pressure_cell', 'saturation_cell'] if n in en}
        times = np.asarray(f['time_whole'][:])
    control_path = E/'damage-bound-normal-cone-ledger-controls-r1.json'
    control = json.loads(control_path.read_text()); assert control['passed']
    for p, h in control['bindings'].items(): assert sha(p) == h, p
    X = points[conn]; parameters = run['parameters']; beta = parameters['beta_s']
    reference = Reference(X, parameters, beta)
    corner_ids = conn[:, :4]; unique = np.unique(corner_ids)
    seed = (abs(points[unique, 1]-3) < 1e-8)&(points[unique, 0] >= 2-1e-12)&(points[unique, 0] <= 4+1e-12)
    elements = np.arange(len(conn)); records = []; nodal_vectors = []
    for k in args.states:
        assert 1 <= k < len(times)
        dt = times[k]-times[k-1]
        u = np.stack([nod['ux'][k, conn], nod['uy'][k, conn]], axis=-1)
        damage = nod['d'][k, corner_ids]; old = nod['d'][k-1, corner_ids]
        pw = nod['pw'][k, corner_ids]+elem['pressure_cell'][k, :, None]
        S = nod['sg'][k, corner_ids]
        if 'saturation_cell' in elem: S += elem['saturation_cell'][k, :, None]
        local_energy = np.zeros_like(damage); local_viscosity = np.zeros_like(damage)
        for xi, wx in zip(reference.nodes, reference.weights):
            for eta, wy in zip(reference.nodes, reference.weights):
                N, G, P, B, det = reference.geometry(xi, eta, elements)
                count = len(elements)
                F = np.broadcast_to(np.eye(3), (count, 3, 3)).copy()
                F[:, :2, :2] += np.einsum('eni,enj->eij', u, G)
                d = damage@P; grad = np.zeros((count, 3))
                grad[:, :2] = np.einsum('en,enj->ej', damage, B)
                pE = pw@P-reference.data.capillary_offset+reference.data.capillary_curvature*(S@P)**2/2
                J = np.linalg.det(F); rate = (damage-old)@P/dt
                for j in range(4):
                    test = np.full(count, P[j]); gradient = np.zeros((count, 3)); gradient[:, :2] = B[:, j]
                    slope = directional(F, d, grad, pE, reference.mechanical,
                        np.zeros((count, 3, 3)), test, gradient, beta_s=beta)
                    local_energy[:, j] += wx*wy*det*slope
                    local_viscosity[:, j] += wx*wy*det*parameters.get('damage_viscosity', .001)*J*rate*P[j]
        global_energy = np.zeros(len(points)); global_viscosity = np.zeros(len(points))
        np.add.at(global_energy, corner_ids.ravel(), local_energy.ravel())
        np.add.at(global_viscosity, corner_ids.ravel(), local_viscosity.ravel())
        global_residual = global_energy+global_viscosity
        constraint = measure(global_energy[unique], global_viscosity[unique], nod['d'][k, unique],
                             nod['d'][k-1, unique], seed, dt)
        nodal_vectors.append(constraint.pop('vectors'))
        R = global_residual[unique]; d = nod['d'][k, unique]; previous = nod['d'][k-1, unique]
        upper = (d >= 1-1e-12)&~seed
        lower = (d <= previous+1e-12)&~upper&~seed
        free = ~upper&~lower&~seed
        reaction = np.where(upper, np.maximum(-R, 0.), 0.)
        projected = np.where(upper, np.maximum(R, 0.), np.where(lower, np.minimum(R, 0.), R))
        projected[seed] = 0.
        power = float(reaction@((d-previous)/dt))
        damage_power = float(R@((d-previous)/dt))
        raw = mechanical['records'][k-1]; assert raw['time'] == float(times[k])
        records.append(dict(saved_state_index=k, time=float(times[k]), constraint_ledger=constraint,
            free_damage_nodes=int(free.sum()), upper_damage_nodes=int(upper.sum()),
            new_upper_damage_nodes=int(np.count_nonzero(upper&(previous < 1-1e-10))),
            maximum_projected_damage_residual=float(np.max(abs(projected))),
            maximum_free_damage_residual=float(np.max(abs(R[free]))) if np.any(free) else 0.,
            maximum_upper_wrong_sign_residual=float(np.max(np.maximum(R[upper], 0.))) if np.any(upper) else 0.,
            assembled_damage_row_power=damage_power, endpoint_upper_constraint_work=power,
            raw_aggregate_weak_defect=raw['absolute_weak_work_defect'],
            aggregate_defect_plus_upper_constraint_work=raw['absolute_weak_work_defect']+power,
            damage_row_power_plus_upper_constraint_work=damage_power+power,
            maximum_upper_reaction=float(np.max(reaction))))
        print(records[-1], flush=True)
    vectors_path = Path('build/reference-model')/(args.name+'-nodal-ledger.npz')
    assert not vectors_path.exists()
    np.savez_compressed(vectors_path, node_ids=unique, saved_state_indices=np.array(args.states),
                        times=times[args.states], **{key:np.stack([r[key] for r in nodal_vectors]) for key in nodal_vectors[0]})
    paths = [Path(__file__), vectors_path, control_path, Path(__file__).with_name('damage_bound_ledger.py'), receipt, mechanical_path, field,
             Path(__file__).with_name('batched_compliant_essential_work.py'),
             Path(__file__).with_name('damaged_grain_field_reference.py')]
    output.write_text(json.dumps(dict(scope=__doc__, case=args.case, records=records,
        normal_cone_ledger_passed=all(r['constraint_ledger']['passed'] for r in records),
        nodal_ledger_vectors=str(vectors_path),
        diagnostic_only=True, physical_acceptance_established=False,
        existing_mechanical_gate_waived=False, physical_opening_resolution_verified=False,
        equation_traces=['eq:ct-irreversibility', 'eq:ct-damage-weak', 'eq:active-constituent-damage-force'],
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, flush=True)
    assert all(r['constraint_ledger']['passed'] for r in records), 'Preserve failed nodal normal-cone evidence.'


if __name__ == '__main__':
    main()
