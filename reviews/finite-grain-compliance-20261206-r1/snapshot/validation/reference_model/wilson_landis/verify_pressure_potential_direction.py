"""Check analytic pressure-potential directions against scalar Brent equilibria."""
from pathlib import Path
import argparse,json
import numpy as np
from circular_fixed_crack import sha
from model import evaluate
from pressure_case_data import constitutive_data
from pressure_potential_direction import directional

p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True)
a=p.parse_args();out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
rng=np.random.default_rng(85610);F=np.eye(3)+rng.normal(size=(32,3,3))*.015
F[:4]=[np.eye(3),np.eye(3)*.98,np.eye(3)*1.02,np.diag([.98,1.03,1.])]
d=rng.uniform(.05,.95,32);d[:4]=[0.,.4,.4,1.]
grad=rng.normal(size=(32,3))*.15;pressure=rng.uniform(-.0003,.0003,32)
dF=rng.normal(size=(32,3,3))*.002;dd=rng.normal(size=32)*.005;dd[[0,3]]=0.
dgrad=rng.normal(size=(32,3))*.01
records=[]
for eta in [1.,.5,.25]:
 data=constitutive_data(dict(parameters=dict(opening_scale=eta)))
 value=directional(F,d,grad,pressure,data,dF,dd,dgrad)
 errors=[]
 for i in range(32):
  def potential(t):
   return evaluate(F[i]+t*dF[i],d[i]+t*dd[i],grad[i]+t*dgrad[i],pressure[i],0.,data)['potential']
  steps=[]
  for h in [.01,.005,.0025]:
   fd=(-potential(2*h)+8*potential(h)-8*potential(-h)+potential(-2*h))/(12*h)
   steps.append(dict(step=h,value=fd,relative_error=abs(fd-value[i])/max(abs(value[i]),1e-8)))
  extrapolated=2*steps[-1]['value']-steps[-2]['value']
  extrapolated_error=abs(extrapolated-value[i])/max(abs(value[i]),1e-8)
  if i==3:
   # A principal logarithmic strain is exactly zero and its directional rate
   # crosses the tension/compression split. The first derivative exists, but
   # the central stencil has an O(h) term from unequal one-sided curvatures.
   ratio=steps[-1]['relative_error']/steps[-2]['relative_error']
   assert .49<ratio<.51,(eta,i,steps)
   assert extrapolated_error<2e-6,(eta,i,extrapolated_error)
  else:
   assert max(v['relative_error'] for v in steps)<2e-6,(eta,i,value[i],steps)
  errors.append(dict(state=i,analytic=float(value[i]),scalar_differences=steps,
                     split_crossing=(i==3),extrapolated_error=extrapolated_error))
 records.append(dict(eta=eta,states=errors,maximum_relative_error=max(x['relative_error'] for r in errors for x in r['scalar_differences'])))
paths=[Path(__file__),Path(__file__).with_name('pressure_potential_direction.py'),Path(__file__).with_name('batched_pressure_potential.py'),Path(__file__).with_name('pressure_case_data.py'),Path(__file__).parents[1]/'model.py']
out.write_text(json.dumps(dict(passed=True,scope=__doc__,records=records,production_material_changed=False,complete_work_audit_established=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
print(out,[r['maximum_relative_error'] for r in records])
