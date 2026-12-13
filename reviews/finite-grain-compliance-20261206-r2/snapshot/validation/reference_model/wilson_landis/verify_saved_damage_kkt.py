"""Independent nodal damage inequality for rate-free circular benchmark states.

Assemble the reference weak damage derivative of the explicit-compliance
pressure potential. Retain the previous accepted nodal damage as lower bound.
Report the common inactive-set norm independently of the nonlinear algorithm.
Saved-state selection preserves the recorded execution status. A deliberately
stopped history can supply its last accepted state only with its actual stop
record. This damage-only check does not replace mass, mechanics or fluid work.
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
from damaged_grain_field_reference import directional
from circular_kgd_fields import basis


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(case, state=-1):
    receipt = Path('validation/evidence/reference-model')/(case+'.json')
    run = json.loads(receipt.read_text())
    assert run['all_ranks_library_verified']
    for path, digest in run['bindings'].items():
        assert sha(path) == digest, path
    field = Path('build/reference-model/wilson-landis')/(case+'.e')
    with Dataset(field) as f:
        assert f['connect1'].elem_type == 'QUAD9'
        conn = np.asarray(f['connect1'][:], int)-1
        points = np.column_stack([f['coordx'][:], f['coordy'][:]])
        names = list(chartostring(f['name_nod_var'][:]))
        nod = {n: np.asarray(f[f'vals_nod_var{i+1}'][state]) for i,n in enumerate(names)}
        names = list(chartostring(f['name_elem_var'][:])) if 'name_elem_var' in f.variables else []
        cell = {n: np.asarray(f[f'vals_elem_var{i+1}eb1'][state]) for i,n in enumerate(names)}
        time = float(f['time_whole'][state])
    return receipt, run, field, conn, points, nod, cell, time


def audit(case, old_case, zero_lower, old_state=-1, intentional_stop_proof=None):
    receipt, run, field, conn, points, nod, cell, time = read(case)
    paths = [Path(__file__), receipt, field]
    if run['exit_code'] != 0:
        assert intentional_stop_proof, 'A saved prefix requires its actual intentional-stop record.'
        proof = Path(intentional_stop_proof); stop = json.loads(proof.read_text())
        assert stop['case'] == case and stop['signal'] == 'SIGTERM'
        assert abs(time-float(run['history'][-1]['time'])) < 1e-10
        paths.append(proof)
    else:
        assert intentional_stop_proof is None
    physics = run
    if 'parameters' not in physics:
        parent = Path('validation/evidence/reference-model')/(run['source_case']+'.json')
        physics = json.loads(parent.read_text()); paths.append(parent)
        assert physics['library_sha256'] == run['library_sha256']
    p = physics['parameters']
    assert p['material_interface'] == 'one_solid_s_g_w' and p['beta_s'] == 0
    deck = Path(run['command'][run['command'].index('-i')+1]); paths.append(deck)
    assert 'rate_coefficient' not in deck.read_text(), 'Rate terms require a separate extension.'
    if zero_lower:
        assert old_case is None and p['stage'] == 'mechanical_preparation'
        lower = np.zeros(len(points)); old_time = None
    else:
        assert old_case
        old_receipt, old_run, old_field, old_conn, old_points, old_nod, _, old_time = read(old_case, old_state)
        assert old_run['library_sha256'] == run['library_sha256'] and old_time < time
        np.testing.assert_array_equal(conn, old_conn)
        np.testing.assert_array_equal(points, old_points)
        lower = old_nod['d']; paths += [old_receipt, old_field]
    data = Data(G=np.array([p['G'],0.]), K=np.array([p['K'],0.]),
        Ks=np.array([p['K_s'],1.]), phi0=np.array([p['reference_solid_fraction'],0.]),
        Gc=np.array([p['Gc']/p['reference_solid_fraction'],0.]),
        ell=np.full(2,p['ell_s']), shape=np.full(2,1.01),
        fluid_bulk=np.zeros(2), capillary_offset=0., capillary_curvature=0.)
    X = points[conn]; u = np.stack([nod['ux'],nod['uy']],axis=-1)[conn]
    damage_nodes = nod['d'][conn[:,:4]]; count = len(conn)
    pressure_nodes = nod.get('pw',np.zeros(len(points)))[conn[:,:4]]
    pressure_cell = cell.get('pressure_cell',np.zeros(count))
    local = np.zeros(len(points)); grad = np.zeros(len(points))
    order = p.get('quadrature_order','FIFTH')
    assert ('order = '+order) in deck.read_text()
    q, weights = np.polynomial.legendre.leggauss({'FIFTH':3,'SEVENTH':4,'NINTH':5}[order])
    for xi,wx in zip(q,weights):
        for eta,wy in zip(q,weights):
            _,G,P,B = [v[0] for v in basis(xi,eta)]
            jac = np.einsum('eni,nj->eij',X,G); det = np.linalg.det(jac)
            assert np.all(det > 0)
            inverse = np.linalg.inv(jac); Gx = G@inverse; Bx = B@inverse
            F = np.broadcast_to(np.eye(3),(count,3,3)).copy()
            F[:,:2,:2] += np.einsum('eni,enj->eij',u,Gx)
            d = damage_nodes@P; gradient = np.zeros((count,3))
            gradient[:,:2] = np.einsum('en,enj->ej',damage_nodes,Bx)
            pressure = pressure_nodes@P+pressure_cell; dv = wx*wy*det
            zF = np.zeros_like(F); zd = np.zeros(count); zg = np.zeros_like(gradient)
            for node in range(4):
                value = directional(F,d,gradient,pressure,data,zF,np.full(count,P[node]),zg,beta_s=0.)
                np.add.at(local,conn[:,node],dv*value)
                direction = np.zeros_like(gradient); direction[:,:2] = Bx[:,node]
                value = directional(F,d,gradient,pressure,data,zF,zd,direction,beta_s=0.)
                np.add.at(grad,conn[:,node],dv*value)
    vertices = np.unique(conn[:,:4]); d = nod['d'][vertices]; lo = lower[vertices]
    fixed = (abs(points[vertices,1]) < 1e-10)&(points[vertices,0] <= p['initial_half_length']+1e-10)
    def inactive(v):
        v = v[vertices].copy()
        v[(d <= lo+1e-8)&(v > 0)] = 0.
        v[(d >= 1-1e-8)&(v < 0)] = 0.
        v[fixed] = 0.
        return v
    residual = inactive(local+grad)
    normalized = float(np.max(abs(residual)))/p['Gc']
    scaling = p.get('residual_row_scaling',{}).get('d',1.)
    l2 = float(np.linalg.norm(residual))*scaling
    violation = float(max(0.,np.max(lo-d),np.max(d-1)))
    fixed_error = float(np.max(abs(d[fixed]-1)))
    bounds = violation <= 32*np.finfo(float).eps and fixed_error == 0.
    gate = float(p.get('nl_abs_tol',1e-12))
    passed = bool(normalized < 1e-4 and l2 < gate and bounds)
    paths += [Path(__file__).parents[1]/'damaged_grain_field_reference.py',
              Path(__file__).parents[1]/'model.py',Path(__file__).with_name('circular_kgd_fields.py'),
              Path(__file__).with_name('pressure_potential_direction.py'),
              Path(__file__).with_name('batched_pressure_potential.py')]
    return dict(scope=__doc__,case=case,old_case=old_case,old_state=old_state,passed=passed,time=time,old_time=old_time,execution_exit_code=run['exit_code'],accepted_saved_prefix_only=run['exit_code']!=0,
        damage_KKT_divided_by_Gc=normalized,common_scaled_inactive_damage_l2=l2,
        common_bound_classification_tolerance=1e-8,damage_row_scaling=scaling,
        maximum_bound_violation=violation,fixed_seed_error=fixed_error,
        omission_controls=dict(without_gradient=float(np.max(abs(inactive(local))))/p['Gc'],
                               without_local=float(np.max(abs(inactive(grad))))/p['Gc']),
        gates=dict(damage_KKT_divided_by_Gc=1e-4,common_scaled_inactive_damage_l2=gate,
                   maximum_bound_violation=32*np.finfo(float).eps),
        full_coupled_acceptance_established=False,
        bindings={str(path):sha(path) for path in paths})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--old-case');parser.add_argument('--zero-lower',action='store_true')
    parser.add_argument('--old-state',type=int,default=-1)
    parser.add_argument('--intentional-stop-proof')
    parser.add_argument('--name',required=True);args=parser.parse_args()
    out=Path('validation/evidence/reference-model')/(args.name+'.json');assert not out.exists()
    result=audit(args.case,args.old_case,args.zero_lower,args.old_state,args.intentional_stop_proof)
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['passed'],result['damage_KKT_divided_by_Gc'],flush=True)
    assert result['passed'], 'Retain failed common damage-KKT gate.'


if __name__=='__main__':main()
