"""Independent aggregate mechanical weak work in completed one-solid fractures.

Test mixture momentum with solid velocity, phase momentum with velocity relative
to the solid, and damage with its BE rate. Pressure work uses the volume quadrature and centered fraction-face lift.
A cellwise integration-by-parts calculation is retained as an aliasing diagnostic. This is not
a compressible-fluid free-energy/chemical-source-work audit or stability theorem.
"""
from pathlib import Path
import argparse,copy,hashlib,json,sys

import numpy as np
from netCDF4 import Dataset,chartostring

from model import Data,evaluate
from verify_weighted_fracture_transport import shapes
from transverse_mesh import reference_shapes,rectangular_layout
from intrinsic_fraction_gradient import fractions_and_gradient,rectangle_shape_hessians
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from pressure_potential_direction import directional


def fe_increment_directions(displacement_increment,damage_increment,xi,eta,h=None,reference_points=None):
    """Form virtual-work directions from FE DOF increments before interpolation.

    Subtracting two already formed F tensors can lose increments below the
    unit diagonal's roundoff, even when the nodal test is nonzero.
    """
    du=np.asarray(displacement_increment,float);dd=np.asarray(damage_increment,float)
    if du.ndim!=3 or du.shape[1:]!=(9,2) or dd.shape!=(len(du),4):
        raise ValueError('Require QUAD9 displacement and Q1 damage increments.')
    dF=np.zeros((len(du),3,3));dgradient=np.zeros((len(du),3))
    if reference_points is None:
        if h is None or h<=0:raise ValueError('Require positive uniform spacing or actual reference points.')
        _,G,P,B=shapes(xi,eta,h)
        dF[:,:2,:2]=np.einsum('eni,nj->eij',du,G)
        ddamage=dd@P;dgradient[:,:2]=dd@B
    else:
        points=np.asarray(reference_points,float)
        if points.shape!=(len(du),9,2):raise ValueError('Require one reference QUAD9 map per direction.')
        values=[reference_shapes(X,xi,eta) for X in points]
        G=np.array([s[1] for s in values]);P=values[0][2];B=np.array([s[3] for s in values])
        dF[:,:2,:2]=np.einsum('eni,enj->eij',du,G)
        ddamage=dd@P;dgradient[:,:2]=np.einsum('en,enj->ej',dd,B)
    return dF,ddamage,dgradient


