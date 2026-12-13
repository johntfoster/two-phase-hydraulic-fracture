"""Compare all saved coupled compression-box fields with a homogeneous reference."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from scipy.optimize import root
from netCDF4 import Dataset,chartostring
from model import evaluate
from generate_one_solid_probe import reference_data

p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('cases',nargs='+');a=p.parse_args()
E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
data=reference_data();F0=np.diag([.99,.98,1.]);target=evaluate(F0,.35,np.zeros(3),.3,.25,data)['masses']
paths=[Path(__file__),Path(__file__).with_name('model.py'),Path(__file__).with_name('generate_one_solid_probe.py')];records=[]
for case in a.cases:
 source=E/(case+'.json');meta=json.loads(source.read_text());base=Path('build/reference-model')/case
 with Dataset(base.with_suffix('.e')) as mesh:
  names=list(chartostring(mesh['name_nod_var'][:]));en=list(chartostring(mesh['name_elem_var'][:]))
  conn=np.asarray(mesh['connect1'][:])-1;x=np.asarray(mesh['coordx'][:]);y=np.asarray(mesh['coordy'][:]);times=np.asarray(mesh['time_whole'][:])
  nod={n:np.asarray(mesh[f'vals_nod_var{names.index(n)+1}'][:]) for n in ['ux','uy','pw','sg','qgx','qgy','qwx','qwy']}
  cell={n:np.asarray(mesh[f'vals_elem_var{en.index(n)+1}eb1'][:]) for n in ['pressure_cell','saturation_cell']}
  if meta['skeleton_velocity']=='independent':
   nod.update({n:np.asarray(mesh[f'vals_nod_var{names.index(n)+1}'][:]) for n in ['vsx','vsy']})
 errors=dict(displacement=0.,pressure=0.,saturation=0.,fluid_velocity_or_relative_flux=0.,solid_velocity=0.)
 guess=np.array([.3,.25])
 for k,t in enumerate(times):
  F=F0.copy();F[0,0]-=.01*t
  sol=root(lambda z:evaluate(F,.35,np.zeros(3),*z,data)['masses']-target,guess,tol=1e-11)
  assert sol.success or max(abs(sol.fun))<1e-11;guess=sol.x
  errors['displacement']=max(errors['displacement'],float(np.max(abs(nod['ux'][k]-(-.01-.01*t)*x))),float(np.max(abs(nod['uy'][k]+.02*y))))
  errors['pressure']=max(errors['pressure'],float(np.max(abs(nod['pw'][k,conn]+cell['pressure_cell'][k,:,None]-sol.x[0]))))
  errors['saturation']=max(errors['saturation'],float(np.max(abs(nod['sg'][k,conn]+cell['saturation_cell'][k,:,None]-sol.x[1]))))
  for phase in ['g','w']:
   vx=np.zeros_like(x) if meta['fluid_primary']=='relative_volume_flux' else -.01*x
   errors['fluid_velocity_or_relative_flux']=max(errors['fluid_velocity_or_relative_flux'],float(np.max(abs(nod['q'+phase+'x'][k]-vx))),float(np.max(abs(nod['q'+phase+'y'][k]))))
  if 'vsx' in nod:errors['solid_velocity']=max(errors['solid_velocity'],float(np.max(abs(nod['vsx'][k]+.01*x))),float(np.max(abs(nod['vsy'][k]))))
 assert errors['pressure']<1e-8 and errors['saturation']<1e-8 and max(errors[z] for z in ['displacement','fluid_velocity_or_relative_flux','solid_velocity'])<1e-10,errors
 records.append(dict(case=case,states=len(times),maximum_field_errors=errors))
 paths += [source,base.with_suffix('.e'),base.with_suffix('.csv')]
out.write_text(json.dumps(dict(passed=True,scope=__doc__,cases=records,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(records)
