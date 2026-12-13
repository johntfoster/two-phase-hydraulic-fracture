"""Compare a read-only one-interval ledger with full independent reassembly.

Use an already qualified KGD history. Compare every defined tail power value and raw
weak-work record with its full-history counterpart. Full-history cumulative
mass-error maxima and preparation errors have different scope and are not
claimed identical. No new scientific run or gate relaxation is involved.
"""
from pathlib import Path
import json,os,subprocess,sys
import numpy as np
from verify_kgd_bracket_prefix import checked,sha

def main():
    os.sched_setaffinity(0,{10});E=Path('validation/evidence/reference-model');case='KGD-main-iteration80-accepted-step-r1';source='KGD-main-accepted-through2p03308-r1';name='KGD-tail-mass-work-control-r2';out=E/(name+'.json');assert not out.exists();root=Path('.agent-runtime/reference-model/wilson-landis')/name;root.mkdir(exist_ok=False);paths=[Path(__file__)];runs=[]
    def execute(label,script,args,allow_raw=False):
        log=root/(label+'.log');result_path=E/(label+'.json');command=[sys.executable,'validation/reference_model/wilson_landis/run_kgd_tail_mass_work_r1.py','--source',source,'--cpu','10','validation/reference_model/wilson_landis/'+script,case,*args,'--name',label]
        with log.open('x') as f:r=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
        record=checked(result_path);assert r.returncode==0 or (allow_raw and not record['passed']);assert record['tail_only_qualification'];paths.extend([log,result_path]);runs.append(dict(command=command,exit_code=r.returncode));return record
    damage=case+'-original-audits-r2-common-damage';mass_name='KGD-tail-mass-work-control-r1-mass';mass_path=E/(mass_name+'.json');tail_mass=checked(mass_path);paths.append(mass_path);assert tail_mass['passed'] and tail_mass['accepted_steps']==1
    full_mass_path=E/(case+'-stable-enrichment-mass-r1.json');full_mass=checked(full_mass_path);paths.append(full_mass_path);assert full_mass['passed']
    errors={}
    for key,value in tail_mass['power_components'].items():
        left=np.array(value);right=np.array(full_mass['power_components'][key][-2:])
        if key in ['physical_heating','numerical_pressure_work']:left,right=left[1:],right[1:]
        error=float(np.max(abs(left-right)));errors[key]=error;np.testing.assert_allclose(left,right,rtol=2e-13,atol=1e-25)
    tail_work=execute(name+'-raw-work','audit_direct_circular_precision_stricter_damage.py',['--damage-gate',damage,'--mode','work','--mass',mass_name],allow_raw=True)
    full_work_path=E/(case+'-stable-enrichment-work-r1.json');full_work=checked(full_work_path);paths.append(full_work_path);assert len(tail_work['records'])==1
    differences={};a,b=tail_work['records'][0],full_work['records'][-1];assert set(a)==set(b)
    for key in a:
        if isinstance(a[key],bool):assert a[key]==b[key]
        else:
            differences[key]=abs(a[key]-b[key]);np.testing.assert_allclose(a[key],b[key],rtol=2e-12,atol=1e-25,err_msg=key)
    r=dict(scope=__doc__,passed=True,source_case=source,target_case=case,tail_power_component_differences=errors,tail_raw_work_record_differences=differences,all_new_interval_mass_gates_passed=True,raw_work_failure_status_preserved=tail_work['passed']==full_work['records'][-1]['passed'],whole_target_physical_suite_verified_by_this_control=False,thresholds_changed=False,anchor_interval_rates_excluded_because_inherited=True,runs=runs,bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(r,indent=2)+'\n');print(out)

if __name__=='__main__':main()
