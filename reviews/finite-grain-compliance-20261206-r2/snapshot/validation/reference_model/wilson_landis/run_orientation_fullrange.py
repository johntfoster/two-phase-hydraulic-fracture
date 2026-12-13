"""Run the full published aperture range for the recorded finite-strip fixture.

This is a finite-reservoir counterpart with explicitly unresolved source mesh
and domain matching. Do not identify it as the published geometry.
"""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import time

COHORT = Path('.agent-runtime/orientation-fullrange-cohort-v1')
EVIDENCE = Path('validation/evidence/reference-model')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    manifest = json.loads((COHORT/'manifest.json').read_text())
    def verify():
        assert all(digest(COHORT/p)==sha for p,sha in manifest['files'].items())
    verify()
    plan_path = EVIDENCE/'orientation-fullrange-v1-staging.json'
    plan = json.loads(plan_path.read_text())
    assert plan['cohort_manifest_sha256']==digest(COHORT/'manifest.json')
    regression = EVIDENCE/'batched-orientation-auditor-regression-r2.json'
    assert digest(regression)==plan['auditor_regression_sha256']
    regression_data = json.loads(regression.read_text())
    for source,expected in regression_data['bindings'].items():
        if source.endswith(('verify_orientation_batched.py','verify_orientation.py','verify_fracture_transport.py')):
            assert digest(COHORT/source)==expected
    app = Path('.agent-runtime/wide-storage-cohort/moose_app/four_phase_fracture-opt').resolve()
    library = app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert digest(library)==plan['library_sha256']
    folder = COHORT/'validation/reference_model/wilson_landis'
    state = Path('.agent-runtime/orientation-fullrange-v1-study-state.json')
    completed=[]
    def record(status,**extra):
        state.write_text(json.dumps(dict(status=status,pid=os.getpid(),completed=completed,
            plan_sha256=digest(plan_path),updated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),**extra),indent=2)+'\n')
    prerequisite = Path('.agent-runtime/orientation-localization-v2-study-state.json')
    while True:
        data = json.loads(prerequisite.read_text())
        proc = Path('/proc')/str(data['pid'])
        alive = proc.exists() and proc.joinpath('stat').read_text().split(') ',1)[1].split()[0]!='Z'
        if data['status']=='completed_six_audited_localization_cases' and not alive: break
        if not alive:
            record('terminal_prerequisite_incomplete',prerequisite_state=data);return
        assert proc.joinpath('stat').read_text().split(') ',1)[1].split()[19]=='45953411'
        record('verified_wait_for_localization_controller',controller_pid=data['pid'],controller_birth='45953411',current_case=data.get('case'))
        time.sleep(10)
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    def execute(command,name,phase,bind=False):
        log=Path('.agent-runtime')/(name+'-'+phase+'.log');maps={}
        with log.open('x') as stream:
            child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=env)
            record('running_'+phase,case=name,child_pid=child.pid,command=command,log=str(log))
            while child.poll() is None:
                if bind:
                    for proc in Path('/proc').glob('[0-9]*'):
                        try:
                            cmd=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                            if cmd[0]==str(app) and 'Outputs/file_base=build/reference-model/wilson-landis/orientation/'+name in cmd:
                                mapped={row.split()[-1] for row in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in row}
                                assert mapped=={str(library)}
                                maps[proc.name]={p:digest(p) for p in mapped}
                                (Path('.agent-runtime')/(name+'-actual-loader.json')).write_text(json.dumps(maps,indent=2)+'\n')
                        except (OSError,UnicodeError): pass
                time.sleep(.2)
        verify()
        if child.returncode or (bind and len(maps)!=1):
            record('terminal_'+phase+'_gate_failure',case=name,exit_code=child.returncode,captured_mappings=len(maps));return False
        return True
    for case in plan['cases']:
        name=case['name'];assert not (EVIDENCE/(name+'.json')).exists()
        while True:
            active=[]
            for proc in Path('/proc').glob('[0-9]*'):
                try:
                    cmd=proc.joinpath('cmdline').read_bytes().decode().split('\0')
                    status=proc.joinpath('stat').read_text().split(') ',1)[1].split()[0]
                    if cmd[0].endswith('/four_phase_fracture-opt') and status not in ['T','Z']:active.append(int(proc.name))
                except (OSError,UnicodeError): pass
            if len(active)+1<=17:break
            record('verified_wait_for_one_flow_worker',actual_active_worker_pids=active);time.sleep(10)
        command=['.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh','run','--',
            'python3',str(folder/'orientation.py'),'--name',name,'--p',str(case['p']),'--q',str(case['q']),
            '--opening',str(case['opening']),'--spacing','.25','--half-width','4','--repeat',str(case['repeat']),
            '--printed-trace','--app',str(app)]
        if not execute(command,name,'flow',True):return
        if not execute(['python3',str(folder/'verify_orientation_batched.py'),name],name,'mass-work'):return
        if not execute(['python3',str(folder/'measure_orientation_opening.py'),name,'--name',name+'-geometry'],name,'geometry'):return
        run=json.loads((EVIDENCE/(name+'.json')).read_text())
        assert run['library_sha256']==plan['library_sha256'] and run['library_unchanged_during_run']
        completed.append(name)
    record('completed_78_audited_fullrange_cases',scope=plan['scope'])


if __name__=='__main__':
    main()