def audit(case):
    E=Path('validation/evidence/reference-model');receipt=E/(case+'.json');run=json.loads(receipt.read_text());p=run['parameters']
    assert run['exit_code']==0 and p['material_interface']=='one_solid_s_g_w' and not p['matched'] and p['condense_solid_velocity'] and not p['freeze']
    gradient_control_path=E/'intrinsic-analytic-fraction-gradient-controls-r2.json'
    gradient_control=json.loads(gradient_control_path.read_text());assert gradient_control['passed']
    gradient_module=Path(__file__).with_name('intrinsic_fraction_gradient.py')
    control_bindings={Path(k).resolve():v for k,v in gradient_control['bindings'].items()}
    assert control_bindings[gradient_module.resolve()]==hashlib.sha256(gradient_module.read_bytes()).hexdigest()
    m=p['material'];phases=['g','w'] if p['gas'] else ['w'];indices=[0,1] if p['gas'] else [1]
    data=Data(G=np.array([m['G'],0.]),K=np.array([m['K'],0.]),Ks=np.array([m['K_s'],1.]),phi0=np.array([m['reference_solid_fraction'],0.]),
        rho0=np.array([m['reference_density'][0],1.,*m['reference_density'][1:]]),fluid_bulk=np.array([p.get('gas_bulk',1.),p['water_bulk']]),
        Gc=np.array([m['toughness'],0.]),ell=np.array([m['length'],1.]),shape=np.array([m['degradation_shape'],1.01]),capillary_offset=p.get('capillary_offset',0.),capillary_curvature=p['capillary_curvature'])
    # The mechanical pressure potential depends on pE, not on the fluid EOS.
    # Hold the CURRENT effective pressure fixed in its partial derivative.
    mechanical=copy.deepcopy(data);mechanical.fluid_bulk=np.zeros(2);mechanical.capillary_offset=mechanical.capillary_curvature=0.
    exodus=Path('build/reference-model')/(case+'.e')
    with Dataset(exodus) as f:
        conn=np.asarray(f['connect1'][:],dtype=int)-1
        X=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])[conn]
        names=list(chartostring(f['name_nod_var'][:]));en=list(chartostring(f['name_elem_var'][:]))
        nod={n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][:])[:,conn] for n in
             ['ux','uy','d','pw','sg']+['v'+phase+axis for phase in phases for axis in ['x','y']]}
        cell={n:np.asarray(f[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in ['pressure_cell','saturation_cell'] if n in en}
        times=np.asarray(f['time_whole'][:])
    layout=rectangular_layout(X);count=len(conn);u=np.stack([nod['ux'],nod['uy']],axis=-1)
    boundary=np.any((abs(X)<1e-12)|(abs(X-6)<1e-12),axis=-1)
    boundary_increment=float(np.max(abs(np.diff(u,axis=0)[:,boundary,:])))
    seed=(abs(X[:,:4,1]-3)<1e-8)&(X[:,:4,0]>=2-1e-12)&(X[:,:4,0]<=4+1e-12)
    seed_increment=float(np.max(abs(np.diff(nod['d'][:,:,:4],axis=0)[:,seed])))
    homogeneous_essential_test=boundary_increment==0. and seed_increment==0.
    velocity={phase:np.stack([nod['v'+phase+'x'],nod['v'+phase+'y']],axis=-1) for phase in phases}
    grid=layout['grid']
    def state(k,e,xi,eta,fraction_gradient=False):
        N,G,P,B,reference_det=reference_shapes(X[e],xi,eta);F=np.eye(3);F[:2,:2]+=u[k,e].T@G
        d=P@nod['d'][k,e,:4];grad=np.r_[B.T@nod['d'][k,e,:4],0.]
        pw=P@nod['pw'][k,e,:4]+cell['pressure_cell'][k,e]
        S=P@nod['sg'][k,e,:4]+(cell['saturation_cell'][k,e] if 'saturation_cell' in cell else 0.)
        physical=evaluate(F,d,grad,pw,S,data);J=np.linalg.det(F);inverse=np.linalg.inv(F)
        result=dict(F=F,d=d,grad=grad,pE=physical['pE'],J=J,inverse=inverse,N=N,G=G,reference_det=reference_det)
        if not k:return result
        vs=N@((u[k,e]-u[k-1,e])/(times[k]-times[k-1]))
        g=-m['degradation_shape']*np.expm1(np.log((m['degradation_shape']-1)/m['degradation_shape'])*(1-d)**2)
        gradpw=np.r_[B.T@nod['pw'][k,e,:4],0.];gradS=np.r_[B.T@nod['sg'][k,e,:4],0.]
        for phase,i in zip(phases,indices):
            phi=physical['fractions'][i];v=N@velocity[phase][k,e];relative=v-vs
            q=np.r_[phi*relative,0.];W=J*inverse@q
            gradv=np.zeros((3,3));gradv[:2,:2]=velocity[phase][k,e].T@G;gradv=gradv@inverse
            sym=(gradv+gradv.T)/2;dev=sym-np.eye(3)*np.trace(sym)/3
            mu=m['gas_viscosity'] if phase=='g' else m['water_viscosity'];sf=S if phase=='g' else 1-S
            drag=g*mu/(m['permeability']*(sf*sf+1e-4))*np.dot(q,q)
            shear=2*(1-g)*phi*mu*np.sum(dev*dev)
            result[phase]=dict(phi=phi,pressure=physical['pg' if phase=='g' else 'pw'],W=W,relative=np.r_[relative,0.],
                drag=J*drag,shear=J*shear,relative_dilation=float(np.trace(gradv)-np.trace(((u[k,e]-u[k-1,e])/ (times[k]-times[k-1])).T@G@inverse[:2,:2])),pressure_gradient=gradpw+(p['capillary_curvature']*gradS if phase=='g' else 0.))
        if fraction_gradient:
            H,Hd=rectangle_shape_hessians(xi,eta,layout['widths'][e],layout['heights'][e])
            F_gradient=np.zeros((3,3,3));F_gradient[:2]=np.einsum('ni,njk->ijk',u[k,e],H)
            damage_hessian=np.einsum('n,njk->jk',nod['d'][k,e,:4],Hd)
            exact=fractions_and_gradient(F,d,grad,pw,S,F_gradient,damage_hessian,gradpw,gradS,data)
            result['fraction_root_consistency_defect']=float(np.max(abs(exact['fractions']-physical['fractions'])))
            for phase,i in zip(phases,indices):
                r=result[phase]
                r['volume_pressure_power']=-J*r['pressure']*(r['phi']*r['relative_dilation']+np.dot(exact['spatial_fraction_gradient'][i],r['relative']))
        return result
    nodes,weights=np.polynomial.legendre.leggauss({'FIFTH':3,'SEVENTH':4,'NINTH':5}[p.get('quadrature_order','FIFTH')]);records=[];cofactor_error=trace_error=gradient_error=0.
    for k in range(1,len(times)):
        dt=times[k]-times[k-1];material=damage_heat=drag_heat=shear_heat=pressure_volume=pressure_face=original_pressure_volume=original_pressure_face=0.
        for xi,wx in zip(nodes,weights):
            for eta,wy in zip(nodes,weights):
                current=[state(k,e,xi,eta,True) for e in range(count)]
                F,d,grad,pE=[np.array([r[key] for r in current]) for key in ['F','d','grad','pE']]
                dF,dd,dgrad=fe_increment_directions(u[k]-u[k-1],nod['d'][k,:,:4]-nod['d'][k-1,:,:4],xi,eta,reference_points=X)
                slope=directional(F,d,grad,pE,mechanical,dF,dd,dgrad)
                point_weights=wx*wy*np.array([r['reference_det'] for r in current])
                material+=np.sum(point_weights*slope)/dt
                damage_heat+=p.get('damage_viscosity',.001)*sum(weight*r['J']*(delta/dt)**2 for r,delta,weight in zip(current,dd,point_weights))
                for r,weight in zip(current,point_weights):
                    gradient_error=max(gradient_error,r['fraction_root_consistency_defect'])
                    for phase in phases:
                        drag_heat+=weight*r[phase]['drag'];shear_heat+=weight*r[phase]['shear']
                        original_pressure_volume+=weight*r[phase]['volume_pressure_power']
                        pressure_volume+=weight*np.dot(r[phase]['pressure_gradient'],r[phase]['W'])
        for (i,j),left in grid.items():
            for axis,key in [(0,(i+1,j)),(1,(i,j+1))]:
                if key not in grid:continue
                right=grid[key];normal=np.eye(3)[axis]
                edge_length=layout['heights'][left] if axis==0 else layout['widths'][left]
                for z,w in zip(nodes,weights):
                    l=state(k,left,1,z) if axis==0 else state(k,left,z,1)
                    r=state(k,right,-1,z) if axis==0 else state(k,right,z,-1)
                    cofactor_error=max(cofactor_error,float(np.max(abs(l['J']*l['inverse'].T@normal-r['J']*r['inverse'].T@normal))))
                    for phase in phases:
                        trace_error=max(trace_error,float(np.max(abs(l[phase]['relative']-r[phase]['relative']))))
                        cofactor=(l['J']*l['inverse'].T+r['J']*r['inverse'].T)/2
                        original_pressure_face-=edge_length*w/2*(l[phase]['pressure']+r[phase]['pressure'])/2*(r[phase]['phi']-l[phase]['phi'])*np.dot(cofactor@normal,(l[phase]['relative']+r[phase]['relative'])/2)
                        pressure_face-=edge_length*w/2*(l[phase]['pressure']-r[phase]['pressure'])*np.dot((l[phase]['W']+r[phase]['W'])/2,normal)
        new_upper=int(np.count_nonzero((nod['d'][k,:,:4]>=1-1e-12)&(nod['d'][k-1,:,:4]<1-1e-10)))
        pressure=original_pressure_volume+original_pressure_face;weak=float(material+damage_heat+drag_heat+shear_heat+pressure)
        scale=max(abs(material),abs(damage_heat+drag_heat+shear_heat),abs(pressure),1e-20)
        records.append(dict(time=float(times[k]),material_pressure_potential_direction_power=float(material),damage_dissipation=float(damage_heat),
            darcy_heating=float(drag_heat),intrinsic_shear_heating=float(shear_heat),pressure_volume_work=float(original_pressure_volume),centered_pressure_fraction_face_work=float(original_pressure_face),
            integrated_by_parts_pressure_work=float(pressure_volume+pressure_face),pressure_integration_by_parts_quadrature_difference=float(pressure-pressure_volume-pressure_face),
            absolute_weak_work_defect=weak,relative_weak_work_defect=abs(weak)/scale,new_upper_damage_vertices=new_upper,
            passed=bool(abs(weak)/scale<2e-6 and new_upper==0)))
    paths=[Path(__file__),gradient_control_path,gradient_module,receipt,exodus,Path(__file__).with_name('model.py'),Path(__file__).with_name('verify_weighted_fracture_transport.py'),
           Path(__file__).parent/'wilson_landis/pressure_potential_direction.py',Path(__file__).parent/'wilson_landis/batched_pressure_potential.py',Path(__file__).with_name('transverse_mesh.py'),Path(__file__).parent/'wilson_landis/circular_mesh.py']
    return dict(quadrature_order=p.get('quadrature_order','FIFTH'),passed=all(r['passed'] for r in records) and cofactor_error<1e-11 and trace_error<1e-11 and gradient_error<1e-12 and homogeneous_essential_test,case=case,relative_work_gate=2e-6,
        maximum_essential_displacement_increment=boundary_increment,maximum_fixed_seed_damage_increment=seed_increment,homogeneous_essential_test_passed=homogeneous_essential_test,maximum_fraction_root_consistency_defect=gradient_error,fraction_root_consistency_gate=1e-12,fraction_gradient_evaluation='analytic implicit scalar-root derivative',maximum_face_normal_cofactor_jump=cofactor_error,maximum_relative_velocity_trace_jump=trace_error,records=records,
        compressible_fluid_free_energy_and_chemical_source_work_audited=False,propagation_or_energy_stability_established=False,
        reference_geometry='actual_affine_QUAD9_rectangles',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True);a=p.parse_args()
    output=Path('validation/evidence/reference-model')/(a.name+'.json');assert not output.exists()
    try:result=dict(scope=__doc__,**audit(a.case))
    except Exception as error:
        output.write_text(json.dumps(dict(passed=False,case=a.case,error=repr(error)),indent=2)+'\n');raise
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,result['passed'])
    assert result['passed'],'Preserve failed evidence; do not relax the work gate.'


if __name__=='__main__':main()
