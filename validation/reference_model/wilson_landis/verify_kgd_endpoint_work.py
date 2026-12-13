"""Endpoint weak work and signed material BE remainder for single-water KGD.

The scalar pressure-potential envelope derivative is independent of the
compiled residual. The finite-step energy remainder is measured; it is not
an energy-stability theorem. Traces: active-constituent-piola,
active-constituent-damage-force and ct-total-energy.
"""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from netCDF4 import Dataset,chartostring
from circular_fixed_crack import sha
from model import Data
from circular_mesh import shape
from integration_rule import rule
from batched_pressure_potential import evaluate
from pressure_potential_direction import directional

p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--mass-power',required=True);p.add_argument('--name',required=True);a=p.parse_args()
E=Path('validation/evidence/reference-model');runfile=E/(a.case+'.json');run=json.loads(runfile.read_text());params=run['parameters']
assert run['exit_code']==0 and params['water_bulk']==0
massfile=E/(a.mass_power+'.json');mass=json.loads(massfile.read_text());assert mass['case']==a.case and 'power_diagnostic' in mass
base=Path('build/reference-model/wilson-landis')/a.case;assert sha(base.with_suffix('.e'))==mass['exodus_sha256'] and sha(runfile)==mass['execution_receipt_sha256']
out=E/(a.name+'.json');assert not out.exists()
data=Data(G=np.array([params['G'],0.]),K=np.array([params['K'],0.]),Ks=np.array([params['K_s'],1.]),phi0=np.array([params['reference_solid_fraction'],0.]),rho0=np.ones(4),fluid_bulk=np.zeros(2),Gc=np.array([params['Gc']/params['reference_solid_fraction'],0.]),ell=np.full(2,params['ell_s']),shape=np.full(2,1.01),capillary_offset=0,capillary_curvature=0)
with Dataset(base.with_suffix('.e')) as mesh:
 names=list(chartostring(mesh['name_nod_var'][:]));en=list(chartostring(mesh['name_elem_var'][:]))
 conn=np.asarray(mesh['connect1'][:])-1;points=np.array([mesh['coordx'][:],mesh['coordy'][:]]).T
 times=np.asarray(mesh['time_whole'][:]);nod={n:np.asarray(mesh[f'vals_nod_var{names.index(n)+1}'][:]) for n in ['ux','uy','d','pw']}
 cell=np.asarray(mesh[f'vals_elem_var{en.index("pressure_cell")+1}eb1'][:])
q,w=rule(params.get('quadrature_order','FIFTH'),params.get('quadrature_type','GAUSS'))
dN=[];P=[];dP=[];qw=[]
for i,x in enumerate(q):
 for j,y in enumerate(q):
  dN.append(shape(x,y)[1]);qw.append(w[i]*w[j]);P.append(np.array([(1-x)*(1-y),(1+x)*(1-y),(1+x)*(1+y),(1-x)*(1+y)])/4)
  dP.append(np.array([[-(1-y),-(1-x)],[1-y,-(1+x)],[1+y,1+x],[-(1+y),1-x]])/4)
dN=np.array(dN);P=np.array(P);dP=np.array(dP)
jac=np.einsum('eni,qnj->eqij',points[conn],dN);inv=np.linalg.inv(jac)
Gq=np.einsum('qnj,eqjk->eqnk',dN,inv);Gp=np.einsum('qnj,eqjk->eqnk',dP,inv)
weights=np.linalg.det(jac)*np.asarray(qw)[None,:];assert np.all(weights>0)
def state(k):
 u=np.stack([nod['ux'][k],nod['uy'][k]],axis=-1)
 F=np.broadcast_to(np.eye(3),weights.shape+(3,3)).copy();F[...,:2,:2]+=np.einsum('eni,eqnj->eqij',u[conn],Gq)
 d=np.einsum('qn,en->eq',P,nod['d'][k,conn[:,:4]])
 grad=np.zeros(weights.shape+(3,));grad[...,:2]=np.einsum('en,eqnk->eqk',nod['d'][k,conn[:,:4]],Gp)
 pressure=np.einsum('qn,en->eq',P,nod['pw'][k,conn[:,:4]])+cell[k,:,None]
 return F,d,grad,pressure,evaluate(F,d,grad,pressure,data)
old=state(0);records=[];history=mass['power_diagnostic']['history'];assert len(history)==len(times)-1
vertices=np.unique(conn[:,:4]);new_upper=[]
for k,t in enumerate(times[1:],1):
 current=state(k);F,d,grad,pressure,material=current;Fo,do,go,po,mo=old;dt=t-times[k-1]
 slope=directional(F,d,grad,pressure,data,F-Fo,d-do,grad-go)
 Hpower=float(np.sum(weights*slope))/dt
 pressure_storage=float(np.sum(weights*pressure*(material['water_volume']-mo['water_volume'])))/dt
 energy_rate=float(np.sum(weights*(material['energy']-mo['energy'])))/dt
 h=history[k-1];assert abs(h['time']-t)<1e-12
 supplied=h['source_chemical_power'];diss=h['physical_dissipation'];penalty=h['numerical_pressure_work']
 weak=supplied-diss-penalty-Hpower-pressure_storage
 remainder=Hpower+pressure_storage-energy_rate
 scale=max(abs(supplied),abs(diss),abs(penalty),abs(Hpower+pressure_storage),1e-20)
 added=int(np.count_nonzero((nod['d'][k,vertices]>=1-1e-12)&(nod['d'][k-1,vertices]<1-1e-10)))
 new_upper.append(added)
 records.append(dict(time=float(t),passed=bool(abs(weak)/scale<2e-6),relative_weak_work_defect=abs(weak)/scale,absolute_weak_work_defect=weak,pressure_potential_direction_power=Hpower,endpoint_pressure_storage_work=pressure_storage,stored_energy_rate=energy_rate,signed_material_BE_remainder_rate=remainder,source_power=supplied,physical_dissipation=diss,numerical_pressure_work=penalty,energy_defect_after_material_remainder=supplied-diss-penalty-energy_rate-remainder,new_upper_bound_vertices=added))
 old=current
paths=[Path(__file__),runfile,massfile,base.with_suffix('.e'),Path(__file__).with_name('pressure_potential_direction.py'),Path(__file__).with_name('batched_pressure_potential.py'),Path(__file__).parents[1]/'model.py']
out.write_text(json.dumps(dict(scope=__doc__,passed=all(r['passed'] for r in records),case=a.case,relative_work_gate=2e-6,records=records,upper_bound_constraint_work_not_corrected=any(new_upper),propagation_or_energy_stability_established=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
print(out,[(r['time'],r['relative_weak_work_defect']) for r in records],flush=True)
assert all(r['passed'] for r in records), 'Preserve failed endpoint-work evidence; do not relax the gate'
