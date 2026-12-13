"""Replay the saved physical-water interval0.25–0.30 from a copied native state.

The parent application timed out later. Its immutable accepted history has
passed the physical gates. This diagnostic qualifies neither that parent's
completion nor native recovery before the field and work checks pass.
"""
from pathlib import Path
import argparse
import copy
import json
import os
import shutil
import subprocess
import sys
import types

import mpi_case_runner as runner
from accepted_history_snapshot import require_closed_history_data,sha
from continue_audited_compliant_water import restart_input


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute',action='store_true');a=parser.parse_args()
    E=Path('validation/evidence/reference-model')
    snapshot_case='localwell-n48-moving-boundary-water-through0p3-r1'
    source_case='localwell-n48-moving-boundary-water-t1-r1'
    name='localwell-n48-moving-native-overlap0p25-0p30-r1'
    runtime=Path('.agent-runtime/reference-model')/name
    control=E/(name+'-input-r1.json')
    snapshot_path=E/(snapshot_case+'.json');snapshot=json.loads(snapshot_path.read_text())
    assert require_closed_history_data(snapshot) and snapshot['accepted_history_snapshot']
    qualification_path=E/(snapshot_case+'-audits-r1.json')
    qualification=json.loads(qualification_path.read_text());assert qualification['passed']
    for result in [snapshot,qualification]:
        for p,h in result['bindings'].items():assert sha(p)==h,p
    source_path=E/(source_case+'.json');source=json.loads(source_path.read_text())
    assert source['exit_code']==124 and source['all_ranks_library_verified']
    assert source['library_sha256']==snapshot['library_sha256']
    p=copy.deepcopy(source['parameters'])
    assert p['gas']==0 and p['mpi_ranks']==1 and p['beta_s']==1/p['material']['K_s']
    app=Path(p['app']).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library)==snapshot['library_sha256']
    original=Path(source['command'][source['command'].index('-i')+1])
    assert sha(original)==source['input_sha256']
    if not a.execute:
        assert not control.exists();runtime.mkdir(exist_ok=False)
        cpdir=Path('build/reference-model')/(source_case+'_cp')
        roots=[cpdir/'0005-mesh.cpa.gz',cpdir/'0005-restart-0.rd']
        assert all(root.is_dir() for root in roots)
        hashes={str(q):sha(q) for root in roots for q in root.rglob('*') if q.is_file()}
        assert hashes
        target=runtime/'native-step5';target.mkdir()
        for root in roots:shutil.copytree(root,target/root.name)
        copied={str(q):sha(q) for q in target.rglob('*') if q.is_file()}
        assert all(sha(q)==h==sha(target/Path(q).relative_to(cpdir)) for q,h in hashes.items())
        checkpoint=(target/'0005').resolve();mesh=(target/'0005-mesh.cpa.gz').resolve()
        text=restart_input(original.read_text(),mesh,str(checkpoint),.25,.30,False)
        deck=runtime/'flow.i';deck.write_text(text)
        p.update(name=name,start_time=.25,end=.30,native_restart_from=snapshot_case,
            native_restart_receipt_sha256=sha(snapshot_path),
            native_checkpoint_source_step=5,native_checkpoint_expected_initial_time=.25,
            native_checkpoint_base=str(checkpoint),native_checkpoint_mesh=str(mesh),
            native_checkpoint_files_sha256=copied,native_checkpoint_output=True,
            captured_native_replay_diagnostic=True,native_restart_qualified=False,
            parent_application_exit_code=124,mpi_entrypoint_source=str(Path(__file__).resolve()))
        paths=[Path(__file__),snapshot_path,qualification_path,source_path,original,deck,
               Path('validation/reference_model/continue_audited_compliant_water.py'),library,*map(Path,copied)]
        result=dict(scope=__doc__,input_prepared=True,application_executed=False,
            parameters=p,deck=str(deck),deck_sha256=sha(deck),library_sha256=sha(library),
            immutable_native_checkpoint_files=copied,original_checkpoint_files=hashes,
            expected_source_state_indices=[5,6],expected_times=[.25,.30],
            wall_cap_seconds=900,ranks=1,affinity=[14],
            required_field_gate=5e-11,native_state_qualified=False,
            physical_gates='Same independent domain, phase/cell mass, nodal damage, aggregate and fluid work gates after field overlap',
            bindings={str(q):sha(q) for q in paths})
        control.write_text(json.dumps(result,indent=2)+'\n');print(control)
        return
    config=json.loads(control.read_text())
    for q,h in config['bindings'].items():assert sha(q)==h,q
    assert not (E/(name+'.json')).exists()
    os.sched_setaffinity(0,{14});os.nice(10)
    launcher=Path(sys.prefix)/'bin/mpiexec'
    assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher),'--version'],text=True)
    def launch(command,**kwargs):
        command[:]=['/usr/bin/timeout','900',str(launcher),'--bind-to','none',*command[1:]]
        return subprocess.Popen(command,**kwargs)
    runner.RANKS=1;runner.subprocess=types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
    runner.run(app,Path(config['deck']),Path('build/reference-model')/name,runtime,name,config['parameters'])
    assert all(sha(q)==h for q,h in config['immutable_native_checkpoint_files'].items())
    assert all(sha(q)==h for q,h in config['original_checkpoint_files'].items())


if __name__=='__main__':
    main()
