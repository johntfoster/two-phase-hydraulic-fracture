"""Collect six full-history gates with explicitly inherited constraint work.

Mass, common/history damage, domain and storage checks cover the complete
saved target. The work receipt covers every interval through an exact source
prefix plus original assembly of each new interval. This is distinct from a
fresh complete reassembly; physical thresholds remain unchanged.
"""
from pathlib import Path
import argparse,json
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked,sha

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--work',required=True);p.add_argument('--name',required=True);a=p.parse_args();E=Path('validation/evidence/reference-model');case=a.case
    files={'common-damage':case+'-original-audits-r2-common-damage','damage-history':case+'-original-audits-r2-damage-history','mass':case+'-stable-enrichment-mass-r1','admissibility':case+'-original-audits-r2-admissibility','work':a.work,'matrix-storage':case+'-original-audits-r2-matrix-storage'};rows=[];paths=[Path(__file__)];records={}
    for label,name in files.items():
        path=E/(name+'.json');r=checked(path);assert r['passed'] and r['case']==case,(label,path);rows.append(dict(label=label,exit_code=0,receipt=str(path)));paths.append(path);records[label]=r
    with Dataset('build/reference-model/wilson-landis/'+case+'.e') as f:count=len(f['time_whole'])
    assert records['common-damage']['gates']['common_scaled_inactive_damage_l2']==1e-12
    assert records['damage-history']['all_noninitial_saved_states_selected'] and len(records['damage-history']['records'])==count-1
    assert records['mass']['scalar_precision_qualification']['passed'] and records['mass']['original_mass_audit_bytecode_unchanged']
    assert records['admissibility']['raw_fields_used_without_clipping'] and len(records['admissibility']['records'])==count
    work=records['work'];assert work['relative_work_gate']==2e-6 and work['physical_heat_unchanged'] and work['all_noninitial_saved_states_audited'] and len(work['records'])==count-1
    assert work['coverage_mode']=='exact qualified prefix plus original assembly on new intervals'
    assert records['matrix-storage']['global_volume_gate']==2e-6
    raw_path=E/(case+'-stable-enrichment-work-r1.json');raw=checked(raw_path);paths.append(raw_path)
    result=dict(scope=__doc__,case=case,passed=True,stages=rows,original_physical_gates_unchanged=False,physical_tolerances_unchanged=True,damage_constraint_work_accounted=True,continuous_pressure_cancelled_symbolically_on_facets=True,original_short_run_work=str(raw_path),original_short_run_work_passed=raw['passed'],constraint_work_coverage=work['coverage_mode'],fresh_complete_constraint_reassembly_verified_by_this_receipt=False,full_KGD_agreement_verified=False,physical_opening_resolution_verified=False,bindings={str(p):sha(p) for p in paths})
    out=E/(a.name+'.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out)

if __name__=='__main__':main()
