"""Compare every represented field and both gauges on the saved overlap."""
from pathlib import Path
import json
import numpy as np
from netCDF4 import Dataset

from accepted_history_snapshot import require_closed_history_data,sha
from verify_captured_native_replay import fields,compare


def main():
    E=Path('validation/evidence/reference-model')
    name='localwell-n48-moving-native-overlap0p25-0p30-r1'
    source='localwell-n48-moving-boundary-water-through0p3-r1'
    paths=[E/(source+'.json'),E/(source+'-audits-r1.json'),E/(name+'.json'),E/(name+'-input-r1.json')]
    snapshot,qualification,replay,config=[json.loads(p.read_text()) for p in paths]
    assert require_closed_history_data(snapshot) and qualification['passed']
    assert replay['exit_code']==0 and replay['all_ranks_library_verified']
    assert replay['library_sha256']==snapshot['library_sha256']==config['library_sha256']
    assert replay['parameters']['native_restart_from']==source
    assert replay['parameters']['native_checkpoint_source_step']==5
    for record in [snapshot,qualification,replay,config]:
        for p,h in record['bindings'].items():assert sha(p)==h,p
    reference=Path('build/reference-model')/(source+'.e')
    current=Path('build/reference-model')/(name+'.e')
    with Dataset(reference) as f:reference_times=np.asarray(f['time_whole'][:])
    with Dataset(current) as f:times=np.asarray(f['time_whole'][:])
    assert len(times)==2 and np.max(abs(times-np.array([.25,.30])))<1e-12
    selected=[];errors={}
    for k,t in enumerate(times):
        matches=np.flatnonzero(abs(reference_times-t)<1e-12);assert len(matches)==1
        j=int(matches[0]);selected.append(j)
        errors['initial' if k==0 else 'loaded_overlap']=compare(fields(reference,j),fields(current,k))
    assert selected==[5,6]
    maximum=max(v for group in errors.values() for v in group.values())
    assert all(sha(p)==h for p,h in config['immutable_native_checkpoint_files'].items())
    assert all(sha(p)==h for p,h in config['original_checkpoint_files'].items())
    paths += [Path(__file__),reference,current,Path('validation/reference_model/verify_captured_native_replay.py'),
              Path('validation/reference_model/verify_live_native_initial_fields.py')]
    output=E/(name+'-field-gate-r1.json');assert not output.exists()
    result=dict(scope=__doc__,passed=maximum<5e-11,source_snapshot=source,case=name,
        expected_times=[.25,.30],source_indices=selected,errors=errors,
        maximum_absolute_field_difference=maximum,absolute_gate=5e-11,
        pressure_and_saturation_gauges_included=True,native_checkpoint_bytes_unchanged=True,
        original_parent_timeout_preserved=True,full_parent_completion_verified=False,
        complete_replay_mass_and_work_verified=False,production_restart_qualified=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,maximum,result['passed'])
    assert result['passed']


if __name__=='__main__':
    main()
