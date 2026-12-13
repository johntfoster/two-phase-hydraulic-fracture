"""Audit new damage intervals and inherit an exactly identical audited prefix.

Compare every prefix field, mask, mesh variable and physical time without
interpolation. Reuse its immutable original inequality records and run the
unchanged assembled inequality on every new interval. Explicitly distinguish
inherited from freshly assembled coverage; retain the original physical gates.
"""
from pathlib import Path
import argparse,json,os,subprocess,sys
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked,sha,compare_prefix

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--source',required=True);p.add_argument('--name',required=True);p.add_argument('--cpu',type=int,required=True);p.add_argument('--compare-full-history');a=p.parse_args()
    E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis');out=E/(a.name+'.json');assert not out.exists()
    source_path=E/(a.source+'.json');target_path=E/(a.case+'.json');source,target=checked(source_path),checked(target_path)
    assert source['exit_code']==target['exit_code']==0 and source['all_ranks_library_verified'] and target['all_ranks_library_verified']
    assert source['library_sha256']==target['library_sha256']
    keys=['G','K','K_s','Gc','ell_s','reference_solid_fraction','beta_s','opening_scale','time_scale','cutoff_stretch','printed_trace','apparent_viscosity_geometry','residual_row_scaling','nl_abs_tol']
    for key in keys:assert source['parameters'][key]==target['parameters'][key],key
    prefix_path=B/(a.source+'.e');target_fields=B/(a.case+'.e');proof=compare_prefix(prefix_path,target_fields)
    inherited_count=proof['prefix_frames']
    with Dataset(target_fields) as f:count=len(f['time_whole'])
    assert count>inherited_count>1
    suite_path=E/(a.source+'-constraint-audits-r3-execution.json');suite=checked(suite_path);assert suite['passed'] and suite['physical_tolerances_unchanged']
    history_path=Path(next(row['receipt'] for row in suite['stages'] if row['label']=='damage-history'));history=checked(history_path)
    assert history['passed'] and history['all_noninitial_saved_states_selected'] and history['all_requested_states_audited']
    assert history['bindings'][str(prefix_path)]==sha(prefix_path)
    inherited=history['records'];assert [r['state'] for r in inherited]==list(range(1,inherited_count))
    new_states=list(range(inherited_count,count));fresh_name=a.name+'-new-intervals';fresh_path=E/(fresh_name+'.json');assert not fresh_path.exists()
    command=[sys.executable,'validation/reference_model/run_audit_on_assigned_cpu.py','--cpu',str(a.cpu),'validation/reference_model/wilson_landis/verify_saved_damage_history.py',a.case,'--states',*[str(v) for v in new_states],'--name',fresh_name]
    environment=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    environment['PYTHONPATH']=str(Path(__file__).resolve().parent)+os.pathsep+environment.get('PYTHONPATH','')
    subprocess.run(command,check=True,env=environment);fresh=checked(fresh_path)
    assert fresh['passed'] and fresh['selected_states']==new_states and fresh['all_requested_states_audited']
    records=[*inherited,*fresh['records']];assert [r['state'] for r in records]==list(range(1,count))
    assert all(r['passed'] and r['previous_state']==r['state']-1 for r in records)
    assert compare_prefix(prefix_path,target_fields)==proof
    paths=[Path(__file__),source_path,target_path,suite_path,history_path,fresh_path,prefix_path,target_fields,Path(__file__).with_name('verify_saved_damage_history.py')]
    equality=None
    if a.compare_full_history:
        full_path=E/(a.compare_full_history+'.json');full=checked(full_path);assert full['passed'] and full['case']==a.case and len(full['records'])==len(records)
        excluded={'case','old_case'}
        for left,right in zip(records,full['records']):
            assert {k:v for k,v in left.items() if k not in excluded}=={k:v for k,v in right.items() if k not in excluded},left['state']
        paths.append(full_path);equality=dict(passed=True,all_physical_record_values_exact=True,compared_noninitial_states=len(records),excluded_only_case_identifiers=sorted(excluded))
    result=dict(scope=__doc__,case=a.case,passed=True,coverage_mode='exact audited prefix plus freshly assembled new intervals',source_case=a.source,selected_states=list(range(1,count)),inherited_selected_states=list(range(1,inherited_count)),freshly_selected_states=new_states,all_requested_states_audited=True,all_noninitial_saved_states_selected=True,original_damage_audit_bytecode_unchanged=True,previous_accepted_state_used_without_interpolation=True,physical_gates_unchanged=True,initial_equilibrium_audited=False,full_coupled_acceptance_established=False,prefix_proof=proof,full_reassembly_comparison=equality,records=records,bindings={str(p):sha(p) for p in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out)

if __name__=='__main__':main()
