"""Audit a closed accepted moving-wall snapshot without claiming source completion."""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
import time
import traceback

from accepted_history_snapshot import require_closed_history_data,sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');args=parser.parse_args();case=args.case
    E=Path('validation/evidence/reference-model');D=Path('.agent-runtime/detached-launches')
    source=E/(case+'.json');run=json.loads(source.read_text())
    assert run['accepted_history_snapshot'] and require_closed_history_data(run)
    assert run['parameters']['moving_boundary_counterfactual']
    output=E/(case+'-audit-pipeline-r1.json');state_path=D/(case+'-audit-state.json')
    assert not output.exists() and not state_path.exists()
    os.sched_setaffinity(0,{14});os.nice(10)
    state=dict(stage='starting',case=case,passed=False,stages=[],started_unix=time.time(),
        source_application_exit_code=run['source_application_exit_code'],source_run_completion_verified=False,
        physical_opening_resolution_verified=False)
    def save():
        state['observed_unix']=time.time();temporary=state_path.with_suffix('.tmp')
        temporary.write_text(json.dumps(state,indent=2)+'\n');temporary.replace(state_path)
    def execute(label,script,arguments,allowed=(0,)):
        state['stage']=label;save()
        command=[sys.executable,'validation/reference_model/'+script,*arguments]
        with (D/(case+'-'+label+'-audit.log')).open('x') as log:
            child=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,
                env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
            state['child']=dict(pid=child.pid,birth_ticks=int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19]),command=command)
            save();code=child.wait()
        state.pop('child');state['stages'].append(dict(label=label,exit_code=code,command=command));save()
        assert code in allowed,(label,code)
    try:
        transfer=case+'-transfer-r1';domain=case+'-domain-r1';mass=case+'-mass-r1'
        raw=case+'-raw-mechanical-r1';ledger=case+'-damage-ledger-r1'
        mechanical=case+'-mechanical-r1';fluid=case+'-fluid-work-r1';combined=case+'-fluid-constraint-work-r1'
        execute('transfer','verify_prepared_intrinsic_snapshot_transfer.py',[case,'--require-exact-seed','--name',transfer])
        execute('domain','audit_accepted_history_domain.py',[case,'--name',domain])
        execute('mass','audit_batched_compliant_mass_r2.py',[case,'--name',mass])
        execute('raw-mechanical','audit_scalar_root_batched_mechanical.py',[case,'--name',raw],(0,1))
        assert json.loads((E/(raw+'.json')).read_text())['case']==case
        execute('damage-ledger','measure_damage_bound_work_r2.py',[case,'--mechanical',raw,
            '--states',*[str(k) for k in range(1,len(run['history']))],'--name',ledger],(0,1))
        if not json.loads((E/(ledger+'.json')).read_text())['normal_cone_ledger_passed']:
            qualified=case+'-stationary-damage-ledger-r2'
            execute('stationary-ledger','qualify_stationary_snapshot_damage_ledger_r2.py',[case,'--ledger',ledger,
                '--equilibrium','localwell-n48-traction-free-preparation-r1-equilibrium-r2',
                '--transfer',transfer,'--name',qualified]);ledger=qualified
        execute('mechanical','audit_moving_boundary_pressure_gradient_mechanical_snapshot.py',[case,
            '--raw-mechanical',raw,'--nodal-ledger',ledger,'--domain-gate',domain,
            '--pressure-reader-qualification','intrinsic-pressure-compiled-work-pairing-r1','--name',mechanical])
        execute('fluid','audit_moving_boundary_pressure_gradient_fluid_snapshot.py',[case,'--mechanical',mechanical,
            '--domain-gate',domain,'--name',fluid])
        execute('fluid-constraint-work','audit_fluid_damage_constraint_work.py',[case,'--fluid',fluid,
            '--mechanical',mechanical,'--name',combined])
        reports=[E/(n+'.json') for n in [transfer,domain,mass,ledger,mechanical,fluid,combined]]
        for p in reports:
            r=json.loads(p.read_text());assert r.get('passed') or r.get('normal_cone_ledger_passed'),p
            assert all(sha(q)==h for q,h in r['bindings'].items()),p
        qualification=E/(case+'-audits-r1.json');assert not qualification.exists()
        qualification.write_text(json.dumps(dict(scope=__doc__,case=case,passed=True,
            accepted_history_snapshot=True,source_application_exit_code=run['source_application_exit_code'],
            full_source_run_completion_verified=False,last_qualified_time_seconds=float(run['history'][-1]['time']),
            original_planned_end_seconds=run['parameters']['source_planned_end'],
            physical_propagation_verified=False,physical_opening_resolution_verified=False,
            bindings={str(p):sha(p) for p in [Path(__file__),source,*reports,E/(raw+'.json')]}),indent=2)+'\n')
        execute('tips','measure_advected_straight_ridge_tips.py',[case,'--name',case+'-tips-r1',
            '--domain-gate',domain,'--straight-horizontal-symmetry'])
        state.update(stage='accepted_prefix_audits_and_tip_measurement_completed',passed=True)
    except Exception as error:
        state.update(stage='stopped_for_inspection',error=repr(error),traceback=traceback.format_exc())
    finally:
        save();paths=[Path(__file__),source,state_path]
        for p in [E/(case+'-audits-r1.json'),E/(case+'-tips-r1.json')]:
            if p.exists():paths.append(p)
        output.write_text(json.dumps(dict(state,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')


if __name__=='__main__':
    main()
