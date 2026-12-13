"""Apply the existing independent ledgers to one fresh pressure-work control.

Use the actual selected momentum pressure evaluation and the paired density-
weighted entropy fluxes. This is a small coupled implementation gate, not a
propagating-crack or opening-resolution validation.
"""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
import time
import traceback
from accepted_history_snapshot import sha


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case');p.add_argument('--evaluation',choices=['original','gradient'],required=True)
    p.add_argument('--pressure-pairing');p.add_argument('--cpu',type=int,required=True)
    a=p.parse_args();assert a.evaluation=='original' or a.pressure_pairing
    E=Path('validation/evidence/reference-model');D=Path('.agent-runtime/detached-launches')
    run_path=E/(a.case+'.json');run=json.loads(run_path.read_text())
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert abs(float(run['history'][-1]['time'])-run['parameters']['end'])<1e-12
    output=E/(a.case+'-audits-r1-execution.json');state_path=D/(a.case+'-audits-r1-state.json')
    assert not output.exists() and not state_path.exists()
    os.sched_setaffinity(0,{a.cpu});os.nice(10)
    state=dict(stage='starting',case=a.case,evaluation=a.evaluation,passed=False,stages=[],started_unix=time.time())
    def save():
        state['observed_unix']=time.time();tmp=state_path.with_suffix('.tmp');tmp.write_text(json.dumps(state,indent=2)+'\n');tmp.replace(state_path)
    def execute(label,script,args,gate='passed',raw=False):
        name=a.case+'-'+label+'-r1';path=E/(name+'.json');assert not path.exists()
        command=[sys.executable,'validation/reference_model/run_audit_on_assigned_cpu.py','--cpu',str(a.cpu),'validation/reference_model/'+script,*args,'--name',name]
        state['stage']=label;save()
        with (D/(a.case+'-'+label+'-audit.log')).open('x') as log:
            child=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
            state['active_child']=dict(pid=child.pid,birth_ticks=int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19]),command=command);save();code=child.wait()
        state.pop('active_child');state['stages'].append(dict(label=label,exit_code=code,receipt=str(path)));save()
        r=json.loads(path.read_text())
        if raw:assert code in [0,1] and r.get('records') and 'error' not in r
        else:assert code==0 and r[gate],(label,code)
        for q,h in r['bindings'].items():assert sha(q)==h,q
        return name,r
    try:
        execute('transfer','verify_prepared_intrinsic_transfer.py',[a.case,'--require-exact-boundary','--require-exact-seed'])
        domain,_=execute('domain','audit_qualified_compliant_domain.py',[a.case])
        execute('mass','audit_both_phase_compliant_mass.py',[a.case])
        raw,r=execute('mechanical','audit_scalar_root_batched_mechanical.py',[a.case],raw=True)
        ledger,_=execute('damage-ledger','measure_damage_bound_work_r2.py',[a.case,'--mechanical',raw,'--states',*[str(k) for k in range(1,len(r['records'])+1)]],gate='normal_cone_ledger_passed')
        args=[a.case,'--raw-mechanical',raw,'--nodal-ledger',ledger,'--domain-gate',domain]
        if a.evaluation=='gradient':args+=['--pressure-reader-qualification',a.pressure_pairing]
        mechanical,_=execute('constrained-work','audit_intrinsic_pressure_gradient_mechanical.py' if a.evaluation=='gradient' else 'audit_constrained_mechanical_work.py',args)
        fluid,_=execute('fluid-work','audit_intrinsic_pressure_gradient_fluid.py' if a.evaluation=='gradient' else 'audit_both_phase_fluid_work.py',[a.case,'--mechanical',mechanical,'--domain-gate',domain])
        execute('fluid-constraint-work','audit_fluid_damage_constraint_work.py',[a.case,'--fluid',fluid,'--mechanical',mechanical])
        state.update(stage='small_coupled_pressure_control_qualified',passed=True,physical_propagation_verified=False,physical_opening_resolution_verified=False)
    except Exception as error:
        state.update(stage='stopped_for_inspection',error=repr(error),traceback=traceback.format_exc())
    finally:
        save();paths=[Path(__file__),run_path,state_path]
        paths += [Path(r['receipt']) for r in state['stages'] if Path(r['receipt']).exists()]
        output.write_text(json.dumps(dict(state,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    assert state['passed']


if __name__=='__main__':main()
