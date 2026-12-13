"""Continue the qualified native water state with unchanged physical settings."""
from pathlib import Path
import json
import os
import subprocess
import sys
import types

import mpi_case_runner as runner
import continue_audited_compliant_water as entry
from accepted_history_snapshot import sha


def main():
    source='localwell-n48-moving-native-overlap0p25-0p30-r1'
    name='localwell-n48-moving-water-native-to1-r1'
    assert sys.argv[1]==source and sys.argv[sys.argv.index('--name')+1]==name
    assert sys.argv[sys.argv.index('--end')+1]=='1'
    E=Path('validation/evidence/reference-model')
    qualification_path=E/(source+'-native-qualified-r1.json')
    qualification=json.loads(qualification_path.read_text())
    assert qualification['passed'] and qualification['native_state_and_tested_overlap_qualified']
    assert qualification['qualified_time']==.3
    for p,h in qualification['bindings'].items():assert sha(p)==h,p
    preflight_path=Path('.agent-runtime/reference-model/localwell-n48-moving-water-native-to1-preflight-r1/input-control.json')
    preflight=json.loads(preflight_path.read_text())
    assert not preflight['nonlinear_solve_requested']
    assert sha(preflight['deck'])==preflight['deck_sha256']
    assert all(sha(p)==h for p,h in preflight['checkpoint_files_sha256'].items())
    original_run=runner.run
    def run(app,deck,base,runtime,case,parameters):
        assert case==name and sha(deck)==preflight['deck_sha256']
        assert parameters['start_time']==.3 and parameters['end']==1.
        assert parameters['native_checkpoint_base']==qualification['qualified_checkpoint_base']
        assert parameters['native_checkpoint_files_sha256']==qualification['qualified_checkpoint_files_sha256']
        params=dict(parameters,native_restart_qualified=True,
            captured_native_replay_diagnostic=False,native_checkpoint_source_step=1,
            native_checkpoint_expected_initial_time=.3,
            native_checkpoint_mesh=qualification['qualified_checkpoint_mesh'],
            native_source_application_exit_code=0,original_parent_application_exit_code=124,
            native_source_qualification=str(qualification_path),native_source_qualification_sha256=sha(qualification_path),
            continuation_preflight=str(preflight_path),continuation_preflight_sha256=sha(preflight_path),
            application_wall_cap_seconds=5400,continuation_advance_qualified=False,
            mpi_entrypoint_source=str(Path(__file__).resolve()),mpi_entrypoint_sha256=sha(__file__))
        control_path=runtime/'input-control.json'
        control=json.loads(control_path.read_text())
        control.update(parameters=params,native_source_qualification=str(qualification_path),
            native_source_qualification_sha256=sha(qualification_path),wall_cap_seconds=5400,
            whole_input_matches_preflight=True)
        control_path.write_text(json.dumps(control,indent=2)+'\n')
        return original_run(app,deck,base,runtime,case,params)
    runner.run=run
    os.sched_setaffinity(0,{14});os.nice(10)
    launcher=Path(sys.prefix)/'bin/mpiexec'
    assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher),'--version'],text=True)
    def launch(command,**kwargs):
        command[:]=['/usr/bin/timeout','5400',str(launcher),'--bind-to','none',*command[1:]]
        return subprocess.Popen(command,**kwargs)
    runner.subprocess=types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
    entry.main()


if __name__=='__main__':
    main()
