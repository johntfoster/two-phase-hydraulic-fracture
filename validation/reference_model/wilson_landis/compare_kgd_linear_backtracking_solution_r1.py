"""Compare the linear-backtracking control with its qualified fine baseline.

Backtracking order changes only the numerical solution method. Require the same native
source history, actual saved times, mesh and physical fields at the established
5e-11 absolute comparison gate. Report postprocessors and iteration counts
separately. Shared hardware does not supply an isolated runtime comparison.
"""
from pathlib import Path
import argparse,json,re
import numpy as np
from verify_kgd_bracket_prefix import checked,sha,compare_prefix
from verify_unused_gradient_coupled_parity import read
from compare_joint_startup_scales import section

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--case',required=True);p.add_argument('--name',required=True);a=p.parse_args()
    E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis');cases=['KGD-fine-predictor-hash-reuse-long-r1',a.case];fields=[];runs=[];paths=[Path(__file__)]
    for case in cases:
        rp=E/(case+'.json');r=checked(rp);assert r['exit_code']==0 and r['all_ranks_library_verified'];runs.append(r)
        ap=E/(case+'-constraint-audits-r3-execution.json');audit=checked(ap);assert audit['passed'] and audit['physical_tolerances_unchanged'];paths += [rp,ap]
        for row in audit['stages']:assert checked(row['receipt'])['passed'];paths.append(Path(row['receipt']))
        f,fp=read(case);fields.append(f);paths.append(fp)
    assert runs[0]['library_sha256']==runs[1]['library_sha256']
    assert runs[1]['parameters']['newton_predictor']=='SimplePredictor'
    assert runs[1]['parameters']['backtracking_polynomial_order']==1
    prefix=compare_prefix(B/'KGD-fine-iteration80-accepted-through0p10002-r1.e',B/(a.case+'.e'))
    x,y=fields
    for key in ['points','time']:np.testing.assert_array_equal(x[key],y[key])
    for kind in ['conn','masks']:
        assert set(x[kind])==set(y[kind])
        for key in x[kind]:np.testing.assert_array_equal(x[kind][key],y[kind][key])
    errors={}
    for kind in ['nodal','cell']:
        assert set(x[kind])==set(y[kind])
        for key in x[kind]:errors[kind+'/'+key]=float(np.max(abs(x[kind][key][-1]-y[kind][key][-1])))
    deck=Path(runs[0]['command'][runs[0]['command'].index('-i')+1]);paths.append(deck);scalars=[]
    for m in re.finditer(r'^  \[([^]]+)\]\n(.*?)^  \[\]\n',section(deck.read_text(),'Variables'),re.M|re.S):
        if 'family = SCALAR' in m[2]:scalars += [key for key in x['glob'] if key==m[1] or re.fullmatch(re.escape(m[1])+r'_\d+',key)]
    assert scalars and set(x['glob'])==set(y['glob'])
    for key in scalars:errors['scalar/'+key]=float(abs(x['glob'][key][-1]-y['glob'][key][-1]))
    diagnostic={key:float(abs(x['glob'][key][-1]-y['glob'][key][-1])) for key in x['glob'] if key not in scalars and key not in ['linear_iterations','nonlinear_iterations']}
    maximum=max(errors.values());passed=maximum<5e-11
    result=dict(scope=__doc__,passed=passed,cases=cases,maximum_absolute_solution_difference=maximum,absolute_solution_gate=5e-11,solution_differences=errors,postprocessor_differences=diagnostic,saved_times_and_mesh_exact=True,inherited_prefix_exact=prefix,all_original_physical_gates_passed=True,newton_iteration_counts={case:f['glob'].get('nonlinear_iterations',np.array([])).tolist() for case,f in zip(cases,fields)},isolated_runtime_speedup_verified=False,full_KGD_validation=False,bindings={str(p):sha(p) for p in paths})
    out=E/(a.name+'.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out,passed,maximum);assert passed

if __name__=='__main__':main()
