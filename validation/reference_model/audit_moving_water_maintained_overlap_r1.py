"""Qualify the tested maintained-app overlap with the original physical ledgers."""
from pathlib import Path
import json,os,subprocess,sys,time,traceback
from mpi_case_runner import sha


def checked(path):
    r=json.loads(Path(path).read_text())
    for p,h in r['bindings'].items():assert sha(p)==h,p
    return r


def main():
    E=Path('validation/evidence/reference-model');D=Path('.agent-runtime/detached-launches')
    case='localwell-moving-water-maintained-overlap-r1'
    execution=E/(case+'.json');run=checked(execution)
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and run['library_unchanged']
    assert len(run['history'])==2
    parent=E/'localwell-moving-water-through1s-qualified-chain-r1.json';assert checked(parent)['passed']
    state_path=D/(case+'-audit-state.json');output=E/(case+'-audit-pipeline-r1.json')
    assert not state_path.exists() and not output.exists()
    os.sched_setaffinity(0,{0});os.nice(15)
    state=dict(stage='starting',case=case,passed=False,stages=[],started_unix=time.time(),
               physical_propagation_verified=False,opening_resolution_verified=False)
    source_provenance=E/'moving-water-maintained-transfer-source-provenance-r1.json';assert checked(source_provenance)['passed']
    paths=[Path(__file__),execution,parent,source_provenance]
    def save():
        state['observed_unix']=time.time();tmp=state_path.with_suffix('.tmp');tmp.write_text(json.dumps(state,indent=2)+'\n');tmp.replace(state_path)
    def execute(label,script,args,allowed=(0,)):
        state['stage']=label;save();command=[sys.executable,'validation/reference_model/run_audit_on_assigned_cpu.py','--cpu','0','validation/reference_model/'+script,*args]
        log=D/(case+'-'+label+'-audit.log');paths.append(log)
        with log.open('x') as stream:
            child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
            state['child']=dict(pid=child.pid,birth_ticks=int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19]),command=command);save();code=child.wait()
        state.pop('child');state['stages'].append(dict(label=label,exit_code=code,command=command));save();assert code in allowed,(label,code)
    try:
        execute('field-parity','verify_moving_water_maintained_overlap_fields_r1.py',[])
        field=E/(case+'-field-gate-r1.json');assert checked(field)['passed'];paths.append(field)
        domain=case+'-domain-r1';mass=case+'-mass-r1';raw=case+'-raw-mechanical-r1';ledger=case+'-damage-ledger-r1';mechanical=case+'-mechanical-r1';fluid=case+'-fluid-work-r1';combined=case+'-fluid-constraint-work-r1'
        execute('domain','audit_qualified_compliant_domain.py',[case,'--name',domain])
        execute('mass','audit_batched_compliant_mass_r2.py',[case,'--name',mass])
        execute('raw-mechanical','audit_scalar_root_batched_mechanical.py',[case,'--name',raw],(0,1))
        assert checked(E/(raw+'.json'))['case']==case
        execute('damage-ledger','measure_damage_bound_work_r2.py',[case,'--mechanical',raw,'--states','1','--name',ledger])
        assert checked(E/(ledger+'.json'))['normal_cone_ledger_passed']
        execute('mechanical','audit_moving_boundary_pressure_gradient_mechanical.py',[case,'--raw-mechanical',raw,'--nodal-ledger',ledger,'--domain-gate',domain,'--pressure-reader-qualification','intrinsic-pressure-compiled-work-pairing-r1','--name',mechanical])
        execute('fluid','audit_moving_boundary_pressure_gradient_fluid.py',[case,'--mechanical',mechanical,'--domain-gate',domain,'--name',fluid])
        execute('fluid-constraint-work','audit_fluid_damage_constraint_work.py',[case,'--fluid',fluid,'--mechanical',mechanical,'--name',combined])
        reports=[E/(s+'.json') for s in [domain,mass,ledger,mechanical,fluid,combined]]
        for path in reports:
            r=checked(path);assert r.get('passed') or r.get('normal_cone_ledger_passed'),path
        work=checked(E/(mechanical+'.json'));assert work['relative_work_gate']==2e-6 and work['moving_boundary_check']['zero_relative_boundary_verified']
        assert work['actual_pressure_gradient_operator_audited'] and work['damage_normal_cone_work_accounted']
        cpdir=Path('build/reference-model')/(case+'_cp');meshes=sorted(cpdir.glob('*-mesh.cpa.gz'),key=lambda p:int(p.name.split('-')[0]));assert meshes
        mesh=meshes[-1];prefix=mesh.name.removesuffix('-mesh.cpa.gz');groups=list(cpdir.glob(prefix+'-*'));assert len(groups)==2
        native={str(p):sha(p) for root in groups for p in root.rglob('*') if p.is_file()};assert native
        qualification=E/(case+'-native-qualified-r1.json');assert not qualification.exists();paths += [*reports,*map(Path,native)]
        qualification.write_text(json.dumps(dict(scope=__doc__,passed=True,case=case,native_state_and_tested_overlap_qualified=True,
            qualified_interval=checked(field)['overlap_times'],qualified_time=1.,qualified_checkpoint_base=str((cpdir/prefix).resolve()),qualified_checkpoint_mesh=str(mesh.resolve()),qualified_checkpoint_files_sha256=native,
            separate_mass_damage_domain_and_work_verified=True,physical_tolerances_unchanged=True,
            actual_native_source_provenance=str(source_provenance),inherited_native_parameter_flags_are_not_current_transfer_authority=True,
            physical_propagation_verified=False,opening_resolution_verified=False,canonical_manuscript_changed=False,
            bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
        state.update(stage='maintained_app_overlap_physically_qualified',passed=True,qualification=str(qualification));paths.append(qualification)
    except Exception as error:state.update(stage='stopped_for_inspection',error=repr(error),traceback=traceback.format_exc())
    finally:
        save();paths.append(state_path);output.write_text(json.dumps(dict(state,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(output,state['passed'],flush=True)


if __name__=='__main__':main()
