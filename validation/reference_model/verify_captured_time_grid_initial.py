"""Verify native initialization and retained targets after timestep refinement.

Loaded states may change with timestep. Their errors belong to a separate
refinement comparison, not the native-initialization equality gate.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import numpy as np
from netCDF4 import Dataset
from verify_captured_native_replay import fields, compare


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    output=E/(args.name+'.json');assert not output.exists()
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    paths=[Path(__file__),Path(__file__).with_name('verify_captured_native_replay.py'),
           Path(__file__).with_name('verify_live_native_initial_fields.py')]
    def read(path):
        paths.append(path);record=json.loads(path.read_text())
        for source,h in record['bindings'].items():assert sha(source)==h,source
        return record
    run=read(E/(args.case+'.json'));p=run['parameters']
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and p['time_grid_control']
    plan_path=Path(p['time_grid_plan']);plan=read(plan_path);assert sha(plan_path)==p['time_grid_plan_sha256']
    controls=[row for row in plan['controls'] if row['factor']==p['time_grid_factor']];assert len(controls)==1
    capture=plan['captured_state'];assert p['native_restart_from']==capture
    snapshot=read(E/(capture+'.json'));native=read(E/(capture+'-native-checkpoint.json'))
    assert run['library_sha256']==native['library_sha256']==snapshot['library_sha256']
    reference=Path('build/reference-model')/(capture+'.e')
    current=Path('build/reference-model')/(args.case+'.e')
    expected=fields(reference,-1);actual=fields(current,0)
    errors=compare(expected,actual);maximum=max(errors.values());gate=5e-11
    with Dataset(current) as data:times=np.asarray(data['time_whole'][:])
    assert np.all(np.isfinite(times)) and np.all(np.diff(times)>0)
    targets=np.asarray(controls[0]['time_sequence'])
    missing=[float(t) for t in targets if not np.any(abs(times-t)<1e-12)]
    exact=len(times)==len(targets) and bool(np.allclose(times,targets,rtol=0,atol=1e-12))
    # Exercise the same initial-field gate with a wrong gauge and changed mesh.
    altered=copy.deepcopy(expected);key='global_pressure_gauge';assert key in altered
    altered[key]=altered[key]+1e-6
    wrong_gauge_rejected=max(compare(expected,altered).values())>=gate
    altered=copy.deepcopy(expected);altered['coordx'][0]+=1e-4
    try:compare(expected,altered)
    except AssertionError:wrong_mesh_rejected=True
    else:wrong_mesh_rejected=False
    assert wrong_gauge_rejected and wrong_mesh_rejected
    paths.extend([reference,current])
    result=dict(scope=__doc__,case=args.case,capture_case=capture,
        passed=bool(np.isfinite(maximum) and maximum<gate and not missing),
        initial_field_gate=gate,maximum_initial_field_difference=maximum,errors=errors,
        actual_times=times.tolist(),planned_times=targets.tolist(),missing_target_times=missing,
        exact_planned_time_grid=exact,extra_accepted_steps=len(times)-len(targets),
        wrong_initial_gauge_rejected=wrong_gauge_rejected,wrong_mesh_rejected=wrong_mesh_rejected,
        loaded_field_equality_required=False,independent_history_gates_passed=False,
        event_time_convergence_verified=False,physical_opening_resolution_verified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output,result['passed'],maximum)
    assert result['passed'],'Preserve failed initialization or missing target times.'


if __name__=='__main__':main()
