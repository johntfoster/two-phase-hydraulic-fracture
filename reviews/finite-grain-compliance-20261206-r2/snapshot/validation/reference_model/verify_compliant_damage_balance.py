"""Independent nodal damage balance for the physical one-solid flow cases.

Trace ct-damage, active-constituent-damage-force and ct-irreversibility.
Use explicit beta_s, actual Q2 maps, CG/P0 capillary pressure, and the current-J
backward-Euler viscous term with nodal increments formed before interpolation. This check does not replace a failed field replay
or certify coupled mass/work, propagation or opening resolution.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys
import numpy as np
from netCDF4 import Dataset, chartostring
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from model import Data
from damaged_grain_field_reference import directional
from circular_kgd_fields import basis


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rate_control():
    q,w=np.polynomial.legendre.leggauss(4);mass=np.zeros((4,4))
    for xi,wx in zip(q,w):
        for eta,wy in zip(q,w):
            P=basis(xi,eta)[2][0];mass+=wx*wy*np.outer(P,P)
    expected=np.array([[4,2,1,2],[2,4,2,1],[1,2,4,2],[2,1,2,4]],float)/9
    increments=np.array([.01,.02,.03,.04]);coefficient=3.;J=.99;dt=.5
    measured=coefficient*J/dt*mass@increments
    exact=coefficient*J/dt*expected@increments
    error=float(np.max(abs(measured-exact)))
    no_J=float(np.max(abs(coefficient/dt*mass@increments-exact)))
    assert error<1e-13 and no_J>1e-5
    return dict(passed=True,maximum_analytic_Q1_mass_error=error,
                omitted_current_J_error=no_J,absolute_gate=1e-13)


def audit(case, zero_lower=False):
    E=Path('validation/evidence/reference-model');receipt=E/(case+'.json')
    run=json.loads(receipt.read_text());p=run['parameters'];m=p['material']
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert p['material_interface']=='one_solid_s_g_w'
    beta=p['beta_s'];assert beta==m['beta_s']
    assert beta==(1/m['K_s'] if p['grain_compliance_choice']=='physical' else 0.)
    for path,digest in run['bindings'].items():assert sha(path)==digest,path
    deck=Path(run['command'][run['command'].index('-i')+1]);text=deck.read_text()
    kernels=re.search(r'^\[Kernels\]\n(.*?)^\[\]',text,re.M|re.S).group(1)
    blocks=re.findall(r'^  \[[^\]/]+\]\n(.*?)^  \[\]',kernels,re.M|re.S)
    selected=[b for b in blocks if re.search(r'^    variable = d$',b,re.M)]
    assert len(selected)==1 and 'type = ADFractureWeakBalance' in selected[0]
    match=re.search(r'rate_coefficient = ([0-9.eE+-]+)',selected[0]);eta=float(match[1]) if match else 0.
    if eta:
        assert 'rate_weight = fracture_J' in selected[0] and 'scheme = implicit-euler' in text
        assert eta==m['damage_viscosity']
    field=Path('build/reference-model')/(case+'.e')
    with Dataset(field) as f:
        assert f['connect1'].elem_type=='QUAD9'
        conn=np.asarray(f['connect1'][:],int)-1
        points=np.column_stack([f['coordx'][:],f['coordy'][:]])
        times=np.asarray(f['time_whole'][:]);names=list(chartostring(f['name_nod_var'][:]))
        nod={n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][-1])
             for n in ['ux','uy','d','pw','sg'] if n in names}
        if zero_lower:
            assert p['stage']=='mechanical_preparation' and eta==0
            old=np.zeros(len(points));dt=None;old_time=None
        else:
            assert len(times)>1
            old=np.asarray(f[f'vals_nod_var{names.index("d")+1}'][-2]);dt=float(times[-1]-times[-2]);assert dt>0
            old_time=float(times[-2])
        names=list(chartostring(f['name_elem_var'][:])) if 'name_elem_var' in f.variables else []
        cell={n:np.asarray(f[f'vals_elem_var{names.index(n)+1}eb1'][-1])
              for n in ['pressure_cell','saturation_cell'] if n in names}
    data=Data(G=np.array([m['G'],0.]),K=np.array([m['K'],0.]),
        Ks=np.array([m['K_s'],1.]),phi0=np.array([m['reference_solid_fraction'],0.]),
        rho0=np.array([m['reference_density'][0],1.,*m['reference_density'][1:]]),
        fluid_bulk=np.array([m['gas_bulk'],m['water_bulk']]),
        Gc=np.array([m['toughness'],0.]),ell=np.array([m['length'],1.]),
        shape=np.array([m['degradation_shape'],1.01]),
        capillary_offset=m['capillary_offset'],capillary_curvature=m['capillary_curvature'])
    X=points[conn];u=np.stack([nod['ux'],nod['uy']],axis=-1)[conn]
    dn=nod['d'][conn[:,:4]];oldn=old[conn[:,:4]];count=len(conn)
    pw=nod.get('pw',np.zeros(len(points)))[conn[:,:4]]
    sg=nod.get('sg',np.zeros(len(points)))[conn[:,:4]]
    local=np.zeros(len(points));gradient_residual=np.zeros(len(points));rate=np.zeros(len(points));lump=np.zeros(len(points))
    heating=0.;q,w=np.polynomial.legendre.leggauss({'FIFTH':3,'SEVENTH':4,'NINTH':5}[p['quadrature_order']])
    for xi,wx in zip(q,w):
        for y,wy in zip(q,w):
            _,G,P,B=[v[0] for v in basis(xi,y)]
            jac=np.einsum('eni,nj->eij',X,G);det=np.linalg.det(jac);assert np.all(det>0)
            inverse=np.linalg.inv(jac);Gx=G@inverse;Bx=B@inverse
            F=np.broadcast_to(np.eye(3),(count,3,3)).copy();F[:,:2,:2]+=np.einsum('eni,enj->eij',u,Gx)
            J=np.linalg.det(F);damage=dn@P;grad=np.zeros((count,3));grad[:,:2]=np.einsum('en,enj->ej',dn,Bx)
            S=sg@P+cell.get('saturation_cell',0.);pressure=pw@P+cell.get('pressure_cell',0.)
            pE=pressure-data.capillary_offset+data.capillary_curvature*S*S/2
            dv=wx*wy*det;zF=np.zeros_like(F);zd=np.zeros(count);zg=np.zeros_like(grad)
            dot=((dn-oldn)@P)/dt if dt is not None else np.zeros(count)
            heating+=float(dv@(eta*J*dot*dot))
            for node in range(4):
                v=directional(F,damage,grad,pE,data,zF,np.full(count,P[node]),zg,beta)
                np.add.at(local,conn[:,node],dv*v)
                direction=np.zeros_like(grad);direction[:,:2]=Bx[:,node]
                v=directional(F,damage,grad,pE,data,zF,zd,direction,beta)
                np.add.at(gradient_residual,conn[:,node],dv*v)
                np.add.at(rate,conn[:,node],dv*P[node]*eta*J*dot)
                np.add.at(lump,conn[:,node],dv*P[node])
    vertices=np.unique(conn[:,:4]);d=nod['d'][vertices];lo=old[vertices]
    seed=(abs(points[vertices,1]-3)<1e-10)&(points[vertices,0]>=2-1e-10)&(points[vertices,0]<=4+1e-10)
    assert seed.any()
    def inactive(value):
        r=value[vertices].copy();r[(d<=lo+1e-8)&(r>0)]=0.;r[(d>=1-1e-8)&(r<0)]=0.;r[seed]=0.;return r
    residual=inactive(local+gradient_residual+rate)
    Gc=m['reference_solid_fraction']*m['toughness'];maximum=float(np.max(abs(residual)))/Gc
    force_scale=lump[vertices]*Gc/m['length'];assert np.all(force_scale>0)
    index=int(np.argmax(abs(residual)/force_scale));violation=float(max(0.,np.max(lo-d),np.max(d-1)))
    seed_error=float(np.max(abs(d[seed]-1)))
    nodal_dot=(nod['d']-old)/dt if dt is not None else np.zeros(len(points))
    work=float(rate@nodal_dot);work_error=abs(work-heating)/max(abs(heating),1e-30)
    passed=bool(maximum<1e-4 and violation<=32*np.finfo(float).eps and seed_error==0. and work_error<1e-11)
    dependencies=[Path(__file__),receipt,field,deck,Path(__file__).with_name('damaged_grain_field_reference.py'),
                  Path(__file__).with_name('model.py'),Path(__file__).parent/'wilson_landis/circular_kgd_fields.py',
                  Path(__file__).parent/'wilson_landis/pressure_potential_direction.py',Path(__file__).parent/'wilson_landis/batched_pressure_potential.py']
    return dict(scope=__doc__,case=case,passed=passed,beta_s=beta,time=float(times[-1]),old_time=old_time,
        actual_damage_rate_coefficient=eta,damage_KKT_divided_by_reference_effective_Gc=maximum,
        diagnostic_maximum_lumped_force_ratio=float(np.max(abs(residual)/force_scale)),
        diagnostic_worst_node=int(vertices[index]),diagnostic_worst_reference_coordinate=points[vertices[index]].tolist(),
        maximum_damage_bound_violation=violation,minimum_damage_increment=float(np.min(d-lo)),fixed_seed_error=seed_error,
        viscous_damage_heating=heating,nodal_viscous_damage_power=work,relative_rate_work_identity_defect=work_error,
        omission_controls=dict(without_gradient=float(np.max(abs(inactive(local+rate))))/Gc,
          without_local=float(np.max(abs(inactive(gradient_residual+rate))))/Gc,
          without_rate=float(np.max(abs(inactive(local+gradient_residual))))/Gc),
        gates=dict(damage_KKT=1e-4,damage_bounds=32*np.finfo(float).eps,relative_rate_work_identity=1e-11),
        field_repeatability_or_full_coupled_accuracy_established=False,
        bindings={str(p):sha(p) for p in dependencies})


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('case')
    parser.add_argument('--zero-lower',action='store_true');parser.add_argument('--name',required=True);args=parser.parse_args()
    output=Path('validation/evidence/reference-model')/(args.name+'.json');assert not output.exists()
    control=rate_control();result=audit(args.case,args.zero_lower);result['analytic_rate_control']=control
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,result['passed'],result['damage_KKT_divided_by_reference_effective_Gc'],flush=True)
    assert result['passed'], 'Retain failed damage inequality without relaxing gates.'


if __name__=='__main__':main()
