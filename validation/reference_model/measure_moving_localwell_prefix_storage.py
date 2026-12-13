"""Measure storage in the qualified moving-boundary water counterfactual.

Separate domain-volume change, mineral compression and water compression.
The linear uniform-pressure estimate holds the initial deformation and damage
fixed. It is a storage diagnostic, not a new coupled solution or a causal
verification of fracture arrest.
"""
from pathlib import Path
from accepted_history_snapshot import require_closed_history_data
from closed_history_input import input_deck
import json,os,sys
import numpy as np
from netCDF4 import Dataset,chartostring
from model import Data
from damaged_grain_field_reference import mineral
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from circular_kgd_fields import basis
from verify_kgd_bracket_prefix import checked,sha
from verify_intrinsic_pressure_input import read_parts

def main():
 E=Path('validation/evidence/reference-model');case='localwell-n48-moving-boundary-water-through0p1-r1'
 output=E/'localwell-n48-moving-boundary-water-through0p1-r1-storage-r1.json';assert not output.exists()
 receipt=E/(case+'.json');run=checked(receipt);qualification=E/'localwell-n48-moving-boundary-water-through0p1-r1-audits-r1.json';audit=checked(qualification)
 assert require_closed_history_data(run) and run['all_ranks_library_verified'] and audit['passed'] and audit['case']==case
 os.sched_setaffinity(0,{14});os.nice(10)
 params=run['parameters'];m=params['material'];beta=params['beta_s'];assert beta==1/m['K_s']
 assert not params['matched'] and m['capillary_offset']==m['capillary_curvature']==0
 assert all(float(r['gas_fraction'])==0 for r in run['history'])
 data=Data(G=np.array([m['G'],0.]),K=np.array([m['K'],0.]),Ks=np.array([m['K_s'],1.]),phi0=np.array([m['reference_solid_fraction'],0.]),
  rho0=np.array([m['reference_density'][0],1.,*m['reference_density'][1:]]),fluid_bulk=np.array([m['gas_bulk'],m['water_bulk']]),
  Gc=np.array([m['toughness'],0.]),ell=np.array([m['length'],1.]),shape=np.array([m['degradation_shape'],1.01]),capillary_offset=0.,capillary_curvature=0.)
 field_path=Path('build/reference-model')/(case+'.e');before=sha(field_path);assert run['bindings'][str(field_path)]==before
 with Dataset(field_path) as f:
  conn=np.asarray(f['connect1'][:],int)-1;assert conn.shape[1]==9
  points=np.column_stack([np.asarray(f['coordx'][:]),np.asarray(f['coordy'][:])]);times=np.asarray(f['time_whole'][:]);names=list(chartostring(f['name_nod_var'][:]));enames=list(chartostring(f['name_elem_var'][:]))
  nod={n:np.asarray(f['vals_nod_var'+str(names.index(n)+1)][:])[:,conn] for n in ['ux','uy','d','pw']}
  pc=np.asarray(f['vals_elem_var'+str(enames.index('pressure_cell')+1)+'eb1'][:])
 assert len(times)==len(run['history']);np.testing.assert_allclose(times,[float(r['time']) for r in run['history']],rtol=0,atol=1e-12)
 boundary=np.any((abs(points)<1e-12)|(abs(points-6)<1e-12),axis=1)
 # Retain the actual moving exterior displacement; only three components are pinned.
 deck=input_deck(run);parts=read_parts(deck.read_text())
 boundary_values={}
 with Dataset(field_path) as f:
  for n in ['ux','uy']:
   bc=parts['BCs'][n];assert bc['type']=='DirichletBC' and float(bc['value'])==0
   assert bc['boundary']==("'pin_origin'" if n=='ux' else "'pin_origin pin_rotation'")
   boundary_values[n]=float(np.max(abs(np.asarray(f['vals_nod_var'+str(names.index(n)+1)][:])[:,boundary])))
 X=points[conn];U=np.stack([nod['ux'],nod['uy']],axis=-1);D=nod['d'][:,:,:4]
 totals={k:np.zeros(len(times)) for k in ['domain_volume','solid_volume','pore_volume','water_compression_volume','reference_pressure_integral']};storage=0.;reference_area=0.;maximum_initial_pressure=0.
 q,w=np.polynomial.legendre.leggauss({'FIFTH':3,'SEVENTH':4,'NINTH':5}[params['quadrature_order']])
 for i,xi in enumerate(q):
  for j,eta in enumerate(q):
   N,G,P,B=[v[0] for v in basis(xi,eta)];jac=np.einsum('eni,nj->eij',X,G);det=np.linalg.det(jac);assert det.min()>0
   inverse=np.linalg.inv(jac);Gx=G@inverse;Bx=B@inverse
   F=np.broadcast_to(np.eye(3),(len(times),len(conn),3,3)).copy();F[:,:,:2,:2]+=np.einsum('teni,enj->teij',U,Gx)
   d=D@P;gradient=np.zeros((len(times),len(conn),3));gradient[:,:,:2]=np.einsum('ten,enj->tej',D,Bx)
   pressure=nod['pw'][:,:,:4]@P+pc;maximum_initial_pressure=max(maximum_initial_pressure,float(abs(pressure[0]).max()))
   state=mineral(F,d,gradient,pressure,data,beta);solid=data.phi0[0]*state['r'];pore=state['J']-solid;assert pore.min()>0
   dv=det*w[i]*w[j];reference_area+=float(dv.sum())
   for key,value in [('domain_volume',state['J']),('solid_volume',solid),('pore_volume',pore),('water_compression_volume',pore*pressure/m['water_bulk']),('reference_pressure_integral',pressure)]:totals[key]+=value@dv
   pore_derivative=data.phi0[0]*state['C'][0]*state['r'][0]/state['tangent'][0]
   storage+=float((pore_derivative+pore[0]/m['water_bulk'])@dv)
 assert maximum_initial_pressure==0 and storage>0 and sha(field_path)==before
 rho=m['reference_density'][2];native=np.array([float(r['mass_w'])/rho for r in run['history']]);reconstructed=totals['pore_volume']+totals['water_compression_volume']
 gate=256*np.finfo(float).eps*max(abs(native));mass_error=float(abs(native-reconstructed).max());assert mass_error<gate
 scales=params['unit_scales_SI'];area_scale=scales['length']**2;records=[]
 for k,t in enumerate(times):
  change=native[k]-native[0];domain=totals['domain_volume'][k]-totals['domain_volume'][0];mineral_gain=totals['solid_volume'][0]-totals['solid_volume'][k];liquid=totals['water_compression_volume'][k]-totals['water_compression_volume'][0]
  mean=totals['reference_pressure_integral'][k]/reference_area;estimate=change/storage
  row=dict(time_s=float(t*scales['time']),reference_water_volume_increase_m2=float(change*area_scale),domain_volume_increase_m2=float(domain*area_scale),mineral_compression_pore_volume_gain_m2=float(mineral_gain*area_scale),water_compression_storage_m2=float(liquid*area_scale),partition_closure_error_m2=float((domain+mineral_gain+liquid-change)*area_scale),mean_pressure_Pa=float(mean*scales['pressure']),initial_fixed_state_uniform_pressure_estimate_Pa=float(estimate*scales['pressure']))
  if change>10*gate:
   row.update(domain_volume_fraction=float(domain/change),mineral_compression_fraction=float(mineral_gain/change),water_compression_fraction=float(liquid/change),relative_uniform_pressure_estimate_difference=float(abs(estimate-mean)/max(abs(mean),1e-300)))
  records.append(row)
 paths=[Path(__file__),Path('validation/reference_model/closed_history_input.py'),receipt,qualification,field_path,Path('validation/reference_model/damaged_grain_field_reference.py'),Path('validation/reference_model/model.py'),Path('validation/reference_model/wilson_landis/circular_kgd_fields.py')]
 output.write_text(json.dumps(dict(measurement_completed=True,scope=__doc__,case=case,\
  full_source_run_completion_verified=False,accepted_history_snapshot=True,traction_free_pins_verified=True,maximum_saved_boundary_displacement_nd=boundary_values,records=records,
  maximum_native_mass_reconstruction_error=mass_error,CSV_and_float_arithmetic_gate=gate,
  initial_fixed_state_uniform_pressure_tangent=storage,unit_scales_SI=scales,
  fracture_arrest_cause_proved=False,free_boundary_counterfactual_solved=True,physical_opening_resolution_verified=False,
  bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(output,flush=True);print(records[-1],flush=True)
if __name__=='__main__':main()
