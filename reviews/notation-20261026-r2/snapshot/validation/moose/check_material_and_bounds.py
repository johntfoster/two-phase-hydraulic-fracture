#!/usr/bin/env python3
"""Compare compiled energy derivatives and test active no-healing bounds."""
from pathlib import Path
import sys,json,re
import numpy as np
from generate_homogeneous import deck
from run_checks import ROOT,OUT,run,final
sys.path.insert(0,str(ROOT/'validation'))
import homogeneous_reference as h
from fracture_constitutive import State,energy,derivatives,capillary

def main():
 records=[]
 for model in [1,2]:
  text=deck(model).replace(' [d]\n  initial_condition = 0\n []',' [d]\n []')
  text=text.replace('[Functions]\n','[Functions]\n [damage_probe]\n  type = ParsedFunction\n  expression = \'0.2+0.1*x\'\n []\n')
  text=text.replace('[ICs]\n','[ICs]\n [d_ic]\n  type = FunctionIC\n  variable = d\n  function = damage_probe\n []\n')
  props=['energy','P11','damage_force','microstress','mu_A','mu_B','mu_g','mu_w','fraction_A','fraction_B','fraction_g','fraction_w']
  text=text.replace('[Postprocessors]\n','[Postprocessors]\n'+''.join(f' [probe_{p}]\n  type = ADElementIntegralMaterialProperty\n  mat_prop = {p}\n  execute_on = INITIAL\n []\n' for p in props))
  path=ROOT/f'validation/moose/material_model{model}.i';path.write_text(text)
  rec=run(f'material{model}',path.name,['Executioner/num_steps=0']);r=final(f'material{model}')
  values=[]
  for xx in [.5-.5/np.sqrt(3),.5+.5/np.sqrt(3)]:
   state=State(np.diag([1.35,1.,1.]),h.M0,np.array([.3,.25,.2,.25]),.2+.1*xx,np.array([.1,0,0]))
   a=derivatives(state,'I' if model==1 else 'II')
   values.append([energy(state,'I' if model==1 else 'II'),a['F'][0,0],a['d'],a['q'][0],*a['m'],*(a['phi']/1.35+.2)])
  expected=np.mean(values,axis=0)
  defect={p:abs(r['probe_'+p]-v) for p,v in zip(props,expected)}
  assert max(defect.values())<2e-11,(model,defect)
  records.append(dict(test='material',model=model,max_abs_defects=defect,run=rec))
  # Stress-free held deformation with positive stored fracture energy drives healing
  # in the unconstrained equation; the lower old-damage bound must oppose it.
  text=deck(model);phi=np.array([.3,.25,.2,.25]);d=.3;pe=.2
  # Model II composition affects fracture/EOS, so find self-consistent masses.
  m=phi*h.R0
  for _ in range(100):
   c=m[1]/sum(m[:2]);g,gd,gc,hh,hd,hc=h.coefficients('I' if model==1 else 'II',d,c)
   gamma=capillary(phi)[1][2:]
   mnew=phi*h.R0*(1+np.r_[pe+hh,pe+gamma]/h.KG)
   if np.max(abs(mnew-m))<1e-14:break
   m=mnew
  text=text.replace("expression = '0.35*x'","expression = '0*x'").replace(' kinetic = .08',' kinetic = 0')
  for i,p in enumerate(['A','B','g','w']):
   text=re.sub(r'( \[m_'+p+r'\]\n  initial_condition = )[^\n]+',lambda z:z.group(1)+format(mnew[i],'.17g'),text)
  text=text.replace(' [d]\n  initial_condition = 0\n []',' [d]\n  initial_condition = .3\n []')
  text=re.sub(r'( \[rate\]\n  initial_condition = )[^\n]+',lambda z:z.group(1)+'0',text)
  path=ROOT/f'validation/moose/unloading_model{model}.i';path.write_text(text)
  rec=run(f'unloading{model}',path.name,['Executioner/end_time=.1']);r=final(f'unloading{model}')
  assert abs(r['d_avg']-.3)<1e-12,(model,r['d_avg'])
  records.append(dict(test='unloading_nohealing',model=model,damage_initial=.3,damage_final=r['d_avg'],run=rec))
 (ROOT/'validation/moose/material-bounds-evidence.json').write_text(json.dumps(records,indent=2)+'\n')
 print(json.dumps(records,indent=2))
if __name__=='__main__':main()
