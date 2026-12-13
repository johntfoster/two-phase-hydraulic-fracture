"""Independent traction-free preparation equilibrium with three rigid pins.

Assemble every free Q2 displacement residual and Q1 damage KKT residual from
the scalar pressure-potential envelope derivative on actual reference maps.
Reconstruct stored energy separately. No compiled force formula is imported.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring
from model import Data
from damaged_grain_reference import evaluate as scalar_energy
from damaged_grain_field_reference import mineral, directional
from batched_pressure_potential import evaluate as drained_energy_reference
from circular_kgd_fields import basis


def energy(F, d, gradient, pw, S, data, beta):
    """Vectorized independent energy; compare to bracketed scalar roots first."""
    pE=pw-data.capillary_offset+data.capillary_curvature*S*S/2
    state=mineral(F,d,gradient,pE,data,beta)
    elastic=copy.deepcopy(data);elastic.Gc=np.zeros(2);elastic.fluid_bulk=np.zeros(2)
    elastic.capillary_offset=elastic.capillary_curvature=0.
    drained=drained_energy_reference(F,d,np.zeros_like(gradient),np.zeros_like(pE),elastic)['energy']
    r,C,h,J=[state[k] for k in ['r','C','h','J']]
    volume=J-data.phi0[0]*r;assert np.all(volume>0)
    value=drained+C*(pE+h)**2*r*r/2+data.phi0[0]*r*h
    for phase in range(2):
        pressure=pw+data.capillary_curvature*S if phase==0 else pw
        if data.fluid_bulk[phase]>0:
            ratio=1+pressure/data.fluid_bulk[phase];assert np.all(ratio>0)
            fraction=S if phase==0 else 1-S
            value+=volume*fraction*ratio*data.fluid_bulk[phase]*(np.log(ratio)+1/ratio-1)
    value+=volume*(data.capillary_offset+data.capillary_curvature*S*S/2)
    return value


def qualification():
    from generate_one_solid_probe import reference_data
    data=reference_data();records=[]
    F=np.stack([np.diag([1.03,.99,1.02]),np.diag([1.000001,.999999,1.])])
    for beta in [0.,1/data.Ks[0]]:
        for d0 in [0.,.35,1.]:
            d=np.array([d0,d0]);q=np.array([[.01,-.02,0.],[.001,.002,0.]])
            pw=np.array([.3,-.1]);S=np.array([.25,.4])
            result=energy(F,d,q,pw,S,data,beta)
            exact=np.array([scalar_energy(F[i],d[i],q[i],pw[i],S[i],data,beta)['energy'] for i in range(2)])
            relative=float(np.max(abs(result-exact)/np.maximum(abs(exact),1e-30)))
            records.append(dict(beta_s=float(beta),damage=d0,maximum_relative_energy_error=relative,passed=relative<1e-10))
    return dict(passed=all(r['passed'] for r in records),records=records)


def audit(case):
    path=Path('validation/evidence/reference-model')/(case+'.json');run=json.loads(path.read_text());p=run['parameters'];m=p['material']
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and p['stage']=='mechanical_preparation'
    beta=p['beta_s'];assert beta==m['beta_s']
    data=Data(G=np.array([m['G'],0.]),K=np.array([m['K'],0.]),Ks=np.array([m['K_s'],1.]),phi0=np.array([m['reference_solid_fraction'],0.]),
        rho0=np.array([m['reference_density'][0],1.,*m['reference_density'][1:]]),fluid_bulk=np.array([m['gas_bulk'],m['water_bulk']]),
        Gc=np.array([m['toughness'],0.]),ell=np.array([m['length'],1.]),shape=np.array([m['degradation_shape'],1.01]),
        capillary_offset=m['capillary_offset'],capillary_curvature=m['capillary_curvature'])
    exodus=Path('build/reference-model')/(case+'.e')
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert sha(exodus)==run['bindings'][str(exodus)]
    with Dataset(exodus) as f:
        decode=lambda a:list(chartostring(np.ma.filled(a,b'\x00')))
        conn=np.asarray(f['connect1'][:],int)-1;assert conn.shape[1]==9
        points=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])
        names=decode(f['name_nod_var'][:]);nod={n:np.asarray(f[f'vals_nod_var{i+1}'][-1]) for i,n in enumerate(names)}
        enames=decode(f['name_elem_var'][:]) if 'name_elem_var' in f.variables else []
        cell={n:np.asarray(f[f'vals_elem_var{i+1}eb1'][-1]) for i,n in enumerate(enames)}
    X=points[conn];u=np.stack([nod['ux'],nod['uy']],axis=-1)[conn];d=nod['d'][conn[:,:4]];count=len(conn)
    Ru=np.zeros((len(points),2));local=np.zeros(len(points));gradient_residual=np.zeros(len(points));total_energy=0.
    def phase(name,P):
        return nod[name][conn[:,:4]]@P if name in nod else cell[name]
    nodes,weights=np.polynomial.legendre.leggauss({'FIFTH':3,'SEVENTH':4,'NINTH':5}[p['quadrature_order']])
    for xi,wx in zip(nodes,weights):
        for eta,wy in zip(nodes,weights):
            N,G,P,B=[v[0] for v in basis(xi,eta)]
            jac=np.einsum('eni,nj->eij',X,G);det=np.linalg.det(jac);assert np.all(det>0)
            inverse=np.linalg.inv(jac);Gx=G@inverse;Bx=B@inverse
            F=np.broadcast_to(np.eye(3),(count,3,3)).copy();F[:,:2,:2]+=np.einsum('eni,enj->eij',u,Gx)
            damage=d@P;gradient=np.zeros((count,3));gradient[:,:2]=np.einsum('en,enj->ej',d,Bx)
            pw=phase('pw',P);S=phase('sg',P);pE=pw-data.capillary_offset+data.capillary_curvature*S*S/2
            zero_F=np.zeros_like(F);zero_d=np.zeros(count);zero_g=np.zeros_like(gradient);dv=wx*wy*det
            for node in range(9):
                for component in range(2):
                    delta=np.zeros_like(F);delta[:,component,:2]=Gx[:,node]
                    value=dv*directional(F,damage,gradient,pE,data,delta,zero_d,zero_g,beta)
                    np.add.at(Ru[:,component],conn[:,node],value)
            for node in range(4):
                value=dv*directional(F,damage,gradient,pE,data,zero_F,np.full(count,P[node]),zero_g,beta)
                np.add.at(local,conn[:,node],value)
                delta=np.zeros_like(gradient);delta[:,:2]=Bx[:,node]
                value=dv*directional(F,damage,gradient,pE,data,zero_F,zero_d,delta,beta)
                np.add.at(gradient_residual,conn[:,node],value)
            total_energy+=float(dv@energy(F,damage,gradient,pw,S,data,beta))
    boundary=np.any((abs(points)<1e-12)|(abs(points-6)<1e-12),axis=-1)
    deck=Path(run['command'][run['command'].index('-i')+1])
    assert sha(deck)==run['input_sha256']
    text=deck.read_text()
    assert text.count('type = DirichletBC')==3
    assert "boundary = 'left right top bottom'" not in text
    for variable, expected in [('ux', "'pin_origin'"), ('uy', "'pin_origin pin_rotation'")]:
        assert f'  [{variable}]\\n    type = DirichletBC\\n    variable = {variable}\\n    boundary = {expected}' in text
    origin=np.all(abs(points-[0.,0.])<1e-10,axis=1)
    rotation=np.all(abs(points-[6.,0.])<1e-10,axis=1)
    assert origin.sum()==1 and rotation.sum()==1
    fixed=np.zeros_like(Ru,dtype=bool)
    fixed[origin,:]=True
    fixed[rotation,1]=True
    assert fixed.sum()==3
    mechanics=float(np.max(abs(Ru[~fixed])))/m['G']
    pin_error=max(float(np.max(abs(nod['ux'][origin]))),
                  float(np.max(abs(nod['uy'][origin|rotation]))))
    assert pin_error<1e-12
    free_exterior_dofs=int((np.broadcast_to(boundary[:,None],fixed.shape)&~fixed).sum())
    vertices=np.unique(conn[:,:4]);damage=nod['d'][vertices]
    seed=(abs(points[vertices,1]-3)<1e-10)&(points[vertices,0]>=2-1e-10)&(points[vertices,0]<=4+1e-10)
    assert seed.any()
    lower,upper=damage<1e-8,damage>1-1e-8
    def kkt(residual):
        r=residual[vertices];v=abs(r);v[lower]=np.maximum(-r[lower],0.);v[upper]=np.maximum(r[upper],0.);v[seed]=0.
        return float(v.max())/(m['reference_solid_fraction']*m['toughness'])
    damage_defect=kkt(local+gradient_residual)
    compiled=float(run['history'][-1]['energy']);energy_error=abs(total_energy-compiled)/abs(compiled)
    bounds=bool(damage.min()>=-32*np.finfo(float).eps and damage.max()<=1+32*np.finfo(float).eps)
    seed_error=float(np.max(abs(damage[seed]-1)))
    passed=mechanics<1e-10 and damage_defect<1e-4 and energy_error<1e-10 and bounds and seed_error==0.
    return dict(case=case,passed=bool(passed),beta_s=beta,\
                excluded_displacement_DOFs=int(fixed.sum()),free_exterior_displacement_DOFs=free_exterior_dofs,maximum_pin_displacement_error=pin_error,free_displacement_residual_divided_by_G=mechanics,
                damage_KKT_divided_by_reference_effective_Gc=damage_defect,omission_controls=dict(without_gradient=kkt(local),without_local=kkt(gradient_residual)),
                energy=total_energy,compiled_energy=compiled,relative_energy_difference=energy_error,damage_bounds_passed=bounds,fixed_seed_error=seed_error,
                gates=dict(free_force=1e-10,damage_KKT=1e-4,relative_energy=1e-10),flow_or_opening_resolution_verified=False,
                bindings={str(q):sha(q) for q in [path,exodus,Path(__file__),deck,Path(__file__).with_name('verify_compliant_preparation_equilibrium.py'),Path(__file__).with_name('damaged_grain_field_reference.py'),Path(__file__).with_name('damaged_grain_reference.py'),Path(__file__).parent/'wilson_landis/circular_kgd_fields.py',Path(__file__).parent/'wilson_landis/batched_pressure_potential.py']})


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case',nargs='?');p.add_argument('--name',required=True);p.add_argument('--qualify-only',action='store_true');a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    result=qualification();assert result['passed'],result
    if not a.qualify_only:
        assert a.case;result=dict(energy_reader_qualification=result,**audit(a.case))
    else:result['source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['passed'],flush=True);assert result['passed']


if __name__=='__main__':main()
