"""Resolve displacement/damage curvature along an accepted numerical update.

Damage directions are zero on active bounds. Backward one-sided differences
stay between old and new damage values. This tests a two-dimensional
projection at fixed zero pressure, not the complete Hessian or flow stability.
"""
from pathlib import Path
import argparse,json,os,sys
import numpy as np
from netCDF4 import Dataset,chartostring
from damaged_grain_field_reference import directional
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from model import Data
from circular_kgd_fields import basis
from verify_traction_free_preparation_equilibrium_r2 import energy
from verify_kgd_bracket_prefix import checked,sha

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--case');group.add_argument('--snapshot')
    parser.add_argument('--name',required=True);parser.add_argument('--cpu',type=int,required=True)
    parser.add_argument('--steps',nargs='+',type=float,default=[.1,.05,.01])
    args=parser.parse_args();os.sched_setaffinity(0,{args.cpu});E=Path('validation/evidence/reference-model');out=E/(args.name+'.json');assert not out.exists()
    paths=[Path(__file__),Path('validation/reference_model/damaged_grain_field_reference.py'),Path('validation/reference_model/verify_traction_free_preparation_equilibrium_r2.py'),Path('validation/reference_model/wilson_landis/circular_kgd_fields.py')]
    if args.case:
        rp=E/(args.case+'.json');run=checked(rp);assert run['exit_code']==0 and run['all_ranks_library_verified'];p=run['parameters'];field=Path('build/reference-model')/(args.case+'.e');assert sha(field)==run['bindings'][str(field)];compiled=float(run['history'][1]['energy']);paths.append(rp)
    else:
        rp=E/(args.snapshot+'.json');snapshot=checked(rp);assert snapshot['snapshot_integrity_verified'];cp=Path(snapshot['archived_config']);p=json.loads(cp.read_text())['parameters'];field=Path(snapshot['archived_field']);compiled=float(snapshot['compiled_energy_history'][1]['energy']);paths += [rp,cp]
    paths.append(field);m=p['material'];assert p['stage']=='static_proximal_initializer' and p['quadrature_order']=='SEVENTH'
    assert m['capillary_offset']==m['capillary_curvature']==0 and p['beta_s']==1/m['K_s']
    with Dataset(field) as f:
        points=np.column_stack([f['coordx'][:],f['coordy'][:]]);conn=np.asarray(f['connect1'][:],int)-1
        names=list(chartostring(f['name_nod_var'][:]));v={n:np.asarray(f['vals_nod_var'+str(names.index(n)+1)][:2]) for n in ['ux','uy','d','pw','sg']}
    assert np.max(abs(v['pw']))==np.max(abs(v['sg']))==0
    U=np.stack([v['ux'],v['uy']],axis=-1);du=U[1]-U[0];dd=v['d'][1]-v['d'][0]
    active=(v['d'][1]<=1e-8)|(v['d'][1]>=1-1e-8);dd=dd.copy();dd[active]=0
    assert np.max(abs(du))>0 and np.max(abs(dd[np.unique(conn[:,:4])]))>0
    data=Data(G=np.array([m['G'],0.]),K=np.array([m['K'],0.]),Ks=np.array([m['K_s'],1.]),phi0=np.array([m['reference_solid_fraction'],0.]),rho0=np.array([m['reference_density'][0],1.,*m['reference_density'][1:]]),fluid_bulk=np.array([m['gas_bulk'],m['water_bulk']]),Gc=np.array([m['toughness'],0.]),ell=np.array([m['length'],1.]),shape=np.array([m['degradation_shape'],1.01]),capillary_offset=0.,capillary_curvature=0.)
    hs=args.steps;assert len(hs)>=2 and all(0<h<=.25 for h in hs);keys={(0.,0.)};force_keys={(0.,0.)}
    for h in hs:
        for axis in [0,1]:
            for j in [1,2,3]:
                key=(-j*h,0.) if axis==0 else (0.,-j*h);keys.add(key)
                if j<=2:force_keys.add(key)
    totals={key:np.zeros(3) for key in keys};mass_d=mass_u=mass_cross=0.;min_J=float('inf')
    q,w=np.polynomial.legendre.leggauss(4);count=len(conn);zero=np.zeros(count);zero_F=np.zeros((count,3,3));zero_g=np.zeros((count,3))
    for xi,wx in zip(q,w):
        for eta,wy in zip(q,w):
            N,G,P,B=[a[0] for a in basis(xi,eta)];jac=np.einsum('eni,nj->eij',points[conn],G);inv=np.linalg.inv(jac);Gx,Bx=G@inv,B@inv;dv=wx*wy*np.linalg.det(jac)
            F=np.broadcast_to(np.eye(3),(count,3,3)).copy();F[:,:2,:2]+=np.einsum('eni,enj->eij',U[1,conn],Gx)
            dF=np.zeros_like(F);dF[:,:2,:2]=np.einsum('eni,enj->eij',du[conn],Gx)
            d=v['d'][1,conn[:,:4]]@P;delta=dd[conn[:,:4]]@P;full_delta=(v['d'][1,conn[:,:4]]-v['d'][0,conn[:,:4]])@P
            gradient=np.zeros((count,3));gradient[:,:2]=np.einsum('en,enj->ej',v['d'][1,conn[:,:4]],Bx)
            dg=np.zeros_like(gradient);dg[:,:2]=np.einsum('en,enj->ej',dd[conn[:,:4]],Bx)
            shift=np.einsum('eni,n->ei',du[conn],N)
            mass_u+=float(dv@np.sum(shift*shift,axis=1));mass_d+=float(dv@(delta*delta));mass_cross+=float(dv@(full_delta*delta))
            for key in keys:
                a,b=key;trial=F+a*dF;trial_d=d+b*delta;trial_g=gradient+b*dg
                assert np.all(trial_d>=-1e-14) and np.all(trial_d<=1+1e-14)
                min_J=min(min_J,float(np.min(np.linalg.det(trial))))
                totals[key][0]+=dv@energy(trial,trial_d,trial_g,zero,zero,data,p['beta_s'])
                if key in force_keys:
                    totals[key][1]+=dv@directional(trial,trial_d,trial_g,zero,data,dF,zero,zero_g,p['beta_s'])
                    totals[key][2]+=dv@directional(trial,trial_d,trial_g,zero,data,zero_F,delta,dg,p['beta_s'])
    base=totals[(0.,0.)];energy_error=abs(base[0]/compiled-1);assert energy_error<1e-10 and min_J>0 and mass_u>0 and mass_d>0
    stiffness=p['numerical_proximal_coefficient']/p['numerical_pseudo_dt'];records=[]
    for h in hs:
        def derivative(axis,index):
            left=(-h,0.) if axis==0 else (0.,-h);far=(-2*h,0.) if axis==0 else (0.,-2*h)
            return float((3*base[index]-4*totals[left][index]+totals[far][index])/(2*h))
        Huu,Hdu=derivative(0,1),derivative(0,2);Hud,Hdd=derivative(1,1),derivative(1,2);cross=(Hud+Hdu)/2
        H=np.array([[Huu,cross],[cross,Hdd]]);Hnum=H.copy();Hnum[1,1]+=stiffness*mass_d
        scale=max(float(abs(H).max()),1e-30);sym_error=abs(Hud-Hdu)/scale
        ed=[]
        for axis in [0,1]:
            k=lambda j:(-j*h,0.) if axis==0 else (0.,-j*h)
            ed.append(float((2*base[0]-5*totals[k(1)][0]+4*totals[k(2)][0]-totals[k(3)][0])/h**2))
        floor=100*np.finfo(float).eps*max(abs(value[0]) for value in totals.values())/h**2
        energy_controls=all(abs(a-b)<.01*scale+floor for a,b in zip(ed,[Huu,Hdd]))
        required_d=None if Huu<=0 else max(0.,(cross*cross/Huu-Hdd)/mass_d)
        required_u=None if Hnum[1,1]<=0 else max(0.,(cross*cross/Hnum[1,1]-Huu)/mass_u)
        records.append(dict(difference_step=h,physical_projected_Hessian=H.tolist(),numerical_projected_Hessian=Hnum.tolist(),physical_eigenvalues=np.linalg.eigvalsh(H).tolist(),numerical_eigenvalues=np.linalg.eigvalsh(Hnum).tolist(),cross_derivatives=[Hud,Hdu],relative_cross_asymmetry=sym_error,energy_second_difference_diagonals=ed,energy_difference_roundoff_allowance=floor,energy_difference_controls_passed=energy_controls,required_damage_mass_stiffness_for_this_projection=required_d,required_displacement_mass_stiffness_at_current_damage_stiffness=required_u))
    controls=all(r['relative_cross_asymmetry']<1e-3 and r['energy_difference_controls_passed'] for r in records[-2:])
    result=dict(scope=__doc__,diagnostic_completed=True,derivative_controls_passed=controls,numerical_damage_stiffness=stiffness,damage_direction_reference_L2_squared=mass_d,displacement_direction_reference_L2_squared=mass_u,base_projected_physical_forces=base[1:].tolist(),base_projected_numerical_damage_force=float(base[2]+stiffness*mass_cross),relative_compiled_energy_error=energy_error,minimum_sampled_trial_J=min_J,active_damage_direction_zeroed=True,records=records,displacement_only_direction_negative=all(r['physical_projected_Hessian'][0][0]<0 for r in records[-2:]),current_numerical_projection_positive=all(min(r['numerical_eigenvalues'])>0 for r in records[-2:]),complete_Hessian_certified=False,physical_initialization_qualified=False,physical_opening_gate9_qualified=False,bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,'controls',controls,'negative u',result['displacement_only_direction_negative'],'positive numerical projection',result['current_numerical_projection_positive'],flush=True);assert controls

if __name__=='__main__':main()
