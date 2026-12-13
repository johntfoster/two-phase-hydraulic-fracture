"""Measure KGD observables and signed inventory changes in a frozen diagnostic packet.

Fixed initial-damage cell sets identify inventory locations. Reference-height
upper-side traces remain distinct from physical crack surfaces. These results
are diagnostics, with no complete trajectory or benchmark acceptance claim.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from circular_kgd_fields import basis
from rectangular_core_lookup import RectangularCore
from kgd_reference import toughness_solution

E=Path('validation/evidence/reference-model')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('capture');parser.add_argument('--name',required=True);a=parser.parse_args()
    out=E/(a.name+'.json');assert not out.exists();capture=E/(a.capture+'.json');c=json.loads(capture.read_text());assert c['passed'] and not c['source_execution_complete']
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p,h in c['bindings'].items():assert sha(p)==h,p
    p=c['parameters'];packet=Path(c['packet']);f=np.load(packet);points=f['points'];conn=f['connectivity'];X=points[conn];eta=p['opening_scale']
    times=f['times'];last=len(times)-1;names=list(f['global_names']);glob=dict(zip(names,f['global_values'].T));all_times=f['all_times']
    areas=np.zeros(len(conn));z,w=np.polynomial.legendre.leggauss(3)
    for x,wx in zip(z,w):
        for y,wy in zip(z,w):
            _,G,_,_=basis(x,y);jac=np.einsum('eni,nj->eij',X,G[0]);det=np.linalg.det(jac);assert np.min(det)>0;areas+=wx*wy*det
    masses=f['cell_water_mass_cell'];inventory=masses@areas
    pp=np.asarray(glob['water_mass'])[f['selected_indices']]
    inventory_error=float(np.max(abs(inventory-pp)));assert inventory_error<1e-9
    delta=(masses[-1]-masses[0])*areas;expected=p['source_quarter_rate']*(times[-1]-times[0]);defect=float(delta.sum()-expected)
    initial=f['nodal_d'][0,conn[:,:4]];matrix=np.max(initial,axis=1)<=.1;crack=np.min(initial,axis=1)>=.5;transition=~(matrix|crack)
    assert not np.any(matrix&crack)
    regions={}
    for label,mask in [('initially_intact_cells',matrix),('initially_damaged_cells',crack),('transition_cells',transition)]:
        values=delta[mask];regions[label]=dict(cells=int(mask.sum()),reference_area=float(areas[mask].sum()),signed_volume_change=float(values.sum()),positive_volume_change=float(np.maximum(values,0).sum()),negative_volume_change=float(np.minimum(values,0).sum()),fraction_of_injected_quarter_volume=float(values.sum()/expected))
    vertices=np.unique(conn[:,:4]);axis=vertices[abs(points[vertices,1])<1e-10];axis=axis[np.argsort(points[axis,0])];xx=points[axis,0]
    tip_records=[]
    for k in [0,last]:
        d=f['nodal_d'][k,axis];thresholds=[]
        for threshold in [.25,.5,.75]:
            below=np.flatnonzero(d<threshold)
            if len(below) and below[0]>0:
                j=int(below[0]);tip=float(xx[j-1]+(xx[j]-xx[j-1])*(d[j-1]-threshold)/(d[j-1]-d[j]))
            else:tip=None
            thresholds.append(dict(threshold=threshold,reference_half_length=tip))
        tip_records.append(dict(time=float(times[k]),thresholds=thresholds))
    core=RectangularCore(X,p['core_half_width'],p['core_height']);x=np.linspace(0,min(100,p['core_half_width']),801)
    traces=[]
    for y in sorted(set([p['starter_band_half_width'],p['spacing'],1.,2.])):
        if not 0<y<=p['core_height']:continue
        elements,xi,zeta=core.locate(x,y);N,_,P,_=basis(xi,zeta)
        displacement=np.column_stack([np.einsum('en,en->e',N,f['nodal_'+v][last,conn[elements]]) for v in ['ux','uy']])
        initial_u=np.einsum('en,en->e',N,f['nodal_uy'][0,conn[elements]])
        pressure=np.einsum('en,en->e',P,f['nodal_pw'][last,conn[elements,:4]])+f['cell_pressure_cell'][last,elements]
        traces.append(dict(reference_height=float(y),reference_x=x.tolist(),current_x=(x+displacement[:,0]).tolist(),upper_displacement_over_eta=(displacement[:,1]/eta).tolist(),upper_increment_over_eta=((displacement[:,1]-initial_u)/eta).tolist(),pressure_over_sigma0=(pressure/p['sigma0']).tolist(),physical_surface_identified=False))
    volume=float(times[-1]*p['Q_full_per_unit_height']/eta/p['ell0']**2)
    pin=(glob['pressure_continuous']+glob['pressure_enrichment'])/p['sigma0']
    reference=None
    if p['regime']=='toughness':
        ref=toughness_solution(float(times[-1]*p['Q_full_per_unit_height']),p)
        length=float(ref['length']);pressure=float(ref['pressure'])*p['sigma0'];reference=dict(reference='inviscid KGD with finite initial seed length',half_length=length,pressure_over_sigma0=float(ref['pressure']),full_center_opening_over_eta=float(ref['opening'])/eta,
            reference_x=x.tolist(),upper_surface_displacement_over_eta=(2*pressure/p['Eprime']*np.sqrt(np.maximum(length*length-x*x,0))/eta).tolist())
    published=None
    if p['regime']=='viscosity':
        path=Path('references/data/wilson-landis-published-curves')/('fig6-viscosity-pressure-'+str(p['darcy_exponent'])+'.csv');curve=np.genfromtxt(path,delimiter=',',names=True)
        valid=(curve['value']+curve['half_stroke_width'])<.599
        lo,hi=np.searchsorted(curve['volume'],volume,side='right')-1,np.searchsorted(curve['volume'],volume,side='right');in_range=lo>=0 and hi<len(curve)
        resolved=bool(in_range and valid[lo] and valid[hi]);published=dict(path=str(path),volume=volume,source_pressure_resolved_at_volume=resolved,
            interpolated_center=float(np.interp(volume,curve['volume'],curve['value'])),interpolated_half_stroke=float(np.interp(volume,curve['volume'],curve['half_stroke_width'])),endpoint_difference_if_resolved=None if not resolved else float(pin[-1]-np.interp(volume,curve['volume'],curve['value'])),clipped_region_excluded_from_pressure_agreement=True)
    result=dict(passed=True,scope=__doc__,capture=str(capture),source_case=c['source_case'],regime=p['regime'],parameters=p,
        final_time=float(times[-1]),comparison_injected_volume=volume,actual_inlet_pressure_over_sigma0=float(pin[-1]),
        compiled_cell_mass_integral_vs_global_maximum_difference=inventory_error,quarter_volume_increment=float(delta.sum()),expected_injected_quarter_volume=float(expected),global_volume_increment_defect=defect,
        fixed_initial_damage_region_inventory=regions,region_definition='Whole cells with all initial Q1 corners<=0.1 or>=0.5; remaining cells retained separately. Signed storage is not physical opening volume.',
        tip_contours=tip_records,upper_reference_height_traces=traces,toughness_reference=reference,published_viscosity_pressure=published,
        matrix_intact_Darcy_mobility=p['permeability']/p['viscosity'],
        upper_probe_location=p['upper_displacement_probe_point'],source_pressure_and_opening_scales_not_applied_twice=True,
        physical_surfaces_identified=False,complete_mass_work_acceptance=False,KGD_agreement_verified=False,
        bindings={str(q):sha(q) for q in [Path(__file__),capture,packet,Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('rectangular_core_lookup.py'),Path(__file__).with_name('kgd_reference.py')]})
    if published:result['bindings'][published['path']]=sha(published['path'])
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,json.dumps(dict(volume=volume,pressure=float(pin[-1]),regions=regions,reference=reference and {k:v for k,v in reference.items() if k not in ['reference_x','upper_surface_displacement_over_eta']})),flush=True)


if __name__=='__main__':main()
