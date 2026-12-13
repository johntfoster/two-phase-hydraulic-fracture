"""Reuse an exact qualified constraint-work prefix and assemble new intervals.

Run the original work-check body and constraint-force assembly, selecting only
new intervals for reassembly. Preserve inherited records without alteration.
Require identical prefix fields, masks, times and raw weak-work rows. This is
explicit inherited coverage at the original signed2e-6 work gate.
"""
from pathlib import Path
import argparse,builtins,json,sys
from verify_kgd_bracket_prefix import checked,sha,compare_prefix


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--source',required=True);p.add_argument('--work',required=True);p.add_argument('--damage-history',required=True);p.add_argument('--name',required=True);p.add_argument('--compare-full');a=p.parse_args();E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis');out=E/(a.name+'.json');assert not out.exists()
    suite_path=E/(a.source+'-constraint-audits-r3-execution.json');suite=checked(suite_path);assert suite['passed'] and suite['physical_tolerances_unchanged']
    source_work_path=Path(next(row['receipt'] for row in suite['stages'] if row['label']=='work'));source_work=checked(source_work_path);assert source_work['passed'] and source_work['all_noninitial_saved_states_audited'] and source_work['relative_work_gate']==2e-6
    source_raw_path=Path(suite['original_short_run_work']);source_raw=checked(source_raw_path);raw_path=E/(a.work+'.json');raw=checked(raw_path);assert raw['case']==a.case
    source_run_path=E/(a.source+'.json');run_path=E/(a.case+'.json');left,right=checked(source_run_path),checked(run_path);assert left['exit_code']==right['exit_code']==0 and left['library_sha256']==right['library_sha256']
    for key in ['G','K','K_s','Gc','ell_s','reference_solid_fraction','beta_s','opening_scale','water_bulk','printed_trace','apparent_viscosity_geometry']:
        assert left['parameters'][key]==right['parameters'][key],key
    proof=compare_prefix(B/(a.source+'.e'),B/(a.case+'.e'));first=proof['prefix_frames'];assert proof['complete_frames']>first
    assert len(source_work['records'])==len(source_raw['records'])==first-1
    assert raw['records'][:first-1]==source_raw['records'],'Inherited raw work values must also match exactly.'
    script=Path(__file__).with_name('verify_kgd_constraint_work_r2.py');namespace=dict(__name__='inherited_work_body',__file__=str(script));exec(compile(script.read_text(),str(script),'exec'),namespace)
    original_main=namespace['main'];original_code=original_main.__code__.co_code;original_check=namespace['checked'];selected={}
    def read(path):
        r=original_check(path)
        if Path(path)==raw_path:selected['raw_records']=r['records']
        return r
    def intervals(sequence,start=0):
        for index,value in builtins.enumerate(sequence,start):
            if sequence is selected.get('raw_records') and index<first:continue
            yield index,value
    namespace['checked']=read;namespace['enumerate']=intervals;assert namespace['main'].__code__.co_code==original_code
    sys.argv=[str(script),a.case,'--work',a.work,'--damage-history',a.damage_history,'--name',a.name];error=None
    try:namespace['main']()
    except BaseException as caught:error=caught
    assert out.exists();r=json.loads(out.read_text());fresh=r['records'];assert len(fresh)==proof['complete_frames']-first
    all_records=[*source_work['records'],*fresh];assert len(all_records)==proof['complete_frames']-1
    equality=None;paths=[Path(__file__),suite_path,source_work_path,source_raw_path,raw_path,source_run_path,run_path,B/(a.source+'.e')]
    if a.compare_full:
        full_path=E/(a.compare_full+'.json');full=checked(full_path);assert full['passed'] and full['case']==a.case;assert all_records==full['records'];paths.append(full_path);equality=dict(passed=True,all_physical_record_values_exact=True,compared_intervals=len(all_records))
    assert compare_prefix(B/(a.source+'.e'),B/(a.case+'.e'))==proof
    r.update(scope=__doc__,passed=bool(r['passed'] and source_work['passed']),records=all_records,total_rows=len(all_records),coverage_mode='exact qualified prefix plus original assembly on new intervals',inherited_intervals=first-1,freshly_assembled_intervals=len(fresh),fresh_global_interval_indices=list(range(first,proof['complete_frames'])),prefix_proof=proof,original_work_check_body_bytecode_unchanged=True,original_constraint_force_assembly_unchanged=True,full_reassembly_comparison=equality)
    r['bindings'].update({str(p):sha(p) for p in paths});out.write_text(json.dumps(r,indent=2)+'\n');print(out,r['passed'])
    if error:raise error

if __name__=='__main__':main()
