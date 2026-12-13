"""Measure paired limits beside the centre section that coincides with a mesh face.

Use the existing opening/localization reader at fixed reference stations.
These are stationary, unloaded preparations, not propagating-flow states.
Keep every opening-fit candidate and failure; damage widths never define an
aperture. No physical wall or eight-element flow resolution is certified.
"""
from pathlib import Path
import json,os,sys,time
import numpy as np
from netCDF4 import Dataset,chartostring
from deformed_normal_opening import OpeningField,sampling_plan
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked,sha
from opening_geometry import MeasurementError

def main():
 E=Path('validation/evidence/reference-model');output=E/'localwell-qualified-preparations-central-limits-r1.json';assert not output.exists()
 runtime=Path('.agent-runtime/localwell-qualified-preparations-central-limits-r1');runtime.mkdir(exist_ok=False)
 os.sched_setaffinity(0,{15});os.nice(10)
 controls=[E/(n+'.json') for n in ['deformed-normal-opening-controls-r4','conditioned-current-opening-map-inverse-r1','centered-reference-opening-map-controls-r1']]
 for p in controls:assert checked(p)['passed']
 paths=[Path(__file__),Path('validation/reference_model/deformed_normal_opening.py'),Path('validation/reference_model/conditioned_opening_geometry.py'),Path('validation/reference_model/measure_centered_gradient_opening.py'),Path('validation/reference_model/wilson_landis/opening_side_patch.py'),Path('validation/reference_model/wilson_landis/opening_geometry.py'),Path('validation/reference_model/wilson_landis/section_profiles.py'),*controls]
 rows=[];sources=[];baseline=None
 for level in [14,106]:
  prefix='localwell-normal-level'+str(level)+'-preparation-r1';case=prefix+'-prepare';receipt=E/(case+'.json');run=checked(receipt)
  assert run['exit_code']==0 and run['all_ranks_library_verified'] and run['parameters']['stage']=='mechanical_preparation'
  assert run['parameters']['material_interface']=='one_solid_s_g_w' and not run['parameters']['matched']
  assert run['parameters']['beta_s']==1/run['parameters']['material']['K_s']
  for suffix in ['-equilibrium-r1','-domain-r1']:
   path=E/(prefix+suffix+'.json');check=checked(path);assert check['passed'] and check['case']==case;paths.append(path)
  if baseline is None:baseline=run
  assert run['parameters']['material']==baseline['parameters']['material'] and run['library_sha256']==baseline['library_sha256']
  scales=run['parameters']['unit_scales_SI'];scale=scales['length'];plan=sampling_plan(run['parameters']['material']['length'])
  field_path=Path('build/reference-model')/(case+'.e');before=sha(field_path);assert run['bindings'][str(field_path)]==before
  with Dataset(field_path) as f:
   assert f['connect1'].elem_type=='QUAD9';conn=np.asarray(f['connect1'][:],int)-1
   points=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])]);names=list(chartostring(f['name_nod_var'][:]));time_final=float(f['time_whole'][-1])
   nod={n:np.asarray(f['vals_nod_var'+str(names.index(n)+1)][-1])[conn] for n in ['ux','uy','d']}
  field=OpeningField(points[conn],np.stack([nod['ux'],nod['uy']],axis=-1),nod['d'])
  sources.append(dict(level=level,case=case,elements=len(conn),saved_time=time_final,static_preparation=True,unit_scales_SI=scales))
  for station in [2.999,3.001,2.9995,3.0005]:
   try:
    full=field.measure(station,3.,plan,localization=False)
    summary=dict(level=level,case=case,reference_station_nd=station,reference_station_m=station*scale,
      distance_from_geometric_seed_endpoint_m=(4.-station)*scale,current_normal=full['current_normal'],
      geometric_seed_endpoint_is_not_an_advancing_tip=True,
      side_fit_candidate_range_m=None if full['candidate_opening_range'] is None else [v*scale for v in full['candidate_opening_range']],
      physical_sides_accepted=False)
    primary=full.get('primary_candidate');geometry=full.get('candidate_opening_current_geometry');strain=full.get('excess_normal_strain_localization')
    if primary:summary['primary_candidate_opening_m']=primary['opening']*scale
    if geometry:
     summary.update(effective_current_elements=geometry['effective_current_elements'],intersecting_cells=geometry['intersecting_cells'],
       full_current_normal_spacing_m={k:geometry['current_spacing_'+k]*scale for k in ['minimum','median','maximum']})
     identifiers=sorted({v['cell'] for v in geometry['chords']});heights=field.layout['heights'][identifiers]*scale
     summary['reference_cell_heights_in_candidate_m']=dict(minimum=float(heights.min()),maximum=float(heights.max()))
    summary['damage_band_width_m']=[dict(threshold=v['damage_threshold'],width=None if v['current_width'] is None else v['current_width']*scale,ambiguous=v['ambiguous']) for v in full['damage_band_widths']]
    if strain:
     span=strain['span_5_95'];summary['positive_excess_normal_strain_90percent_span_m']=None if span is None else (span[1]-span[0])*scale
     summary['excess_normal_strain_cells_carrying_90percent']=len(strain['cells_carrying_90_percent'])
    row=dict(summary=summary,measurement=full)
   except (MeasurementError,RuntimeError) as error:row=dict(summary=dict(level=level,case=case,reference_station_nd=station,error=str(error)))
   rows.append(row);(runtime/'progress.json').write_text(json.dumps(rows,indent=2)+'\n');print(row['summary'],flush=True)
  assert sha(field_path)==before;paths.extend([receipt,field_path])
 comparisons=[]
 for station in [2.999,3.001,2.9995,3.0005]:
  selected=[r['summary'] for r in rows if r['summary']['reference_station_nd']==station]
  assert len(selected)==2
  coarse,fine=selected
  comparison=dict(reference_station_nd=station,levels=[14,106],matched_static_problem=True,flow_or_propagation_comparison=False)
  for key in ['primary_candidate_opening_m','effective_current_elements','positive_excess_normal_strain_90percent_span_m']:
   if coarse.get(key) is not None and fine.get(key) is not None and coarse[key]!=0:comparison[key+'_fine_over_coarse']=fine[key]/coarse[key]
  comparisons.append(comparison)
 central=[]
 for level in [14,106]:
  group={r['summary']['reference_station_nd']:r['summary'] for r in rows if r['summary']['level']==level}
  row=dict(level=level,reference_center_nd=3.,physical_sides_accepted=False)
  if all('primary_candidate_opening_m' in r and 'effective_current_elements' in r for r in group.values()):
   openings=[[group[x]['primary_candidate_opening_m'] for x in pair] for pair in [(2.999,3.001),(2.9995,3.0005)]]
   means=[sum(pair)/2 for pair in openings];denominator=abs(means[1])
   left_right=[abs(pair[1]-pair[0])/max(abs(sum(pair)/2),1e-300) for pair in openings]
   change=abs(means[1]-means[0])/max(denominator,1e-300)
   row.update(available=True,offsets_m=[1e-6,5e-7],paired_mean_candidate_openings_m=means,
     relative_left_right_differences=left_right,relative_mean_change_on_offset_halving=change,
     sampling_consistency_gate=1e-4,central_candidate_sampling_consistent=change<1e-4 and max(left_right)<1e-4)
  else:row['available']=False
  central.append(row)
 result=dict(scope=__doc__,measurement_completed=True,source_qualifications_passed=True,sources=sources,records=rows,comparisons=comparisons,central_limits=central,
  current_normal_from_actual_Q2_map=True,damage_band_width_separate=True,physical_sides_accepted=False,
  physical_viscosity_opening_range_established=False,approximately_eight_against_finer_verified=False,
  resolved_propagation_verified=False,bindings={str(p):sha(p) for p in paths})
 output.write_text(json.dumps(result,indent=2)+'\n');print(output,flush=True)
if __name__=='__main__':main()
