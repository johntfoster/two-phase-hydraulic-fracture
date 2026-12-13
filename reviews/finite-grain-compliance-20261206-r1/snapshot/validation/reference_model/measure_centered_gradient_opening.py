"""Intact-patch opening candidates and excess-strain localization in saved fields.

Straight horizontal symmetry is explicitly required. Candidates, sensitivity,
closed/negative values and failures are retained. No candidate is automatically
accepted as a physical side, and prescribed sampling width never defines aperture.
"""
from pathlib import Path
import argparse,csv,hashlib,json,sys

import numpy as np
from netCDF4 import Dataset,chartostring
from scipy.optimize import brentq

sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from circular_mesh import shape
from opening_geometry import MeasurementError,mesh_section,inverse_map
from opening_side_patch import fit_patches,background,excess_normal_gradient
from section_profiles import cumulative_localization
from transverse_mesh import rectangular_layout



def sampling_plan(length,sample_extent=None,tangent_half_width=None):
    """Reference patch windows scaled by the supplied regularization length.

    Damage and fit uncertainty still decide whether these are usable patches.
    The windows do not define opening or imply physical-side acceptance.
    """
    if not np.isfinite(length) or length<=0:raise ValueError('Require a positive regularization length.')
    windows=[tuple(length*np.array(w)) for w in [(3.,4.),(3.5,4.5),(4.,5.5)]]
    extent=5.5*length if sample_extent is None else sample_extent
    width=.5*length if tangent_half_width is None else tangent_half_width
    if not np.isfinite(extent) or extent<windows[-1][1] or not np.isfinite(width) or width<=0:
        raise ValueError('Sampling controls must be positive and cover all fit windows.')
    return dict(regularization_length=float(length),normal_windows=windows,
                primary_window=windows[1],sample_extent=float(extent),tangent_half_width=float(width),
                reference_windows_are_not_current_opening=True)



def damage_widths(geometry,damage_at):
    """Damage contour widths on a current section, independent of aperture fits."""
    widths=[]
    for threshold in [.1,.5,.9]:
        crossings=[];flat=[]
        for chord in geometry['chords']:
            lo,hi=chord['clipped_interval'];cell=chord['cell'];z=np.linspace(lo,hi,17)
            values=[damage_at(cell,s)-threshold for s in z]
            for low,high,left,right in zip(z[:-1],z[1:],values[:-1],values[1:]):
                if left==right==0:
                    flat.append([float(low),float(high)]);continue
                if left==0:root=low
                elif right==0:root=high
                elif left*right<0:root=brentq(lambda s:damage_at(cell,s)-threshold,low,high,xtol=1e-12)
                else:continue
                if not any(abs(root-old)<1e-9 for old in crossings):crossings.append(float(root))
        crossings.sort();widths.append(dict(damage_threshold=threshold,current_crossings=crossings,
            current_width=crossings[-1]-crossings[0] if len(crossings)==2 and not flat else None,ambiguous=len(crossings)!=2 or bool(flat)))
        if flat:widths[-1]['flat_contour_intervals']=flat
    return widths


