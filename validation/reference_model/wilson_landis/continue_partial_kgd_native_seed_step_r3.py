"""Resume a qualified partial KGD history after an incomplete resource-limited increment.

Derived from the same-rank native continuation driver. Require a terminal
source certificate, import accepted fields only, and reset only the initial
adaptive increment. The finite material, physical rows, nonlinear tolerances
and subsequent adaptive controls remain unchanged.
"""
from pathlib import Path
import argparse,copy,json,math,os,re,resource,shutil,subprocess,sys,types
import numpy as np
from netCDF4 import Dataset
from compare_joint_startup_scales import section
from run_kgd_exodus_zero_control_r1 import equal
from verify_kgd_bracket_prefix import checked,sha
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def qualified_suite(E,case):
    path=E/(case+'-constraint-audits-r3-execution.json');suite=checked(path)
    assert suite['case']==case and suite['passed'] and suite['physical_tolerances_unchanged']
    assert {row['label'] for row in suite['stages']}=={'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
    paths=[path]
    for row in suite['stages']:
        gate=checked(row['receipt']);assert row['exit_code']==0 and gate['passed'] and gate['case']==case
        paths.append(Path(row['receipt']))
    return paths


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source');parser.add_argument('--native-readback',required=True)
    parser.add_argument('--unloaded-reference',required=True);parser.add_argument('--name',required=True)
    parser.add_argument('--comparison-end',type=float,required=True)
    parser.add_argument('--cpus',type=int,nargs='+',required=True)
    parser.add_argument('--terminal-proof',required=True)
    parser.add_argument('--initial-normalized-dt',type=float,required=True)
    parser.add_argument('--wall-seconds',type=int,default=14400);parser.add_argument('--execute',action='store_true')
    args=parser.parse_args();E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis')
    source_path=E/(args.source+'.json');source=checked(source_path)
    assert source['exit_code']==0 and source['all_ranks_library_verified'] and source['library_unchanged']
    p=copy.deepcopy(source['parameters']);assert p['stage']=='coupled_loading'
    assert p['beta_s']==p['water_bulk']==0 and p['nl_abs_tol']==1e-12
    assert p['material_interface']=='one_solid_s_g_w' and p['regime']=='toughness'
    assert p['printed_trace'] and p['apparent_viscosity_geometry']=='source_Q1_vertex_reconstruction'
    cpus=args.cpus;assert len(set(cpus))==len(cpus)==p['mpi_ranks']==4
    paths=[Path(__file__),source_path,*qualified_suite(E,args.source)]
    terminal_path=Path(args.terminal_proof);terminal=checked(terminal_path)
    assert terminal['passed'] and terminal['qualified_case']==args.source
    assert terminal['source_owner_and_previous_MPI_workers_terminal']
    assert terminal['all_source_saved_states_equal_qualified_prefix']
    assert args.initial_normalized_dt==terminal['recovery_initial_normalized_increment']
    assert 0<args.initial_normalized_dt<terminal['incomplete_normalized_increment']
    paths.append(terminal_path)
    native_path=E/(args.native_readback+'.json');native=checked(native_path)
    assert native['case']==args.source and native['exit_code']==0
    assert native['exact_native_replay_verified'] and native['all_ranks_library_verified']
    checkpoint=Path(native['command'][native['command'].index('--recover')+1]).resolve()
    if 'native_checkpoint_path' in source:
        assert Path(source['native_checkpoint_path']).resolve()==checkpoint
    assert checkpoint.name==terminal['native_checkpoint_counter']
    app=Path(p['app']).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library)==source['library_sha256']
    assert Path(native['command'][native['command'].index('--n-threads=1')-1]).resolve()==app
    field=B/(args.source+'.e');assert sha(field)==source['bindings'][str(field)]
    reference_path=E/(args.unloaded_reference+'.json');reference=checked(reference_path)
    assert reference['exit_code']==0 and reference['all_ranks_library_verified']
    assert reference['library_sha256']==source['library_sha256']
    paths += [native_path,reference_path,*qualified_suite(E,args.unloaded_reference)]
    reference_field=B/(args.unloaded_reference+'.e');assert sha(reference_field)==reference['bindings'][str(reference_field)]
    initial_case=p['restart_from'];initial_path=E/(initial_case+'.json');initial=checked(initial_path)
    assert initial['passed'] and initial['all_arrays_and_masks_exact'] and initial['source_is_qualified']
    assert initial['selected_state_case']==initial_case
    with Dataset(field) as f,Dataset(reference_field) as ref,Dataset(B/(initial_case+'.e')) as loaded:
        times=np.asarray(f['time_whole'][:],float)
        assert len(times)>=2 and times[0]>0 and times[-1]==p['end'] and np.all(np.diff(times)>0)
        assert len(loaded['time_whole'])==1 and float(loaded['time_whole'][0])==times[0]
        assert float(ref['time_whole'][0])==0
        for variable in ['coordx','coordy','connect1']:
            np.testing.assert_array_equal(f[variable][:],ref[variable][:])
            np.testing.assert_array_equal(f[variable][:],loaded[variable][:])
    original=Path(source['command'][source['command'].index('-i')+1]);assert sha(original)==source['input_sha256']
    target=args.comparison_end*p['time_scale'];assert target>times[-1] and args.wall_seconds>0
    name=args.name;root=Path('.agent-runtime/reference-model/wilson-landis')/name
    configuration=E/(name+'-input.json');target_field=B/(name+'.e')
    if not args.execute:
        assert not configuration.exists() and not root.exists() and not target_field.exists()
        before=original.read_text();old_executioner=section(before,'Executioner')
        assert 'type = SimplePredictor' in old_executioner and 'KGDSavedStatePredictor' not in before
        assert 'type = IterationAdaptiveDT' in old_executioner
        assert '    brinkman_shear = wilson_landis_flux_gradient\n' in before
        text=re.sub(r'^  num_steps = .*\n','',before,flags=re.M)
        for key,value in [('start_time',float(times[-1])),('end_time',target)]:
            text,count=re.subn(r'^  '+key+r' = .*$', '  '+key+' = '+repr(value),text,flags=re.M);assert count==1
        text,count=re.subn(r'^    reset_dt = (?:true|false)$','    reset_dt = true',text,flags=re.M);assert count==1
        old_clock=re.search(r'^  timestep_tolerance = (.*)$',old_executioner,re.M)
        assert old_clock
        clock=max(float(old_clock[1]),16*math.ulp(max(1.,abs(target))))
        assert clock/p['time_scale'] < 1e-12
        text,count=re.subn(r'^  timestep_tolerance = .*$', '  timestep_tolerance = '+repr(clock),text,flags=re.M);assert count==1
        def unchanged_controls(block):return re.sub(r'^\s*(?:start_time|end_time|num_steps|reset_dt|timestep_tolerance) = .*\n','',block,flags=re.M)
        assert unchanged_controls(old_executioner)==unchanged_controls(section(text,'Executioner'))
        initial_dt=args.initial_normalized_dt*p['time_scale']
        old_dt=re.search(r'^    dt = .*$',text,re.M);assert old_dt
        prior_dt_line=old_dt[0]
        text,count=re.subn(r'^    dt = .*$', '    dt = '+repr(initial_dt),text,flags=re.M);assert count==1
        restored=re.sub(r'^    dt = .*$',prior_dt_line,section(text,'Executioner'),flags=re.M)
        assert unchanged_controls(restored)==unchanged_controls(old_executioner)
        for title in ['Problem','Mesh','Variables','AuxVariables','ICs','Materials','Kernels','DGKernels','BCs','Bounds','ScalarKernels','DiracKernels','UserObjects','AuxKernels','Functions','Postprocessors','Dampers','Outputs']:
            assert section(before,title)==section(text,title),title
        groups=list(checkpoint.parent.glob(checkpoint.name+'-*'))
        assert {group.name for group in groups}=={checkpoint.name+'-mesh.cpa.gz',*[checkpoint.name+f'-restart-{i}.rd' for i in range(len(cpus))]}
        files=[item for group in groups for item in group.rglob('*') if item.is_file()];assert files
        assert shutil.disk_usage('.').free>field.stat().st_size+sum(item.stat().st_size for item in files)+2*1024**3
        archive=Path('.archive')/(name+'-native-source');archive.mkdir(exist_ok=False)
        frozen={}
        for item in files:
            destination=archive/item.relative_to(checkpoint.parent);destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(item,destination);assert sha(destination)==sha(item);frozen[str(destination)]=sha(destination)
        root.mkdir();deck=root/'flow.i';deck.write_text(text)
        p.update(name=name,start=float(times[-1]),end=target,native_recovery_from=args.source,
            native_recovery_used=True,native_checkpoint_recovery_used=True,
            native_recovery_inherited_frames=len(times),inherited_saved_states=len(times),
            native_recovery_inherited_final_time=float(times[-1]),new_physical_prediction=True,
            unloaded_profile_reference_case=args.unloaded_reference,unloaded_profile_reference_state=0,
            requested_rank_cpus=cpus,fresh_Exodus_initialization=False,known_target_guess_only=False,
            timestep_tolerance=clock,endpoint_clock_rule='max(existing tolerance,16 ULP of target)',
            initial_recovery_dt=initial_dt,initial_recovery_normalized_dt=args.initial_normalized_dt,
            adaptive_initial_increment_reseeded=True,
            temporal_accuracy_qualified=False,full_KGD_agreement_verified=False)
        clock_control=E/'KGD-late-time-sync-floor-r1.json'
        assert checked(clock_control)['passed']
        paths += [original,field,reference_field,initial_path,B/(initial_case+'.e'),deck,clock_control,*map(Path,frozen)]
        configuration.write_text(json.dumps(dict(scope=__doc__,parameters=p,deck=str(deck),cpus=cpus,
            checkpoint=str((archive/checkpoint.name).resolve()),source_native_checkpoint=str(checkpoint),
            source_native_counter_is_explicit=True,preseed_exodus_source=str(field),preseed_exodus_sha256=sha(field),
            inherited_output_records=len(times),wall_budget_seconds=args.wall_seconds,
            original_material_rows_nonlinear_and_physical_tolerances_unchanged=True,
            adaptive_state_not_reset=False,only_initial_increment_reseeded=True,
            accepted_fields_unchanged_by_reseeding=True,native_output_history_is_partial=True,
            endpoint_clock_control='max(existing tolerance,16 ULP of target)',
            endpoint_clock_control_evidence='validation/evidence/reference-model/KGD-late-time-sync-floor-r1.json',
            source_all_six_audits_and_exact_native_decode_verified=True,
            unloaded_reference_verified=True,application_executed=False,
            bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
        print(configuration,flush=True);return
    config=checked(configuration);assert config['parameters']['end']==target and config['cpus']==cpus
    p=copy.deepcopy(config['parameters']);assert not target_field.exists() and not (E/(name+'.json')).exists()
    os.sched_setaffinity(0,set(cpus));popen=subprocess.Popen;real_descendants=runner.descendants;pinned={}
    def descendants(pid):
        result=real_descendants(pid)
        for child in result:
            if str(child) in pinned:continue
            try:
                proc=Path('/proc',str(child))
                if 'libfour_phase_fracture-opt.so.' not in (proc/'maps').read_text():continue
                rank=int(next(row.split(b'=',1)[1] for row in (proc/'environ').read_bytes().split(b'\0') if row.startswith(b'OMPI_COMM_WORLD_RANK=')))
                for task in (proc/'task').iterdir():os.sched_setaffinity(int(task.name),{cpus[rank]})
                pinned[str(child)]=dict(rank=rank,cpu=cpus[rank])
            except (OSError,StopIteration):pass
        return result
    def limit():resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
    def launch(command,**kwargs):
        assert command[0]=='mpiexec';command+=['--recover',config['checkpoint']]
        command[:]=['/usr/bin/timeout','--signal=TERM','--kill-after=10s',str(config['wall_budget_seconds']),str(Path(sys.prefix)/'bin/mpiexec'),'--bind-to','none',*command[1:]]
        kwargs.update(preexec_fn=limit,start_new_session=True);return popen(command,**kwargs)
    runner.RANKS=len(cpus);runner.descendants=descendants;runner.subprocess=types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
    preseed=Path(config['preseed_exodus_source']);assert sha(preseed)==config['preseed_exodus_sha256']
    shutil.copy2(preseed,target_field)
    if preseed.with_suffix('.csv').exists():shutil.copy2(preseed.with_suffix('.csv'),target_field.with_suffix('.csv'))
    p.update(physical_case_manifest=str(configuration),mpi_entrypoint_source=str(Path(__file__)))
    try:runner.run(app,Path(config['deck']),B/name,root,name,p)
    except RuntimeError:pass
    receipt=E/(name+'.json');result=checked(receipt)
    with Dataset(preseed) as a,Dataset(target_field) as b:
        count=len(a['time_whole']);assert count==config['inherited_output_records']
        result['inherited_saved_output_prefix_exact']=all(equal(variable[:],b[key][:count]) for key,variable in a.variables.items() if 'time_step' in variable.dimensions)
        result.update(accepted_saved_states=len(b['time_whole']),saved_endpoint=float(b['time_whole'][-1]))
    result.update(rank_cpu_placements=pinned,all_requested_rank_cpus_observed=len(pinned)==len(cpus),declared_wall_limit_seconds=config['wall_budget_seconds'],timeout_exit_observed=result['exit_code']==124)
    checkpoints=sorted((B/(name+'_cp')).glob('*-mesh.cpa.gz'))
    if checkpoints:result['native_checkpoint_path']=str(checkpoints[-1].with_name(checkpoints[-1].name.split('-mesh')[0]).resolve())
    receipt.write_text(json.dumps(result,indent=2)+'\n')
    assert result['exit_code']==0 and result['all_ranks_library_verified'] and result['all_requested_rank_cpus_observed']
    assert result['inherited_saved_output_prefix_exact'] and abs(result['saved_endpoint']-target)<1e-9
    print(receipt,flush=True)
if __name__=='__main__':main()
