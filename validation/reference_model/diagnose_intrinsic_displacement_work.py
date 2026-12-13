"""Resolve aggregate displacement-row work in a saved intrinsic-flow state.

Assemble the material envelope derivative and partial viscous stresses of
eq:ct-total-momentum against each Q2 displacement test. Report free nodal
forces and their contraction with the saved solid velocity. This diagnostic
does not replace any mass, damage, work or solver acceptance gate.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np

from batched_compliant_essential_work import Reference
from batched_bracketed_compliant_reference import evaluate
from damaged_grain_field_reference import directional
from verify_intrinsic_pressure_input import read_parts
from verify_prepared_intrinsic_transfer import read


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--state', type=int, default=2)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(args.case+'.json')
    run = json.loads(source.read_text())
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    p = run['parameters']
    assert not p['matched'] and p['condense_solid_velocity'] and not p['freeze']
    deck = Path(run['command'][run['command'].index('-i')+1])
    parts = read_parts(deck.read_text())
    phases = ('g','w') if p['gas'] else ('w',)
    for variable in ['ux','uy']:
        kernels = [v for v in parts['Kernels'].values() if v.get('variable') == variable]
        assert len(kernels) == 1 and kernels[0]['type'] == 'ADFractureMixtureMomentum'
        assert kernels[0]['include_inertia'] == 'false'
        assert set(kernels[0]['fluid_phases'].strip("'").split()) == set(phases)
    assert not any(v.get('variable') in ['ux','uy'] for v in parts['DGKernels'].values())
    field = Path('build/reference-model')/(args.case+'.e')
    f = read(field)
    k = args.state
    assert 0 < k < len(f['times'])
    conn, n, cell = f['conn'], f['nod'], f['cell']
    X = f['points'][conn]
    u = np.stack([n['ux'], n['uy']], axis=-1)
    dt = f['times'][k]-f['times'][k-1]
    velocity = (u[k]-u[k-1])/dt
    boundary = np.any((abs(f['points']) < 1e-12)|(abs(f['points']-6) < 1e-12), axis=-1)
    assert np.all(velocity[boundary] == 0)
    ref = Reference(X, p, p['beta_s'])
    ids = np.arange(len(conn))
    material = np.zeros_like(u[k])
    viscous = np.zeros_like(material)
    direct_material_power = direct_viscous_power = 0.
    for xi, wx in zip(ref.nodes, ref.weights):
        for eta, wy in zip(ref.nodes, ref.weights):
            N, G, P, B, det = ref.geometry(xi, eta, ids)
            F = np.broadcast_to(np.eye(3), (len(conn),3,3)).copy()
            F[:,:2,:2] += np.einsum('eni,enj->eij', u[k,conn], G)
            damage = n['d'][k,conn[:,:4]]@P
            gradient = np.zeros((len(conn),3))
            gradient[:,:2] = np.einsum('en,enj->ej', n['d'][k,conn[:,:4]], B)
            pw = n['pw'][k,conn[:,:4]]@P+cell['pressure_cell'][k]
            S = n['sg'][k,conn[:,:4]]@P+cell.get('saturation_cell', np.zeros_like(cell['pressure_cell']))[k]
            values = evaluate(F,damage,gradient,pw,S,ref.data,p['beta_s'],include_energy=False)
            zero_F = np.zeros_like(F)
            zero_d = np.zeros(len(conn))
            zero_gradient = np.zeros_like(gradient)
            dv = wx*wy*det
            grad_vs = np.zeros_like(F)
            grad_vs[:,:2,:2] = np.einsum('eni,enj->eij',velocity[conn],G)
            direct_material_power += float(dv@directional(F,damage,gradient,values['pE'],ref.mechanical,
                grad_vs,zero_d,zero_gradient,p['beta_s']))
            inverse = np.linalg.inv(F)
            J = np.linalg.det(F)
            g = -ref.m['degradation_shape']*np.expm1(np.log((ref.m['degradation_shape']-1)/ref.m['degradation_shape'])*(1-damage)**2)
            piola = np.zeros_like(F)
            for phase in phases:
                vf = np.stack([n['v'+phase+'x'][k,conn], n['v'+phase+'y'][k,conn]], axis=-1)
                grad = np.zeros_like(F)
                grad[:,:2,:2] = np.einsum('eni,enj->eij',vf,G)
                grad = grad@inverse
                sym = (grad+np.swapaxes(grad,-1,-2))/2
                dev = sym-np.eye(3)*np.trace(sym,axis1=-2,axis2=-1)[:,None,None]/3
                fraction = values['fractions'][:,0 if phase == 'g' else 1]
                mu = ref.m['gas_viscosity' if phase == 'g' else 'water_viscosity']
                sigma = (2*(1-g)*fraction*mu)[:,None,None]*dev
                piola += J[:,None,None]*(sigma@np.swapaxes(inverse,-1,-2))
            direct_viscous_power += float(np.sum(dv*np.sum(piola*grad_vs,axis=(-2,-1))))
            for node in range(9):
                for component in range(2):
                    delta = zero_F.copy()
                    delta[:,component,:2] = G[:,node]
                    force = dv*directional(F,damage,gradient,values['pE'],ref.mechanical,
                        delta,zero_d,zero_gradient,p['beta_s'])
                    np.add.at(material[:,component],conn[:,node],force)
                    force = dv*np.sum(piola[:,component,:2]*G[:,node],axis=-1)
                    np.add.at(viscous[:,component],conn[:,node],force)
    total = material+viscous
    output = E/(args.name+'.json')
    vectors = Path('build/reference-model')/(args.name+'.npz')
    assert not output.exists() and not vectors.exists()
    np.savez_compressed(vectors, material=material, viscous=viscous, solid_velocity=velocity,
        free_nodes=~boundary, points=f['points'])
    paths = [Path(__file__), source, field, deck, vectors,
        Path('validation/reference_model/batched_compliant_essential_work.py'),
        Path('validation/reference_model/damaged_grain_field_reference.py'),
        Path('validation/reference_model/batched_bracketed_compliant_reference.py')]
    result = dict(scope=__doc__, case=args.case, saved_state_index=k, time=float(f['times'][k]),
        material_nodal_power=float(np.sum(material*velocity)), viscous_nodal_power=float(np.sum(viscous*velocity)),
        aggregate_nodal_power=float(np.sum(total*velocity)), direct_material_power=direct_material_power,
        direct_viscous_power=direct_viscous_power,
        maximum_free_displacement_row=float(np.max(abs(total[~boundary]))),
        free_displacement_row_l2=float(np.linalg.norm(total[~boundary])),
        algebraic_accuracy_or_reader_precision_cause_established=False,
        physics_acceptance_established=False, existing_acceptance_gates_unchanged=True,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(output,result['aggregate_nodal_power'],result['free_displacement_row_l2'],flush=True)


if __name__ == '__main__':
    main()
