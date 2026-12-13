from pathlib import Path
import argparse,json,sys
import numpy as np
from netCDF4 import Dataset,chartostring
sys.path.insert(0,'validation/reference_model/wilson_landis')
from verify_kgd_bracket_prefix import checked,sha
parser=argparse.ArgumentParser();parser.add_argument('--comparison',required=True);parser.add_argument('--name',required=True);args=parser.parse_args();E=Path('validation/evidence/reference-model');p=E/(args.comparison+'.json');comparison=checked(p);assert not comparison['strict_field_identity_passed']
arrays=[];paths=[Path(__file__),p]
for case in comparison['cases']:
 field=Path('build/reference-model')/(case+'.e');paths.append(field)
 with Dataset(field) as f:
  xy=np.column_stack([f['coordx'][:],f['coordy'][:]]);conn=np.asarray(f['connect1'][:],int)-1;names=list(chartostring(f['name_nod_var'][:]));d=np.asarray(f['vals_nod_var'+str(names.index('d')+1)][-1]);arrays.append((xy,conn,d))
a,conn,old=arrays[0];b,_,new=arrays[1];lookup={tuple(x):i for i,x in enumerate(b)};mapping=np.array([lookup[tuple(x)] for x in a]);new=new[mapping];vertices=np.unique(conn[:,:4]);error=abs(new-old);i=int(vertices[np.argmax(error[vertices])]);rows=[]
for threshold in [.001,.01,.05,.5]:
 ids=vertices[old[vertices]>=threshold];rows.append(dict(minimum_reference_damage=threshold,selected_vertices=len(ids),maximum_damage_difference=float(error[ids].max()) if len(ids) else None))
out=E/(args.name+'.json');assert not out.exists();out.write_text(json.dumps(dict(scope='Locate the preserved failed strict field comparison without changing its gate.',analysis_completed=True,strict_field_identity_passed=False,strict_gate=comparison['strict_field_identity_gate'],maximum_difference=float(error[i]),location=a[i].tolist(),reference_damage=float(old[i]),new_damage=float(new[i]),damage_region_differences=rows,all_original_static_gates_remain_separate=True,unique_equilibrium_claimed=False,bindings={str(q):sha(q) for q in paths}),indent=2)+'\n');print(out,float(error[i]),a[i],old[i],new[i],rows)
