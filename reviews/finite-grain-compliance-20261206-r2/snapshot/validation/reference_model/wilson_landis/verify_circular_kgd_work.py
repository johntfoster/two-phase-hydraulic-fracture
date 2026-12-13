"""Combined finite-material, fluid and circular-exterior endpoint weak work.

Retain signed material/exterior backward-Euler remainders separately from
physical dissipation and numerical pressure work. This is a short-run work
gate, not an energy-stability theorem or propagation convergence result.
"""
from pathlib import Path
import argparse
import json

import numpy as np

from circular_kgd_fields import Fields, edge_point
from pressure_potential_direction import directional
from verify_circular_exterior import restoring_matrix
from verify_circular_kgd_mass import sha


def audit(case,mass_name):
    mass_path=Path('validation/evidence/reference-model')/(mass_name+'.json')
    mass=json.loads(mass_path.read_text());assert mass['passed'] and mass['case']==case
    assert all(sha(p)==h for p,h in mass['bindings'].items())
    f=Fields(case);p=f.p;elements=np.arange(len(f.conn));times=f.times
    opening_scale=p.get('opening_scale',1.)
    modes=p['modes'];count=2*modes+1;R=p['radius'];G=p['exterior_G'];lam=p['exterior_K']-2*G/3
    D=np.zeros((count,count));D[0,0]=restoring_matrix(0,G,lam,R)[0,0]
    for h in range(modes):
        D[1+2*h:3+2*h,1+2*h:3+2*h]=restoring_matrix(2*(h+1),G,lam,R)
    norms=np.full(count,np.pi*R/4);norms[0]*=2
    amplitudes=np.stack([f.global_values['modal_'+str(i)] for i in range(count)],axis=-1)
    exterior_energy=np.einsum('ti,ij,tj->t',amplitudes,np.diag(norms)@D,amplitudes)/2
    exterior_power=np.zeros(len(times));moments=np.zeros_like(amplitudes)
    nodes,weights=np.polynomial.legendre.leggauss(3)
    faces=[]
    for e,conn in enumerate(f.conn):
        for side,face in enumerate([(0,1,4),(1,2,5),(2,3,6),(3,0,7)]):
            if np.max(abs(np.linalg.norm(f.X[e,list(face)],axis=-1)-R))<1e-8:
                faces.append((e,side))
    assert len(faces)==p['exterior_faces']
    maximum_mean_normal_flux=0.
    normal_flux_square=np.zeros(len(times));total_flux_square=np.zeros(len(times))
    for side in range(4):
        e=np.array([e for e,s in faces if s==side],dtype=int)
        if not len(e):continue
        direction=np.array([(1.,0.),(0.,1.),(-1.,0.),(0.,-1.)][side])
        face_flux=np.zeros((len(times),len(e)))
        for z,w in zip(nodes,weights):
            xi,eta=edge_point(side,z)
            for k in range(len(times)):
                s=f.state(k,e,xi,eta)
                x=np.einsum('en,eni->ei',s['N'],f.X[e])
                tangent=np.einsum('eij,j->ei',s['reference_jacobian'],direction)
                ds=np.linalg.norm(tangent,axis=-1)
                normal=np.stack([tangent[:,1],-tangent[:,0]],axis=-1)/ds[:,None]
                r=np.linalg.norm(x,axis=-1);radial=x/r[:,None]
                azimuthal=np.stack([-radial[:,1],radial[:,0]],axis=-1)
                theta=np.arctan2(x[:,1],x[:,0]);B=np.zeros((len(e),2,count));B[:,:,0]=radial
                for h in range(modes):
                    n=2*(h+1);B[:,:,1+2*h]=radial*np.cos(n*theta)[:,None]
                    B[:,:,2+2*h]=azimuthal*np.sin(n*theta)[:,None]
                circle=R*np.einsum('ei,ei->e',x,normal)/(r*r)
                weight=w*ds*circle
                face_flux[k]+=w*ds*np.einsum('ei,ei->e',s['W'][:,:2],normal)
                area_vector=s['J'][:,None]*np.einsum('eji,ej->ei',s['inverse'][:,:2,:2],normal)
                area=np.linalg.norm(area_vector,axis=-1)
                current_normal=area_vector/area[:,None]
                normal_flux_square[k]+=np.sum(w*ds*area*np.einsum('ei,ei->e',s['q'][:,:2],current_normal)**2)
                total_flux_square[k]+=np.sum(w*ds*area*np.sum(s['q'][:,:2]**2,axis=-1))
                displacement=np.einsum('en,eni->ei',s['N'],f.u[k,e])
                moments[k]+=np.einsum('e,eij,ei->j',weight,B,displacement)
                if k:
                    velocity=np.einsum('en,eni->ei',s['N'],(f.u[k,e]-f.u[k-1,e])/(times[k]-times[k-1]))
                    traction=np.einsum('eij,j->ei',B,D@amplitudes[k])
                    exterior_power[k]+=np.sum(weight*np.einsum('ei,ei->e',traction,velocity))
        maximum_mean_normal_flux=max(maximum_mean_normal_flux,float(np.max(abs(face_flux))))
    modal_error=float(np.max(abs(moments-norms[None,:]*amplitudes)))
    records=[];components=mass['power_components']
    vertices=np.unique(f.conn[:,:4])
    for k in range(1,len(times)):
        dt=times[k]-times[k-1];Hpower=pressure_storage=0.
        for xi,wx in zip(nodes,weights):
            for eta,wy in zip(nodes,weights):
                s=f.state(k,elements,xi,eta,material=True);old=f.state(k-1,elements,xi,eta,material=True)
                slope=directional(s['F'],s['d'],s['grad_d'],s['pressure'],f.data,
                                  s['F']-old['F'],s['d']-old['d'],s['grad_d']-old['grad_d'])
                dv=wx*wy*s['reference_det']
                Hpower+=float(np.sum(dv*slope))/dt
                pressure_storage+=float(np.sum(dv*s['pressure']*(s['water_volume']-old['water_volume'])))/dt
        source=components['source_power'][k];heat=components['physical_heating'][k]
        numerical=components['numerical_pressure_work'][k]
        weak=source-heat-numerical-Hpower-pressure_storage-exterior_power[k]
        scale=max(abs(source),abs(heat),abs(numerical),abs(Hpower+pressure_storage),abs(exterior_power[k]),opening_scale**5*1e-20)
        interior_rate=(components['interior_energy'][k]-components['interior_energy'][k-1])/dt
        exterior_rate=(exterior_energy[k]-exterior_energy[k-1])/dt
        material_remainder=Hpower+pressure_storage-interior_rate
        exterior_remainder=exterior_power[k]-exterior_rate
        added=int(np.count_nonzero((f.nodal['d'][k,vertices]>=1-1e-12)&
                                   (f.nodal['d'][k-1,vertices]<1-1e-10)))
        records.append(dict(time=float(times[k]),relative_weak_work_defect=abs(weak)/scale,
            comparison_time=float(times[k])/p.get('time_scale',1.),
            absolute_weak_work_defect=weak,source_power=source,physical_heating=heat,numerical_pressure_work=numerical,
            pressure_potential_direction_power=Hpower,endpoint_pressure_storage_work=pressure_storage,
            exterior_traction_power=float(exterior_power[k]),interior_energy_rate=interior_rate,
            exterior_energy_rate=float(exterior_rate),signed_material_BE_remainder=material_remainder,
            signed_exterior_BE_remainder=float(exterior_remainder),
            total_energy_defect_after_measured_remainders=float(source-heat-numerical-interior_rate-exterior_rate-
                                                             material_remainder-exterior_remainder),
            new_upper_bound_damage_vertices=added,passed=bool(abs(weak)/scale<2e-6 and added==0)))
    flux_ratios=np.sqrt(np.divide(normal_flux_square,total_flux_square,
        out=np.zeros_like(normal_flux_square),where=total_flux_square>0))
    return dict(passed=all(r['passed'] for r in records) and modal_error/opening_scale<2e-10 and maximum_mean_normal_flux/opening_scale**4<3e-8,case=case,
        maximum_modal_projection_defect=modal_error,relative_work_gate=2e-6,
        opening_scale=opening_scale,comparison_normalized_modal_projection_defect=modal_error/opening_scale,
        comparison_normalized_mean_normal_flux=maximum_mean_normal_flux/opening_scale**4,
        maximum_outer_face_mean_reference_normal_volume_flux=maximum_mean_normal_flux,
        current_normal_to_total_relative_volume_flux_L2_ratio=flux_ratios.tolist(),
        pointwise_impermeability_at_finite_resolution=False,
        records=records,exterior_energy=exterior_energy.tolist(),
        propagation_or_energy_stability_established=False,
        bindings={str(p):sha(p) for p in [Path(__file__),mass_path,f.receipt_path,f.exodus,
            Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('pressure_potential_direction.py'),
            Path(__file__).with_name('batched_pressure_potential.py'),Path(__file__).with_name('verify_circular_exterior.py')]})


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--mass',required=True);p.add_argument('--name',required=True)
    a=p.parse_args();out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    try:result=dict(scope=__doc__,**audit(a.case,a.mass))
    except Exception as error:
        out.write_text(json.dumps(dict(scope=__doc__,case=a.case,passed=False,error=repr(error)),indent=2)+'\n');raise
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,result['passed'],[(r['time'],r['relative_weak_work_defect']) for r in result['records']])
    assert result['passed'],'Preserve failed work evidence; do not relax gates.'


if __name__=='__main__':main()
