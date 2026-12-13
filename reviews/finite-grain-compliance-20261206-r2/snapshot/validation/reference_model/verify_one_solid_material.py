"""Fresh compiled one-solid finite material probes and retired-input rejection."""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess
import numpy as np
from generate_one_solid_probe import one_solid_probe,reference_data

p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--app',default='moose_app/four_phase_fracture-opt');a=p.parse_args()
runtime=Path('.agent-runtime/reference-model')/a.name;output=Path('build/reference-model')/a.name
receipt=Path('validation/evidence/reference-model')/(a.name+'.json')
assert not runtime.exists() and not output.exists() and not receipt.exists()
runtime.mkdir(parents=True);output.mkdir(parents=True)
app=Path(a.app).resolve();lib=app.parent/'lib/libfour_phase_fracture-opt.so.0'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
libsha=sha(lib);env=dict(os.environ,LD_PRELOAD=str(lib))
cases=[('mixed',{}),('compression',{'F':np.diag([.95,.98,1.])}),('intact',{'d':0.}),
       ('repeated_stretches',{'F':np.diag([1.04,1.04,1.]),'d':.65}),
       ('full_damage',{'d':1.,'F':np.diag([1.1,1.03,1.])}),
       ('nonuniform',{'q':[.12,-.08,0.],'pw_gradient':[.1,.02,0.],'saturation_gradient':[.05,-.03,0.]}),
       ('three_dimensional',{'F':[[1.08,.04,-.02],[-.02,.98,.03],[.01,-.02,1.04]],'q':[.08,-.04,.03]}),
       ('suction',{'F':np.eye(3),'pw':-.3})]
angle=.6;cases.append(('rotation',{'F':[[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]]}))
water=reference_data();water.fluid_bulk=np.array([4.,0.]);water.capillary_offset=water.capillary_curvature=0.
cases.append(('single_water',{'data':water,'saturation':0.}))
records=[];paths=[]
for name,options in cases:
 deck=runtime/(name+'.i');expected=one_solid_probe(deck,**options);base=output/name
 with (runtime/(name+'.log')).open('w') as log:
  subprocess.run([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
 row=list(csv.DictReader(base.with_suffix('.csv').open()))[-1]
 errors={k:abs(float(row[k])-v)/max(1.,abs(v)) for k,v in expected.items()}
 assert max(errors.values())<2e-6,(name,sorted(errors.items(),key=lambda kv:-kv[1])[:5])
 records.append(dict(case=name,maximum_scaled_defect=max(errors.values()),component_defects=errors));paths.extend([deck,base.with_suffix('.csv')])
 print(name,max(errors.values()),flush=True)
# A former multi-solid material deck must fail explicitly rather than silently
# consuming one value or ignoring an old physical constituent.
text=(runtime/'mixed.i').read_text();bad=runtime/'retired-two-solid-input.i'
bad.write_text(text.replace("    G = '3'","    G = '3 0'"))
with (runtime/'retired-two-solid-input.log').open('w') as log:
 result=subprocess.run([str(app),'--n-threads=1','-i',str(bad),'Outputs/file_base='+str(output/'rejected')],env=env,stdout=log,stderr=subprocess.STDOUT)
assert result.returncode!=0 and 'Supply exactly one solid value' in (runtime/'retired-two-solid-input.log').read_text()
assert sha(lib)==libsha
paths += [bad,Path(__file__),Path(__file__).with_name('generate_one_solid_probe.py'),Path(__file__).with_name('generate_material_probe.py'),Path(__file__).with_name('model.py'),app,lib,app.parent/'src/materials/ADReferenceDamageEnergy.C',app.parent/'include/materials/ADReferenceDamageEnergy.h']
receipt.write_text(json.dumps(dict(passed=True,scope=__doc__,cases=records,retired_two_solid_input_rejected=True,
     coupled_transport_or_propagation_verified=False,library_sha256=libsha,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
print(receipt)
