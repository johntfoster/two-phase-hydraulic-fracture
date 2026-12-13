"""Compare a low-storage library probe with an already audited reference prefix.

Use every physical field, activity mask, scalar mode and postprocessor at the
same actual saved times. A passing numerical overlap still needs all six
physical checks and exact native readback before qualification.
"""
from pathlib import Path
import argparse
import copy
import json
import numpy as np
from verify_kgd_bracket_prefix import checked,sha
from verify_unused_gradient_coupled_parity import read
from verify_unused_gradient_wl_native import maximum_difference


def prefix(fields,count):
    result=copy.copy(fields)
    result['time']=fields['time'][:count]
    for group in ['nodal','cell','glob','masks']:
        result[group]={key:value[:count] for key,value in fields[group].items()}
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--plan',required=True);parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    plan_path=Path(args.plan);plan=checked(plan_path)
    run_path=E/(args.case+'.json');run=checked(run_path)
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert run['library_sha256']==plan['target_library_sha256']
    source,source_field=read(plan['source_case'])
    reference,reference_field=read(plan['reference_case'])
    fields,field=read(args.case)
    n=len(source['time']);assert n==plan['reference_state_index']
    assert len(fields['time'])==n+1
    assert fields['time'][-1]==plan['target_physical_time']
    inherited=maximum_difference(source,prefix(fields,n))
    assert max(inherited.values())==0
    errors=maximum_difference(prefix(reference,n+1),fields)
    maximum=max(errors.values());passed=maximum<plan['absolute_field_gate']
    output=E/(args.name+'.json');assert not output.exists()
    paths=[Path(__file__),Path(__file__).with_name('verify_unused_gradient_wl_native.py'),
        plan_path,run_path,source_field,reference_field,field]
    output.write_text(json.dumps(dict(scope=__doc__,passed=passed,case=args.case,
        source=plan['source_case'],reference=plan['reference_case'],reference_states=n+1,
        new_accepted_steps=1,exact_actual_times=True,
        inherited_maximum_difference=max(inherited.values()),errors=errors,
        maximum_absolute_field_difference=maximum,absolute_field_gate=plan['absolute_field_gate'],
        physical_audits_and_exact_native_readback_still_required=True,
        current_live_checkpoint_handoff_qualified=False,performance_speedup_claimed=False,
        bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(output,maximum,flush=True)
    assert passed,(maximum,plan['absolute_field_gate'])


if __name__=='__main__':main()
