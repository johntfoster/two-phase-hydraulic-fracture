"""Batch every saved-state domain sample using the qualified mineral root.

Preserve the scalar audit's quadrature, actual Q2/Q1 map, EG enrichments and
32-epsilon bounds. Cache only reference geometry and omit unused energy.
Positive samples remain distinct from a polynomial positivity certificate.
"""
from pathlib import Path
import argparse
import hashlib
import json
import time
import numpy as np
from netCDF4 import Dataset, chartostring

from model import Data
from damaged_grain_field_reference import mineral
from wilson_landis.circular_mesh import shape


def diagnose(case):
    run = json.loads((Path('validation/evidence/reference-model')/(case+'.json')).read_text())
    p = run['parameters']; m = p['material']; beta = p['beta_s']
    data = Data(G=np.array([m['G'], 0.]), K=np.array([m['K'], 0.]), Ks=np.array([m['K_s'], 1.]),
        phi0=np.array([m['reference_solid_fraction'], 0.]),
        rho0=np.array([m['reference_density'][0], 1., *m['reference_density'][1:]]),
        fluid_bulk=np.array([m['gas_bulk'], m['water_bulk']]), Gc=np.array([m['toughness'], 0.]),
        ell=np.array([m['length'], 1.]), shape=np.array([m['degradation_shape'], 1.01]),
        capillary_offset=m['capillary_offset'], capillary_curvature=m['capillary_curvature'])
    with Dataset(Path('build/reference-model')/(case+'.e')) as f:
        decode = lambda values: list(chartostring(np.ma.filled(values, b'\x00')))
        conn = np.asarray(f['connect1'][:], dtype=int)-1; assert conn.shape[1] == 9
        X = np.column_stack([f['coordx'][:], f['coordy'][:]])[conn]
        times = np.asarray(f['time_whole'][:]); names = decode(f['name_nod_var'][:])
        enames = decode(f['name_elem_var'][:]) if 'name_elem_var' in f.variables else []
        nod = {n: np.asarray(f[f'vals_nod_var{i+1}'][:])[:, conn] for i,n in enumerate(names)}
        cell = {n: np.asarray(f[f'vals_elem_var{i+1}eb1'][:]) for i,n in enumerate(enames)}
    nodes, _ = np.polynomial.legendre.leggauss({'FIFTH':3, 'SEVENTH':4, 'NINTH':5}[p['quadrature_order']])
    points = [(x,y,'volume') for x in nodes for y in nodes]
    points += [(side,z,'facet') for side in [-1.,1.] for z in nodes]
    points += [(z,side,'facet') for side in [-1.,1.] for z in nodes]
    points += [(x,y,'corner') for x in [-1.,1.] for y in [-1.,1.]]
    geometry = []
    for x,y,entity in points:
        _, G = shape(x,y)
        mapping = np.einsum('eia,ib->eab', X, G)
        assert np.all(np.linalg.det(mapping) > 0)
        inverse = np.linalg.inv(mapping)
        P = np.array([(1-x)*(1-y),(1+x)*(1-y),(1+x)*(1+y),(1-x)*(1+y)])/4
        B = np.array([[-(1-y),-(1-x)],[1-y,-(1+x)],[1+y,1+x],[-(1+y),1-x]])/4
        geometry.append((entity, P, np.einsum('ia,eab->eib', G, inverse),
                         np.einsum('ia,eab->eib', B, inverse)))
    def phase(name, enrichment, k, P):
        value = np.einsum('i,ei->e', P, nod[name][k,:,:4]) if name in nod else cell[name][k]
        return value+(cell[enrichment][k] if enrichment in cell else 0.)
    records = []
    for k,t in enumerate(times):
        minJ = np.inf; minrho = np.inf
        minpore = {kind: np.inf for kind in ['volume','facet','corner']}
        sbounds = [np.inf,-np.inf]; dbounds = [np.inf,-np.inf]
        u = np.stack([nod['ux'][k],nod['uy'][k]], axis=-1)
        for entity,P,G,B in geometry:
            F = np.broadcast_to(np.eye(3),(len(conn),3,3)).copy()
            F[:,:2,:2] += np.einsum('eia,eib->eab',u,G)
            d = np.einsum('i,ei->e',P,nod['d'][k,:,:4])
            q = np.zeros((len(conn),3)); q[:,:2] = np.einsum('eia,ei->ea',B,nod['d'][k,:,:4])
            pw = phase('pw','pressure_cell',k,P); S = phase('sg','saturation_cell',k,P)
            pE = pw-data.capillary_offset+data.capillary_curvature*S*S/2
            state = mineral(F,d,q,pE,data,beta)
            pore = 1-data.phi0[0]*state['r']/state['J']
            for values in [state['J'],pore,pw,S,d]:
                assert np.all(np.isfinite(values)), 'Nonfinite raw domain sample'
            minJ = min(minJ,float(state['J'].min()))
            minpore[entity] = min(minpore[entity],float(pore.min()))
            for pressure,bulk in zip([pw+data.capillary_curvature*S,pw],data.fluid_bulk):
                if bulk > 0:
                    minrho = min(minrho,float((1+pressure/bulk).min()))
            sbounds = [min(sbounds[0],float(S.min())),max(sbounds[1],float(S.max()))]
            dbounds = [min(dbounds[0],float(d.min())),max(dbounds[1],float(d.max()))]
        tol = 32*np.finfo(float).eps
        passed = minJ>0 and min(minpore.values())>0 and minrho>0 and sbounds[0]>=-tol and sbounds[1]<=1+tol and dbounds[0]>=-tol and dbounds[1]<=1+tol
        records.append(dict(time=float(t),minimum_J=minJ,minimum_pore_by_entity=minpore,
            minimum_density_ratio=minrho,raw_saturation_bounds=sbounds,raw_damage_bounds=dbounds,passed=bool(passed)))
    return dict(case=case,passed=all(r['passed'] for r in records),history=records,every_saved_state=True,
        phase_field_storage={n:'nodal_CG1' if n in nod else 'cell_constant' for n in ['pw','sg']},
        polynomial_positivity_certificate=False,points_per_element=len(points),
        samples_per_entity={kind:len(conn)*len(times)*sum(v[2]==kind for v in points)
                            for kind in ['volume','facet','corner']})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--name',required=True)
    args = parser.parse_args(); E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    source = E/(args.case+'.json'); run = json.loads(source.read_text())
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    params = run['parameters']; assert params['beta_s']==params['material']['beta_s']
    assert params['beta_s']==(1/params['material']['K_s'] if params['grain_compliance_choice']=='physical' else 0.)
    controls = [E/'finite-grain-compliance-field-reference-r1.json',E/'finite-grain-compliance-mass-reader-r1.json']
    for path in [source,*controls]:
        r = json.loads(path.read_text())
        if path in controls: assert r['passed']
        for item,digest in r['bindings'].items(): assert sha(item)==digest,item
    paths = [Path(__file__),source,*controls,Path(__file__).with_name('damaged_grain_field_reference.py'),
             Path(__file__).with_name('model.py'),Path(__file__).parent/'wilson_landis/circular_mesh.py',
             Path('build/reference-model')/(args.case+'.e')]
    start = time.perf_counter()
    result = diagnose(args.case)
    result.update(scope=__doc__,elapsed_seconds=time.perf_counter()-start,beta_s=params['beta_s'],
        grain_compliance_choice=params['grain_compliance_choice'],bound_tolerance=32*np.finfo(float).eps,
        scalar_history_equivalence_qualified=False,bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,result['passed'],result['elapsed_seconds'],flush=True)
    assert result['passed']


if __name__=='__main__':
    main()
