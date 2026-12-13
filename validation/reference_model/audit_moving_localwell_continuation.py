"""Qualify the water continuation using verified native initialization and ledgers."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time
import traceback
from accepted_history_snapshot import sha


def checked(path):
    result=json.loads(Path(path).read_text())
    for p,h in result['bindings'].items():assert sha(p)==h,p
    return result


def main():
    E=Path('validation/evidence/reference-model');D=Path('.agent-runtime/detached-launches')
    case='localwell-n48-moving-water-native-to1-r1'
    run_path=E/(case+'.json');field_path=E/(case+'-initial-field-gate-r1.json')
    run=checked(run_path);field=checked(field_path)
    assert run['exit_code']==0 and run['all_ranks_library_verified']
    assert field['passed'] and field['case']==case and field['absolute_gate']==5e-11
    assert field['maximum_absolute_field_difference']<5e-11 and field['pressure_and_saturation_gauges_included']
    assert len(run['history'])>=2 and abs(float(run['history'][0]['time'])-.3)<1e-12
    assert abs(float(run['history'][-1]['time'])-1.)<1e-12
    assert float(run['history'][0]['time'])>run['parameters']['source_start_time']
    parent=E/(field['source']+'-native-qualified-r1.json');assert checked(parent)['passed']
    state_path=D/(case+'-audit-state.json');output=E/(case+'-audit-pipeline-r1.json')
    assert not state_path.exists() and not output.exists()
    os.sched_setaffinity(0,{14});os.nice(10)
    state=dict(stage='starting',case=case,passed=False,stages=[],started_unix=time.time(),
        parent_application_exit_code=124,continuation_application_exit_code=0,
        full_parent_completion_verified=False,physical_opening_resolution_verified=False)
    def save():
        state['observed_unix']=time.time();temp=state_path.with_suffix('.tmp')
        temp.write_text(json.dumps(state,indent=2)+'\n');temp.replace(state_path)
    def execute(label,script,arguments,allowed=(0,)):
        state['stage']=label;save()
        command=[sys.executable,'validation/reference_model/run_audit_on_assigned_cpu.py','--cpu','14',
                 'validation/reference_model/'+script,*arguments]
        with (D/(case+'-'+label+'-audit.log')).open('x') as log:
            child=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,
                env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
            state['child']=dict(pid=child.pid,birth_ticks=int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19]),command=command)
            save();code=child.wait()
        state.pop('child');state['stages'].append(dict(label=label,exit_code=code,command=command));save()
        assert code in allowed,(label,code)
    try:
        domain=case+'-domain-r1';mass=case+'-mass-r1';raw=case+'-raw-mechanical-r1'
        ledger=case+'-damage-ledger-r1';mechanical=case+'-mechanical-r1'
        fluid=case+'-fluid-work-r1';combined=case+'-fluid-constraint-work-r1'
        execute('domain','audit_qualified_compliant_domain.py',[case,'--name',domain])
        execute('mass','audit_batched_compliant_mass_r2.py',[case,'--name',mass])
        execute('raw-mechanical','audit_scalar_root_batched_mechanical.py',[case,'--name',raw],(0,1))
        assert checked(E/(raw+'.json'))['case']==case
        execute('damage-ledger','measure_damage_bound_work_r2.py',[case,'--mechanical',raw,'--states',*[str(k) for k in range(1,len(run['history']))],'--name',ledger])
        assert checked(E/(ledger+'.json'))['normal_cone_ledger_passed']
        execute('mechanical','audit_moving_boundary_pressure_gradient_mechanical.py',[case,
            '--raw-mechanical',raw,'--nodal-ledger',ledger,'--domain-gate',domain,
            '--pressure-reader-qualification','intrinsic-pressure-compiled-work-pairing-r1','--name',mechanical])
        execute('fluid','audit_moving_boundary_pressure_gradient_fluid.py',[case,
            '--mechanical',mechanical,'--domain-gate',domain,'--name',fluid])
        execute('fluid-constraint-work','audit_fluid_damage_constraint_work.py',[case,
            '--fluid',fluid,'--mechanical',mechanical,'--name',combined])
        reports=[E/(n+'.json') for n in [domain,mass,ledger,mechanical,fluid,combined]]
        for p in reports:
            r=checked(p);assert r.get('passed') or r.get('normal_cone_ledger_passed'),p
        work=checked(E/(mechanical+'.json'))
        assert work['relative_work_gate']==2e-6 and work['moving_boundary_check']['zero_relative_boundary_verified']
        assert work['actual_pressure_gradient_operator_audited'] and work['damage_normal_cone_work_accounted']
        cpdir=Path('build/reference-model')/(case+'_cp')
        meshes=sorted(cpdir.glob('*-mesh.cpa.gz'),key=lambda p:int(p.name.split('-')[0]));assert meshes
        mesh=meshes[-1];prefix=mesh.name.removesuffix('-mesh.cpa.gz')
        roots=list(cpdir.glob(prefix+'-*'));assert len(roots)==2 and all(p.is_dir() for p in roots)
        native={str(p):sha(p) for root in roots for p in root.rglob('*') if p.is_file()};assert native
        qualification=E/(case+'-native-qualified-r1.json');assert not qualification.exists()
        paths=[Path(__file__),Path('validation/reference_model/run_audit_on_assigned_cpu.py'),
               run_path,field_path,parent,*reports,*map(Path,native)]
        result=dict(scope=__doc__,passed=True,case=case,
            native_state_and_continuation_qualified=True,qualified_interval=[.30,1.],
            qualified_time=1.,qualified_checkpoint_base=str((cpdir/prefix).resolve()),
            qualified_checkpoint_mesh=str(mesh.resolve()),qualified_checkpoint_files_sha256=native,
            parent_application_exit_code=124,full_parent_completion_verified=False,
            continuation_application_exit_code=0,native_initial_fields_and_gauges_verified=True,
            separate_mass_damage_domain_and_work_verified=True,
            physical_opening_resolution_verified=False,physical_propagation_verified=False,
            bindings={str(p):sha(p) for p in paths})
        qualification.write_text(json.dumps(result,indent=2)+'\n')
        state.update(stage='native_continuation_and_endpoint_qualified',passed=True,qualification=str(qualification))
    except Exception as error:
        state.update(stage='stopped_for_inspection',error=repr(error),traceback=traceback.format_exc())
    finally:
        save();paths=[Path(__file__),run_path,field_path,state_path]
        p=E/(case+'-native-qualified-r1.json')
        if p.exists():paths.append(p)
        output.write_text(json.dumps(dict(state,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')


if __name__=='__main__':
    main()
