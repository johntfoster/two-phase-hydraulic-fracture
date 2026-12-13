"""Independent static reference-map weak equilibrium and damage KKT audit.

Traces: ct-native-wl-specific-energy, active-constituent-piola and
active-constituent-damage-force. Restricted to the zero-pressure water
preparation fixture; no fluid transport or energy-stability claim.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
from netCDF4 import Dataset, chartostring

from model import Data
from transverse_mesh import reference_shapes, rectangular_layout
sys.path.insert(0,str(Path(__file__).parent/'wilson_landis'))
from pressure_potential_direction import directional
from batched_pressure_potential import evaluate


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('case');parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model');output=E/(args.name+'.json');assert not output.exists()
    receipt=E/(args.case+'.json');run=json.loads(receipt.read_text());p=run['parameters'];m=p['material']
    assert run['exit_code']==0 and p['stage']=='mechanical_preparation'
    assert p['material_interface']=='one_solid_s_g_w' and p['gas']==0 and p['capillary_curvature']==0
    exodus=Path('build/reference-model')/(args.case+'.e')
    assert hashlib.sha256(exodus.read_bytes()).hexdigest()==run['bindings'][str(exodus)]
    with Dataset(exodus) as f:
        conn=np.asarray(f['connect1'][:],dtype=int)-1
        coordinates=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])
        X=coordinates[conn];names=list(chartostring(f['name_nod_var'][:]))
        field={n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][-1]) for n in ['ux','uy','d','pw','sg']}
        assert np.max(abs(field['pw']))==0 and np.max(abs(field['sg']))==0
    layout=rectangular_layout(X);u=np.stack([field['ux'][conn],field['uy'][conn]],axis=-1)
    damage=field['d'][conn[:,:4]];count=len(conn)
    data=Data(G=np.array([m['G'],0.]),K=np.array([m['K'],0.]),Ks=np.array([m['K_s'],1.]),
        phi0=np.array([m['reference_solid_fraction'],0.]),fluid_bulk=np.zeros(2),
        Gc=np.array([m['toughness'],0.]),ell=np.array([m['length'],1.]),
        shape=np.array([m['degradation_shape'],1.01]),capillary_offset=0.,capillary_curvature=0.)
    Ru=np.zeros((len(coordinates),2));Rd=np.zeros(len(coordinates));energy=0.
    nodes,weights=np.polynomial.legendre.leggauss({'FIFTH':3,'SEVENTH':4,'NINTH':5}[p.get('quadrature_order','FIFTH')])
    for xi,wx in zip(nodes,weights):
        for eta,wy in zip(nodes,weights):
            values=[reference_shapes(points,xi,eta) for points in X]
            G=np.array([v[1] for v in values]);P=values[0][2];B=np.array([v[3] for v in values])
            w=wx*wy*np.array([v[4] for v in values])
            F=np.broadcast_to(np.eye(3),(count,3,3)).copy();F[:,:2,:2]+=np.einsum('eni,enj->eij',u,G)
            d=damage@P;gradient=np.zeros((count,3));gradient[:,:2]=np.einsum('en,enj->ej',damage,B)
            zero_F=np.zeros_like(F);zero_d=np.zeros(count);zero_grad=np.zeros_like(gradient)
            Piola=np.zeros((count,2,2))
            for i in range(2):
                for j in range(2):
                    direction=zero_F.copy();direction[:,i,j]=1.
                    Piola[:,i,j]=directional(F,d,gradient,0.,data,direction,zero_d,zero_grad)
            local=directional(F,d,gradient,0.,data,zero_F,np.ones(count),zero_grad)
            microstress=np.zeros((count,2))
            for j in range(2):
                direction=zero_grad.copy();direction[:,j]=1.
                microstress[:,j]=directional(F,d,gradient,0.,data,zero_F,zero_d,direction)
            elemental_u=w[:,None,None]*np.einsum('eij,enj->eni',Piola,G)
            elemental_d=w[:,None]*(local[:,None]*P+np.einsum('ej,enj->en',microstress,B))
            for j in range(9):np.add.at(Ru,conn[:,j],elemental_u[:,j])
            for j in range(4):np.add.at(Rd,conn[:,j],elemental_d[:,j])
            energy+=float(w@evaluate(F,d,gradient,0.,data)['energy'])
    boundary=np.any((abs(coordinates)<1e-12)|(abs(coordinates-6)<1e-12),axis=1)
    vertices=np.unique(conn[:,:4]);d=field['d'][vertices];R=Rd[vertices]
    fixed=(abs(coordinates[vertices,1]-3)<1e-8)&(coordinates[vertices,0]>=2-1e-12)&(coordinates[vertices,0]<=4+1e-12)
    lower=d<1e-10;upper=d>1-1e-10;free=~(fixed|lower|upper)
    defects=np.zeros_like(R);defects[free]=abs(R[free])
    defects[lower&~fixed]=np.maximum(-R[lower&~fixed],0.)
    defects[upper&~fixed]=np.maximum(R[upper&~fixed],0.)
    mechanics=float(np.max(abs(Ru[~boundary])));damage_KKT=float(defects.max())
    compiled_energy=float(run['history'][-1]['energy']);energy_error=abs(energy-compiled_energy)
    gate=1e-10;bounds=bool(d.min()>=-32*np.finfo(float).eps and d.max()<=1+32*np.finfo(float).eps)
    fixed_error=float(np.max(abs(d[fixed]-1.)))
    boundary_error=max(float(np.max(abs(field[key][boundary]))) for key in ['ux','uy'])
    passed=bool(mechanics<gate and damage_KKT<gate and energy_error<1e-12 and bounds and fixed_error==0. and boundary_error==0.)
    paths=[Path(__file__),receipt,exodus,Path(__file__).with_name('transverse_mesh.py'),
        Path(__file__).with_name('model.py'),Path(__file__).parent/'wilson_landis/circular_mesh.py',
        Path(__file__).parent/'wilson_landis/pressure_potential_direction.py',Path(__file__).parent/'wilson_landis/batched_pressure_potential.py']
    output.write_text(json.dumps(dict(scope=__doc__,passed=passed,case=args.case,elements=count,
        maximum_free_displacement_residual=mechanics,maximum_damage_KKT_defect=damage_KKT,
        absolute_residual_gate=gate,reference_energy=energy,compiled_reference_energy=compiled_energy,
        energy_difference=energy_error,damage_bounds_passed=bounds,fixed_seed_error=fixed_error,
        exact_displacement_boundary_error=boundary_error,
        free_damage_nodes=int(free.sum()),lower_damage_nodes=int((lower&~fixed).sum()),upper_damage_nodes=int((upper&~fixed).sum()),
        stationary_equilibrium_is_not_a_stability_certificate=True,fluid_transport_verified=False,
        opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(output,passed,mechanics,damage_KKT,energy_error)
    assert passed,'Preserve failed equilibrium evidence; keep the gates unchanged.'


if __name__=='__main__':main()
