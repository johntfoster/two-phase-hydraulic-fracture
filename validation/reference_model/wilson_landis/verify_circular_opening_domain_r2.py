"""Sample all saved current-material circular opening-controlled states.

Use the executed QUAD9 map and volume/face/corner samples. Reconstruct the
explicit-zero mineral root at the actual Q1 pressure. No positivity between
samples or fluid mass balance is established.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import re

import numpy as np
from netCDF4 import Dataset, chartostring

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import Data
from circular_kgd_fields import basis, edge_point
from batched_pressure_potential import evaluate
from integration_rule import rule


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name', required=True); a = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(a.name+'.json'); assert not output.exists()
    receipt = E/(a.case+'.json'); run = json.loads(receipt.read_text()); p = run['parameters']
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert p['stage'] == 'opening_control_loading' and p['beta_s'] == 0
    assert p['material_interface'] == 'one_solid_s_g_w'
    assert p['quadrature_type'] == 'GAUSS'
    deck = Path(run['command'][run['command'].index('-i')+1])
    bulk = re.search(r'^    fluid_bulk = \x27([^\x27]+)\x27$', deck.read_text(), re.M)
    assert bulk and list(map(float, bulk[1].split())) == [0., 0.]
    exodus = Path('build/reference-model/wilson-landis')/(a.case+'.e')
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert sha(exodus) == run['bindings'][str(exodus)]
    with Dataset(exodus) as f:
        conn = np.asarray(f['connect1'][:], int)-1; assert f['connect1'].elem_type == 'QUAD9'
        X = np.column_stack([f['coordx'][:],f['coordy'][:]])[conn]
        names = list(chartostring(f['name_nod_var'][:]))
        nodal = {n: np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:]) for n in ['ux','uy','d','pw']}
        times = np.asarray(f['time_whole'][:])
    data = Data(G=np.array([p['G'],0.]),K=np.array([p['K'],0.]),Ks=np.array([p['K_s'],1.]),
        phi0=np.array([p['reference_solid_fraction'],0.]),
        Gc=np.array([p['Gc']/p['reference_solid_fraction'],0.]),ell=np.full(2,p['ell_s']),
        shape=np.full(2,1.01),fluid_bulk=np.zeros(2),capillary_offset=0.,capillary_curvature=0.)
    q = np.unique(np.r_[np.polynomial.legendre.leggauss(3)[0], rule(p['quadrature_order'], p['quadrature_type'])[0]])
    samples = [('volume',x,y) for x in q for y in q]
    samples += [('face',*edge_point(side,z)) for side in range(4) for z in q]
    samples += [('corner',x,y) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    records = []; eps = 32*np.finfo(float).eps
    for k,t in enumerate(times):
        u = np.stack([nodal['ux'][k,conn],nodal['uy'][k,conn]],axis=-1)
        d = nodal['d'][k,conn[:,:4]]; minimum = dict(volume=1.,face=1.,corner=1.)
        minJ = float('inf'); minD = float('inf'); maxD = -float('inf'); worst = None
        for kind,xi,eta in samples:
            _,G,P,B = [v[0] for v in basis(xi,eta)]
            jac = np.einsum('eni,nj->eij',X,G); assert np.linalg.det(jac).min() > 0
            inverse = np.linalg.inv(jac); F = np.broadcast_to(np.eye(3),(len(conn),3,3)).copy()
            F[:,:2,:2] += np.einsum('eni,enj->eij',u,G@inverse)
            damage = d@P; gradient = np.zeros((len(conn),3))
            gradient[:,:2] = np.einsum('en,enj->ej',d,B@inverse)
            pressure = nodal['pw'][k,conn[:,:4]]@P
            s = evaluate(F,damage,gradient,pressure,data); phi = s['pore_fraction']; e = int(np.argmin(phi))
            minimum[kind] = min(minimum[kind],float(phi[e]))
            minJ = min(minJ,float(s['J'].min())); minD = min(minD,float(damage.min())); maxD = max(maxD,float(damage.max()))
            if worst is None or phi[e] < worst['pore_fraction']:
                worst = dict(element=e,kind=kind,local_coordinates=[float(xi),float(eta)],
                             pore_fraction=float(phi[e]),J=float(s['J'][e]),damage=float(damage[e]))
        records.append(dict(time=float(t),minimum_pore_fraction=minimum,minimum_J=minJ,
            raw_damage_range=[minD,maxD],worst=worst,
            passed=bool(min(minimum.values()) > 0 and minJ > 0 and minD >= -eps and maxD <= 1+eps)))
    paths = [Path(__file__),receipt,exodus,deck,Path(__file__).parents[1]/'model.py',Path(__file__).parents[1]/'integration_rule.py',
             Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('batched_pressure_potential.py')]
    result = dict(scope=__doc__,case=a.case,passed=all(r['passed'] for r in records),records=records,
        all_saved_states_sampled=True,points_per_element_per_state=len(samples),raw_fields_used_without_clipping=True,
        actual_saved_Q1_pressure_used=True,global_polynomial_positivity_certificate=False,
        coupled_flow_or_propagation_verified=False,bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,result['passed'],flush=True)
    assert result['passed'], 'Preserve failed preparation admissibility evidence.'


if __name__ == '__main__':
    main()
