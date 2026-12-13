"""Execute one separately named timestep control from a qualified native state.

The execution requires its own field, phase, constraint and work audits. It
does not inherit trajectory acceptance from the input planner.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import mpi_case_runner


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan',required=True)
    parser.add_argument('--input-check',required=True)
    parser.add_argument('--factor',type=int,choices=[1,2,4],required=True)
    parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    paths=[E/(args.plan+'.json'),E/(args.input_check+'.json')]
    plan,checked=[json.loads(path.read_text()) for path in paths]
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for record in [plan,checked]:
        for path,h in record['bindings'].items():assert sha(path)==h,path
    assert plan['passed_input_plan'] and checked['passed']
    assert checked['bindings'][str(paths[0])]==sha(paths[0])
    selected=[row for row in plan['controls'] if row['factor']==args.factor];assert len(selected)==1
    control=selected[0];params=copy.deepcopy(control['parameters'])
    qualification_path=E/(plan['qualification']+'.json')
    qualification=json.loads(qualification_path.read_text())
    assert qualification['passed'] and qualification['native_state_and_tested_overlap_qualified']
    assert qualification['capture_case']==plan['captured_state']
    for path,h in qualification['bindings'].items():assert sha(path)==h,path
    native_path=E/(plan['captured_state']+'-native-checkpoint.json')
    native=json.loads(native_path.read_text())
    for path,h in native['bindings'].items():assert sha(path)==h,path
    app=Path(params['app']).resolve()
    assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==qualification['library_sha256']
    runtime=Path('.agent-runtime/reference-model')/args.name;runtime.mkdir(exist_ok=False)
    deck=runtime/'flow.i';deck.write_bytes(Path(control['deck']).read_bytes())
    assert sha(deck)==plan['bindings'][control['deck']]
    capture_path=E/(plan['captured_state']+'.json')
    params.update(name=args.name,native_restart_receipt_sha256=sha(capture_path),
        native_checkpoint_files_sha256=native['immutable_checkpoint_files_sha256'],
        captured_native_checkpoint_receipt=str(native_path),
        captured_native_checkpoint_receipt_sha256=sha(native_path),
        captured_native_replay_diagnostic=True,time_grid_control=True,time_grid_factor=args.factor,
        time_grid_plan=str(paths[0]),time_grid_plan_sha256=sha(paths[0]),
        time_grid_input_check=str(paths[1]),time_grid_input_check_sha256=sha(paths[1]),
        mpi_entrypoint_source=str(Path(__file__).resolve()))
    manifest=dict(scope=__doc__,parameters=params,source_plan=str(paths[0]),
        source_plan_sha256=sha(paths[0]),deck=str(deck),deck_sha256=sha(deck),
        native_state_qualification=str(qualification_path),
        native_state_qualification_sha256=sha(qualification_path))
    (runtime/'input-control.json').write_text(json.dumps(manifest,indent=2)+'\n')
    mpi_case_runner.RANKS=params['mpi_ranks']
    mpi_case_runner.run(app,deck,Path('build/reference-model')/args.name,runtime,args.name,params)
    for path,h in native['immutable_checkpoint_files_sha256'].items():assert sha(path)==h,path


if __name__=='__main__':
    main()