def centered_position(N,nodes):
    return nodes[8]+N@(nodes-nodes[8])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True)
    p.add_argument('--stations',nargs='+',type=float);p.add_argument('--center-y',type=float,default=3.)
    p.add_argument('--tip-locations');p.add_argument('--tip-threshold',type=float,default=.5)
    p.add_argument('--state',type=int,default=-1);p.add_argument('--tangent-half-width',type=float)
    p.add_argument('--sample-extent',type=float)
    p.add_argument('--straight-horizontal-symmetry',action='store_true',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');output=E/(a.name+'.json');assert not output.exists()
    run_path=E/(a.case+'.json');run=json.loads(run_path.read_text());params=run['parameters']
    assert run['exit_code']==0 and params['material_interface']=='one_solid_s_g_w' and not params['matched']
    exodus=Path('build/reference-model')/(a.case+'.e')
    with Dataset(exodus) as f:
        assert f['connect1'].elem_type=='QUAD9'
        conn=np.asarray(f['connect1'][:],dtype=int)-1
        X=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])])[conn]
        times=np.asarray(f['time_whole'][:]);k=a.state if a.state>=0 else len(times)+a.state
        if not 0<=k<len(times):raise ValueError('Saved state unavailable.')
        names=list(chartostring(f['name_nod_var'][:]))
        nod={n:np.asarray(f[f'vals_nod_var{names.index(n)+1}'][k])[conn] for n in ['ux','uy','d']}
    u=np.stack([nod['ux'],nod['uy']],axis=-1);current=X+u
    layout=rectangular_layout(X);grid=layout['grid']
    def interpolate(e,z):
        xi,eta=z;N,G=shape(xi,eta)
        P=np.array([(1-xi)*(1-eta),(1+xi)*(1-eta),(1+xi)*(1+eta),(1-xi)*(1+eta)])/4
        F=np.eye(2)+u[e].T@G@np.linalg.inv((X[e]-X[e,8]).T@G)
        return N@u[e],float(P@nod['d'][e,:4]),F,centered_position(N,X[e])
    def reference_sample(point):
        index=(int(np.searchsorted(layout['x_edges'],point[0],side='right')-1),int(np.searchsorted(layout['y_edges'],point[1],side='right')-1));e=grid.get(index)
        if e is None:raise MeasurementError('Reference patch sample outside the square mesh.')
        spacing=np.array([layout['widths'][e],layout['heights'][e]])
        local=2*(np.asarray(point)-X[e,0])/spacing-1
        value=interpolate(e,local)
        if np.linalg.norm(value[3]-point)>1e-10*min(spacing):raise MeasurementError('Reference point does not map to the declared rectangle.')
        return value
    tip_path=None;tip_sections={};unavailable_tip_sections=[]
    if bool(a.stations)==bool(a.tip_locations):raise ValueError('Choose explicit stations or a saved own-tip distance record.')
    if a.tip_locations:
        tip_path=E/(a.tip_locations+'.json');tip=json.loads(tip_path.read_text())
        assert tip['case']==a.case and tip['bindings'][str(exodus)]==hashlib.sha256(exodus.read_bytes()).hexdigest()
        saved=[r for r in tip['records'] if r['time']==float(times[k])];assert len(saved)==1
        thresholds=[r for r in saved[0]['thresholds'] if r['threshold']==a.tip_threshold];assert len(thresholds)==1
        assert thresholds[0].get('component_normal_ridge_passed',saved[0]['sampled_normal_ridge_passed'])
        candidates=thresholds[0].get('stations',[])
        a.stations=[]
        for station in candidates:
            if not station['available']:unavailable_tip_sections.append(station);continue
            if abs(station['current_tangent'][1])>1e-9:raise MeasurementError('Own-tip section is not horizontal; this adapter requires straight symmetry.')
            reference=station['reference_x'];a.stations.append(reference);tip_sections[reference]=station
    records=[];patch_samples=[]
    plan=sampling_plan(params['material']['length'],a.sample_extent,a.tangent_half_width)
    windows=plan['normal_windows'];a.sample_extent=plan['sample_extent'];a.tangent_half_width=plan['tangent_half_width']
    for station in a.stations:
        center=np.array([station,a.center_y]);points=np.array([center+[x,y] for x in np.linspace(-a.tangent_half_width,a.tangent_half_width,7) for y in np.linspace(-a.sample_extent,a.sample_extent,321)])
        sampled=[reference_sample(point) for point in points];displacement=np.array([v[0] for v in sampled]);damage=np.array([v[1] for v in sampled])
        check=reference_sample(center)
        if abs(check[0][1])>1e-9 or abs(check[2][1,0])>1e-9:raise MeasurementError('Claimed horizontal symmetry is not present.')
        for point,value,alpha in zip(points,displacement,damage):patch_samples.append([station,float(times[k]),*point,*value,alpha])
        fits=[];primary=None
        for degree in [1,2]:
            for threshold in [.025,.05,.1]:
                for window in windows:
                    try:
                        fit=fit_patches(points,displacement,damage,center,[0.,1.],[0.,1.],window,a.tangent_half_width,degree,threshold)
                        fits.append(fit)
                        if degree==2 and threshold==.05 and window==plan['primary_window']:primary=fit
                    except MeasurementError as error:
                        fits.append(dict(degree=degree,damage_threshold=threshold,normal_window=window,error=str(error)))
        openings=[fit['opening'] for fit in fits if 'opening' in fit]
        row=dict(reference_station=station,time=float(times[k]),fit_candidates=fits,
                 candidate_opening_range=[min(openings),max(openings)] if openings else None,
                 physical_side_identification_accepted=False,advancing_tip_matched=False)
        if station in tip_sections:row['own_tip_distance']=tip_sections[station]
        if primary is not None:
            origin=center+(np.array(primary['sides']['plus']['trace'])+np.array(primary['sides']['minus']['trace']))/2
            row['primary_candidate']=primary;row['current_section_origin']=origin.tolist()
            if primary['opening']>0:
                try:row['candidate_opening_current_geometry']=mesh_section(current,origin,[0.,1.],[-primary['opening']/2,primary['opening']/2])
                except MeasurementError as error:row['candidate_opening_current_geometry_error']=str(error)
            geometry=mesh_section(current,origin,[0.,1.],[-a.sample_extent,a.sample_extent])
            row['sampling_section_geometry']=geometry;row['sampling_extent_is_measured_opening']=False
            cache={}
            def state(cell,s):
                key=(cell,float(s))
                if key not in cache:
                    z=inverse_map(current[cell],origin+[0.,s])
                    if z is None:raise MeasurementError('Current opening-section inverse map failed.')
                    cache[key]=interpolate(cell,z)
                return cache[key]
            def density(cell,s):
                value,alpha,F,point=state(cell,s)
                _,B=background(primary,point,'plus' if point[1]>=a.center_y else 'minus')
                return excess_normal_gradient(F,B,[0.,1.])
            try:
                strain=cumulative_localization(geometry['chords'],density)
                row['excess_normal_strain_localization']=strain
                row['signed_excess_integral_minus_candidate_opening']=strain['signed_integral']-primary['opening']
            except (MeasurementError,RuntimeError,Warning) as error:
                row['excess_normal_strain_localization_error']=str(error)
            row['damage_band_widths']=damage_widths(geometry,lambda cell,s:state(cell,s)[1])
        else:
            origin=center+check[0]
            row['current_section_origin']=origin.tolist()
            row['section_origin_definition']='deformed reference centerline; no aperture sides identified'
            try:geometry=mesh_section(current,origin,[0.,1.],[-a.sample_extent,a.sample_extent])
            except MeasurementError as error:
                row['damage_band_widths_error']=str(error);records.append(row);continue
            row['sampling_section_geometry']=geometry;row['sampling_extent_is_measured_opening']=False
            def damage_at(cell,s):
                z=inverse_map(current[cell],origin+[0.,s])
                if z is None:raise MeasurementError('Current damage-section inverse map failed.')
                return interpolate(cell,z)[1]
            row['damage_band_widths']=damage_widths(geometry,damage_at)
        records.append(row)
    samples_path=Path('build/reference-model')/(a.name+'-patch-samples.csv');assert not samples_path.exists()
    with samples_path.open('w') as f:
        writer=csv.writer(f);writer.writerow(['reference_station','time','reference_x','reference_y','ux','uy','damage']);writer.writerows(patch_samples)
    paths=[Path(__file__),run_path,exodus,samples_path,Path(__file__).with_name('transverse_mesh.py'),Path(__file__).parent/'wilson_landis/opening_side_patch.py',Path(__file__).parent/'wilson_landis/opening_geometry.py',Path(__file__).parent/'wilson_landis/section_profiles.py',Path(__file__).parent/'wilson_landis/circular_mesh.py']
    if tip_path is not None:paths.append(tip_path)
    output.write_text(json.dumps(dict(scope=__doc__,case=a.case,records=records,straight_horizontal_symmetry_explicit=True,
        sampling_plan=plan,unavailable_own_tip_sections=unavailable_tip_sections,own_tip_threshold=a.tip_threshold if tip_path else None,execution_stage=params.get('stage','coupled_loading'),static_preparation_measurement=params.get('stage')=='mechanical_preparation',
        physical_viscosity_opening_range_established=False,opening_resolution_item9='outstanding',
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(output)
    for row in records:print(row['reference_station'],row['candidate_opening_range'],row.get('excess_normal_strain_localization_error'))


if __name__=='__main__':
    import conditioned_opening_geometry as geometry
    evidence=Path('validation/evidence/reference-model')
    qualification=evidence/'centered-reference-opening-map-controls-r1.json'
    check=json.loads(qualification.read_text());assert check['passed']
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p,h in check['bindings'].items():assert sha(p)==h,p
    inverse_map=geometry.inverse_map;mesh_section=geometry.mesh_section
    main()
    name=sys.argv[sys.argv.index('--name')+1];out=evidence/(name+'.json')
    result=json.loads(out.read_text())
    result.update(reference_position_evaluation='cell-centered equivalent interpolation; unchanged mapping tolerance',
                  centered_reference_qualification=str(qualification))
    result['bindings'].update({str(p):sha(p) for p in [qualification,Path(geometry.__file__)]})
    out.write_text(json.dumps(result,indent=2)+'\n')
