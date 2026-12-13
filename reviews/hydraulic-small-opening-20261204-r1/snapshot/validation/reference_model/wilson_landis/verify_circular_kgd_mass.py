"""Independent curved-mesh KGD phase storage and complete CG/P0 mass rows.

Also record physical heating and numerical pressure work for a subsequent
combined interior/exterior weak-work audit. Mass acceptance alone does not
establish that work identity, propagation or source-figure agreement.
"""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from netCDF4 import Dataset, chartostring

from circular_kgd_fields import Fields, edge_point


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(case):
    f=Fields(case);p=f.p;elements=np.arange(len(f.conn));times=f.times
    opening_scale=p.get('opening_scale',1.)
    assert len(times)>1
    nodes,weights=np.polynomial.legendre.leggauss(3)
    areas=np.zeros(len(elements));masses=np.zeros((len(times),len(elements)))
    cg=np.zeros((len(times)-1,len(f.points)))
    energies=np.zeros(len(times));heating=np.zeros(len(times))
    minimum_fraction=1.
    for xi,wx in zip(nodes,weights):
        for eta,wy in zip(nodes,weights):
            old=None
            for k in range(len(times)):
                s=f.state(k,elements,xi,eta,material=True,heating=k>0)
                dv=wx*wy*s['reference_det']
                if k==0:areas+=dv
                masses[k]+=dv*s['water_volume']
                energies[k]+=np.sum(dv*s['energy'])
                minimum_fraction=min(minimum_fraction,float(s['pore_fraction'].min()))
                if k:
                    rate=(s['water_volume']-old['water_volume'])/(times[k]-times[k-1])
                    residual=dv[:,None]*(s['P']*rate[:,None]-np.einsum('enj,ej->en',s['B'],s['W'][:,:2]))
                    np.add.at(cg[k-1],f.conn[:,:4].ravel(),residual.ravel())
                    heating[k]+=np.sum(dv*s['heating'])
                old=s
    average=masses/areas[None,:]
    mass_average_error=float(np.max(abs(average-f.cell['water_mass_cell'])))
    cell=np.diff(masses,axis=0)/np.diff(times)[:,None]
    pairs={};interior=[];exterior=[]
    edge_vertices=[(0,1),(1,2),(2,3),(3,0)]
    for e,conn in enumerate(f.conn):
        for side,(a,b) in enumerate(edge_vertices):
            key=tuple(sorted((conn[a],conn[b])))
            if key in pairs:
                neighbor,other=pairs.pop(key);interior.append((neighbor,other,e,side))
            else:pairs[key]=(e,side)
    exterior=list(pairs.values())
    numerical=np.zeros(len(times))
    for side in range(4):
        for other in range(4):
            selected=np.array([r for r in interior if r[1]==side and r[3]==other],dtype=int).reshape(-1,4)
            if not len(selected):continue
            left,right=selected[:,0],selected[:,2]
            for z,w in zip(nodes,weights):
                x,y=edge_point(side,z);xr,yr=edge_point(other,-z)
                for k in range(1,len(times)):
                    a=f.state(k,left,x,y,mobility=True)
                    b=f.state(k,right,xr,yr,mobility=True)
                    direction=np.array([(1.,0.),(0.,1.),(-1.,0.),(0.,-1.)][side])
                    tangent=np.einsum('eij,j->ei',a['reference_jacobian'],direction)
                    area_vector=np.stack([tangent[:,1],-tangent[:,0]],axis=-1)
                    length=np.linalg.norm(area_vector,axis=-1);normal=area_vector/length[:,None]
                    jump=a['pressure']-b['pressure']
                    mobility=.5*np.einsum('ei,eij,ej->e',normal,
                        a['mobility'][:,:2,:2]+b['mobility'][:,:2,:2],normal)
                    penalty=4/np.minimum(f.h[left],f.h[right])*mobility
                    rate=.5*np.einsum('ei,ei->e',a['W'][:,:2]+b['W'][:,:2],normal)+penalty*jump
                    np.add.at(cell[k-1],left,w*length*rate)
                    np.add.at(cell[k-1],right,-w*length*rate)
                    numerical[k]+=np.sum(w*length*penalty*jump*jump)
    source_node=int(np.flatnonzero(np.linalg.norm(f.points,axis=1)<1e-12)[0])
    source_cells=np.flatnonzero(np.any(f.conn[:,:4]==source_node,axis=-1))
    cell[:,source_cells]-=p['source_quarter_rate']/len(source_cells)
    cg[:,source_node]-=p['source_quarter_rate']
    cell+=areas[None,:]*f.global_values['pressure_gauge'][1:,None]
    total=masses.sum(axis=-1)
    global_error=float(np.max(abs(total-total[0]-p['source_quarter_rate']*(times-times[0]))))
    cg_error=float(np.max(abs(cg)));cell_error=float(np.max(abs(cell)))
    initial_case=p.get('restart_from',p['prepared_case'])
    prepared_path=Path('build/reference-model/wilson-landis')/(initial_case+'.e')
    with Dataset(prepared_path) as prepared:
        names=list(chartostring(prepared['name_nod_var'][:]))
        xy=np.column_stack([np.asarray(prepared['coordx'][:]),np.asarray(prepared['coordy'][:])])
        lookup={tuple(np.round(v,12)):i for i,v in enumerate(xy)}
        ids=np.array([lookup[tuple(np.round(v,12))] for v in f.points])
        prepared_fields={n:np.asarray(prepared[f'vals_nod_var{names.index(n)+1}'][-1])[ids]
                         for n in ['ux','uy','d']}
        vertices=np.unique(f.conn[:,:4])
        initial_errors={n:float(np.max(abs(f.nodal[n][0]-prepared_fields[n]))) for n in ['ux','uy']}
        initial_errors['damage_Q1_degrees_of_freedom']=float(np.max(abs(
            f.nodal['d'][0,vertices]-prepared_fields['d'][vertices])))
        raw_damage_output_error=float(np.max(abs(f.nodal['d'][0]-prepared_fields['d'])))
        # Damage is Q1: midside Exodus values are output interpolation, not
        # damage degrees of freedom. Reconstruct both bulk fields from corners.
        local_nodes=[(-1,-1),(1,-1),(1,1),(-1,1),(0,-1),(1,0),(0,1),(-1,0),(0,0)]
        reconstruction_error=0.
        for xi,eta in local_nodes:
            N=np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
            reconstruction_error=max(reconstruction_error,float(np.max(abs(
                (f.nodal['d'][0,f.conn[:,:4]]-prepared_fields['d'][f.conn[:,:4]])@N))))
        initial_errors['damage_all_bulk_Q2_locations_reconstructed_from_Q1']=reconstruction_error
        if 'restart_from' in p:
            for n in ['qx','qy']:
                parent=np.asarray(prepared[f'vals_nod_var{names.index(n)+1}'][-1])[ids]
                initial_errors[n]=float(np.max(abs(f.nodal[n][0]-parent)))
            parent=np.asarray(prepared[f'vals_nod_var{names.index("pw")+1}'][-1])[ids]
            initial_errors['pressure_Q1_degrees_of_freedom']=float(np.max(abs(f.nodal['pw'][0,vertices]-parent[vertices])))
            enames=list(chartostring(prepared['name_elem_var'][:]))
            parent_conn=np.asarray(prepared['connect1'][:],dtype=int)-1
            parent_keys={tuple(sorted(conn)):i for i,conn in enumerate(parent_conn)}
            order=np.array([parent_keys[tuple(sorted(ids[conn]))] for conn in f.conn])
            pressure=np.asarray(prepared[f'vals_elem_var{enames.index("pressure_cell")+1}eb1'][-1])[order]
            initial_errors['pressure_cell']=float(np.max(abs(f.cell['pressure_cell'][0]-pressure)))
        initial_error=max(initial_errors.values())
    inlet=f.global_values['pressure_continuous']+f.global_values['pressure_enrichment']
    source_power=p['source_quarter_rate']*inlet
    normalized_initial={key:value/(opening_scale**4 if key in ['qx','qy'] else
        opening_scale if key in ['ux','uy','pressure_Q1_degrees_of_freedom','pressure_cell'] else 1.)
        for key,value in initial_errors.items()}
    normalized=dict(constitutive_average=mass_average_error/opening_scale,global_mass=global_error/opening_scale,
                    cell_mass_rate=cell_error/opening_scale**4,continuous_mass_rate=cg_error/opening_scale**4,
                    initial_fields=max(normalized_initial.values()))
    gates=dict(constitutive_average=normalized['constitutive_average']<2e-10,
        global_mass=normalized['global_mass']<2e-8,all_cell_mass_rows=normalized['cell_mass_rate']<3e-8,
        all_continuous_mass_rows=normalized['continuous_mass_rate']<3e-8,prepared_fields=normalized['initial_fields']<2e-11,
        sampled_pore_admissibility=minimum_fraction>0)
    return dict(passed=all(gates.values()),gates=gates,case=case,accepted_steps=len(times)-1,
        final_time=float(times[-1]),maximum_constitutive_average_defect=mass_average_error,
        opening_scale=opening_scale,comparison_final_time=float(times[-1])/p.get('time_scale',1.),
        comparison_normalized_defects=normalized,comparison_normalized_initial_field_defects=normalized_initial,
        maximum_global_mass_defect=global_error,maximum_cell_mass_rate_defect=cell_error,
        maximum_continuous_mass_rate_defect=cg_error,maximum_initial_field_defect=initial_error,
        initial_field_defects=initial_errors,
        initial_case=initial_case,
        initialization='native_restart' if 'restart_from' in p else 'mechanical_preparation_transfer',
        raw_exodus_interpolated_damage_difference=raw_damage_output_error,
        damage_comparison_scope='Q1 degrees of freedom and their bulk interpolation; non-DOF midside output averaging on lower-dimensional boundary is recorded separately',
        minimum_volume_pore_fraction=minimum_fraction,bulk_elements=len(elements),
        lower_boundary_elements_excluded=True,reference_area=float(areas.sum()),
        expected_quarter_circle_area=float(np.pi*p['radius']**2/4),
        source_containing_bulk_elements=len(source_cells),cell_h_reconstruction_maximum_defect=float(np.max(abs(f.h-f.cell['cell_h']))),
        power_components=dict(source_power=source_power.tolist(),physical_heating=heating.tolist(),
            numerical_pressure_work=numerical.tolist(),interior_energy=energies.tolist()),
        combined_interior_exterior_weak_work_verified=False,
        bindings={str(path):sha(path) for path in [Path(__file__),Path(__file__).with_name('circular_kgd_fields.py'),
            Path(__file__).with_name('batched_pressure_potential.py'),Path(__file__).parents[1]/'model.py',
            f.receipt_path,f.exodus,prepared_path]})


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True)
    a=p.parse_args();out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    try:result=dict(scope=__doc__,**audit(a.case))
    except Exception as error:
        out.write_text(json.dumps(dict(scope=__doc__,case=a.case,passed=False,error=repr(error)),indent=2)+'\n')
        raise
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(out,result['gates'])
    assert result['passed'],'Preserve failed mass audit; do not relax gates.'


if __name__=='__main__':main()
