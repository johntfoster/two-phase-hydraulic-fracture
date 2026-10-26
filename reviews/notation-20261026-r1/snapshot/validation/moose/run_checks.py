#!/usr/bin/env python3
"""Run compiled homogeneous/MMS/Jacobian paths and compare independent evidence."""
from pathlib import Path
import csv,json,subprocess,sys,math,re,hashlib,concurrent.futures,shutil
import numpy as np
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'.agent-runtime/implementation-readiness'
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'validation'))
import homogeneous_reference as href
APP=ROOT/'moose_app/four_phase_fracture-opt'
def run(tag,deck,extra):
 cmd=[shutil.which('conda') or str(Path.home()/'miniconda3/bin/conda'),'run','--no-capture-output','-n','moose',str(APP),'-i',str(ROOT/'validation/moose'/deck),f'Outputs/file_base={OUT/tag}',*extra]
 with (OUT/(tag+'.log')).open('w') as log:r=subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
 if r.returncode:raise RuntimeError(f'{tag} failed; inspect log')
 return dict(tag=tag,command=cmd,exit_code=r.returncode,log_sha256=hashlib.sha256((OUT/(tag+'.log')).read_bytes()).hexdigest())
def final(tag):return {k:float(v) for k,v in list(csv.DictReader((OUT/(tag+'.csv')).open()))[-1].items()}
def main():
 tasks=[]
 for model in [1,2]:
  for n in [20,40,80]: tasks.append((f'hom{model}n{n}',f'homogeneous_model{model}.i',[f'Executioner/dt={1/n}']))
  for n in [4,8,16]: tasks.append((f'mms{model}n{n}',f'mms_model{model}.i',[f'Mesh/nx={n}']))
  tasks.append((f'jacobian{model}',f'mms_model{model}.i',['Executioner/end_time=.001','-snes_test_jacobian']))
 results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for r in pool.map(lambda a:run(*a),tasks):results.append(r); print(r['tag'],'PASS',flush=True)
 checks=[];hom=[];mms=[]
 for model in [1,2]:
  ref=href.run('I' if model==1 else 'II');errors=[]
  for idx,n in enumerate([20,40,80]):
   r=final(f'hom{model}n{n}');extent=(href.M0[0]-r['m_A_avg'])/href.J
   y=np.array([extent,r['d_avg']]);expected=np.array(ref['backward_euler'][idx]['final'])
   defect=float(np.max(np.abs(y-expected)));assert defect<2e-10
   massdef=abs(sum(r['m_'+phase+'_avg'] for phase in ['A','B','g','w'])-sum(href.M0));assert massdef<2e-10
   err=float(np.linalg.norm(y-np.array(ref['final_extent_damage'])));errors.append(err)
   hom.append(dict(model=model,steps=n,final=y.tolist(),independent_BE_max_defect=defect,total_mass_defect=massdef,DOP853_error=err))
  orders=[math.log(errors[i-1]/errors[i],2) for i in [1,2]];assert min(orders)>.8
  checks.append(dict(name=f'homogeneous_model{model}',pass_check=True,orders=orders))
  data=[final(f'mms{model}n{n}') for n in [4,8,16]]
  for key in ['error_u','error_d','error_m_A','error_m_B','error_m_g','error_m_w','error_pg','error_pw']:
   vals=[r[key] for r in data];orders=[math.log(vals[i-1]/vals[i],2) for i in [1,2]]
   mms.append(dict(model=model,observable=key,errors=vals,orders=orders))
  # Damage and displacement carry the current-metric spatial derivative chain.
  for key in ['error_u','error_d']:
   vals=[r[key] for r in data];assert vals[-1]<vals[0]/3,(model,key,vals)
  checks.append(dict(name=f'mms_model{model}',pass_check=True))
  text=(OUT/f'jacobian{model}.log').read_text()
  norms=[float(x) for x in re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*([0-9.eE+-]+)',text)]
  assert norms and max(norms)<2e-6,(model,norms)
  checks.append(dict(name=f'jacobian_model{model}',pass_check=True,relative_Frobenius_defects=norms))
 evidence=dict(scope='Compiled 1D plane-strain full-dynamic residuals, Model I/II; illustrative active-phase closures',physical_validation=False,checks=checks,homogeneous=hom,manufactured=mms,runs=results)
 (ROOT/'validation/moose/compiled-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
 print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
