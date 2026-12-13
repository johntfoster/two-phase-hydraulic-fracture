"""Run all KGD physical gates with an exactly inherited damage-history prefix.

Only the damage history avoids reassembling previously qualified identical
states. Every new inequality is assembled by the original checker. Other
physical stages run through the existing six-stage controller unchanged.
"""
from pathlib import Path
import argparse,json,subprocess,sys
from verify_kgd_bracket_prefix import checked,sha

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--source',required=True);p.add_argument('--cpu',type=int,required=True);a=p.parse_args();E=Path('validation/evidence/reference-model')
    control=E/'KGD-main-iteration80-inherited-history-control-r1.json';test=checked(control);assert test['passed'] and test['full_reassembly_comparison']['passed']
    history_name=a.case+'-original-audits-r2-damage-history';history_path=E/(history_name+'.json');assert not history_path.exists()
    subprocess.run([sys.executable,'validation/reference_model/wilson_landis/verify_saved_damage_history_inherited_r1.py',a.case,'--source',a.source,'--name',history_name,'--cpu',str(a.cpu)],check=True)
    h=checked(history_path);assert h['passed'] and h['coverage_mode']=='exact audited prefix plus freshly assembled new intervals'
    subprocess.run([sys.executable,'validation/reference_model/wilson_landis/run_kgd_clock_qualified_suite_r2.py',a.case,'--cpu',str(a.cpu)],check=True)
    suite_path=E/(a.case+'-constraint-audits-r3-execution.json');suite=checked(suite_path);assert suite['passed'] and suite['physical_tolerances_unchanged']
    result=dict(scope=__doc__,case=a.case,passed=True,source_case=a.source,all_six_physical_gates_passed=True,physical_tolerances_unchanged=True,damage_history_coverage=h['coverage_mode'],bindings={str(p):sha(p) for p in [Path(__file__),control,history_path,suite_path]})
    out=E/(a.case+'-inherited-history-clock-suite-r2.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out)

if __name__=='__main__':main()
