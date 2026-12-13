"""Record the completed predictor solve's strict field-comparison discrepancy.

Independent physical audits are separate and may still be running. A small
observable difference does not override the predeclared field gate. Record its
location and relation to the inherited lower bound before deciding the next
precision experiment. No field, bound or tolerance is changed.
"""
from pathlib import Path
import json,os
import numpy as np
from verify_unused_gradient_coupled_parity import read
from verify_kgd_bracket_prefix import checked,sha
from circular_kgd_fields import Fields
from extract_graded_circular_kgd_profiles import tips

def main():
    os.sched_setaffinity(0,{10});E=Path('validation/evidence/reference-model');cases=['KGD-main-iteration80-accepted-step-r1','KGD-main-predictor-one-step-r1'];source='KGD-main-accepted-through2p03308-r1';paths=[Path(__file__),Path(__file__).with_name('verify_unused_gradient_coupled_parity.py'),Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).with_name('extract_graded_circular_kgd_profiles.py')];sets=[];observables=[]
    for case in cases:
        rp=E/(case+'.json');r=checked(rp);assert r['exit_code']==0 and r['all_ranks_library_verified'];paths.append(rp)
        f,fp=read(case);sets.append(f);paths.append(fp)
        ff=Fields(case);observables.append(dict(case=case,normalized_pressure=float((ff.global_values['pressure_continuous'][-1]+ff.global_values['pressure_enrichment'][-1])/ff.p['sigma0']),reference_half_damage_tip=tips(ff,.5)[-1]));del ff
    old,op=read(source);paths += [op,E/(source+'.json')];a,b=sets
    np.testing.assert_array_equal(a['time'],b['time']);np.testing.assert_array_equal(a['points'],b['points'])
    errors={}
    for kind in ['nodal','cell']:
        assert set(a[kind])==set(b[kind])
        for key in a[kind]:errors[kind+'/'+key]=float(np.max(abs(a[kind][key][-1]-b[kind][key][-1])))
    x=a['nodal']['d'][-1];y=b['nodal']['d'][-1];lo=old['nodal']['d'][-1];delta=y-x;i=int(np.argmax(abs(delta)))
    maximum=max(errors.values());result=dict(scope=__doc__,cases=cases,solves_completed=True,strict_absolute_field_gate=5e-11,strict_field_gate_passed=maximum<5e-11,maximum_absolute_field_difference=maximum,field_differences=errors,maximum_damage_difference=dict(node=i,reference_position=a['points'][i].tolist(),baseline=float(x[i]),predictor=float(y[i]),inherited_lower_bound=float(lo[i]),baseline_increment=float(x[i]-lo[i]),predictor_increment=float(y[i]-lo[i])),observables=observables,pressure_difference=observables[1]['normalized_pressure']-observables[0]['normalized_pressure'],tip_difference=observables[1]['reference_half_damage_tip']-observables[0]['reference_half_damage_tip'],physical_audit_completion_established_by_this_diagnostic=False,production_adoption_verified=False,gate_relaxed=False,bindings={str(p):sha(p) for p in paths})
    out=E/'KGD-main-predictor-field-difference-diagnostic-r1.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out);print(maximum,result['pressure_difference'],result['tip_difference'])

if __name__=='__main__':main()
