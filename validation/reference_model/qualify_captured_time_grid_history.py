"""Bind native initialization and every independent timestep-control interval.

Complete per-trajectory gates do not establish convergence between trajectories.
"""
from pathlib import Path
import argparse
import hashlib
import json
from qualify_captured_native_checkpoint import validate_bundle, KINDS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--initial',required=True)
    parser.add_argument('--prefix',required=True);parser.add_argument('--baseline',required=True)
    parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    output=E/(args.name+'.json');assert not output.exists()
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    paths=[Path(__file__),Path(__file__).with_name('qualify_captured_native_checkpoint.py')]
    def read(name):
        path=E/(name+'.json');paths.append(path);data=json.loads(path.read_text())
        for source,h in data['bindings'].items():assert sha(source)==h,source
        return data
    run=read(args.case);initial=read(args.initial);baseline=read(args.baseline)
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    p=run['parameters'];assert p['time_grid_control'] and p['time_grid_factor'] in [1,2,4]
    assert initial['passed'] and initial['case']==args.case
    assert initial['capture_case']==p['native_restart_from']==baseline['capture_case']
    assert initial['initial_field_gate']==5e-11 and initial['maximum_initial_field_difference']<5e-11
    assert initial['exact_planned_time_grid'] and not initial['missing_target_times']
    assert baseline['passed'] and baseline['native_state_and_tested_overlap_qualified']
    assert baseline['library_sha256']==run['library_sha256']
    gates={kind:read(args.prefix+kind+'-r1') for kind in KINDS}
    times=[float(row['time']) for row in run['history']]
    validate_bundle(args.case,times,gates)
    assert len(times)==len(initial['actual_times'])
    assert all(abs(a-b)<1e-12 for a,b in zip(times,initial['actual_times']))
    result=dict(scope=__doc__,passed=True,case=args.case,capture_case=p['native_restart_from'],
        factor=p['time_grid_factor'],states=len(times),intervals=len(times)-1,
        start_time=times[0],end_time=times[-1],native_initialization_and_exact_time_grid_verified=True,
        all_independent_history_gates_passed=True,
        newly_upper_damage_nodes=gates['fluid-constraint-work']['newly_upper_damage_nodes'],
        time_step_convergence_verified=False,event_time_convergence_verified=False,
        physical_opening_resolution_verified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result,indent=2)+'\n');print(output)


if __name__=='__main__':main()
