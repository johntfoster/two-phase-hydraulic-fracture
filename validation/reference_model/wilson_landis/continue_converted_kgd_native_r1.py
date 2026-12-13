"""Continue a physically qualified MPI conversion with the canonical app.

Recover the actual converted checkpoint and seed its actual partial output
history. Retain the finite material, published flow correction, adaptive
controller and original nonlinear and physical acceptance gates.
"""
from pathlib import Path
import argparse, copy, json, os, re, resource, shutil, subprocess, sys, types
from netCDF4 import Dataset
from compare_joint_startup_scales import section
from run_kgd_exodus_zero_control_r1 import equal
from verify_kgd_bracket_prefix import checked, sha
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('qualification'); parser.add_argument('--name',required=True)
    parser.add_argument('--comparison-end',type=float,required=True)
    parser.add_argument('--cpus',type=int,nargs='+',required=True)
    parser.add_argument('--wall-seconds',type=int,default=14400)
    parser.add_argument('--execute',action='store_true')
    args=parser.parse_args()
    E=Path('validation/evidence/reference-model'); B=Path('build/reference-model/wilson-landis')
    qualification_path=E/(args.qualification+'.json'); qualification=checked(qualification_path)
    assert qualification['passed'] and qualification['all_six_original_physical_checks_passed']
    assert qualification['physical_tolerances_unchanged']
    source_case=qualification['qualified_case']; source_path=E/(source_case+'.json'); source=checked(source_path)
    native_path=E/(qualification['canonical_native_readback']+'.json'); native=checked(native_path)
    assert native['exact_native_replay_verified'] and native['saved_guess_replaced_by_SimplePredictor']
    overlap_path=E/'KGD-four-rank-overlap-qualified-disposition-r1.json'
    assert checked(overlap_path)['passed']
    p=copy.deepcopy(source['parameters']); cpus=args.cpus
    assert p['mpi_ranks']==len(cpus)==len(set(cpus))==4
    assert p['beta_s']==p['water_bulk']==0 and p['nl_abs_tol']==1e-12
    assert p['material_interface']=='one_solid_s_g_w'
    assert p['regime']=='toughness' and p['apparent_viscosity_geometry']=='source_Q1_vertex_reconstruction'
    original=Path(source['command'][source['command'].index('-i')+1]); assert sha(original)==source['input_sha256']
    app=Path('moose_app/four_phase_fracture-opt').resolve(); library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(library)==native['target_library_sha256']==qualification['canonical_library_sha256']
    source_field=B/(source_case+'.e'); assert sha(source_field)==source['bindings'][str(source_field)]
    with Dataset(source_field) as f:
        times=f['time_whole'][:].tolist()
    assert len(times)==2 and times[-1]==p['end'] and times[0]>0
    target=args.comparison_end*p['time_scale']; assert target>times[-1]
    name=args.name; root=Path('.agent-runtime/reference-model/wilson-landis')/name
    config_path=E/(name+'-input.json'); field=B/(name+'.e')
    if not args.execute:
        assert not root.exists() and not config_path.exists() and not field.exists()
        before=original.read_text(); text=before.replace('type = KGDSavedStatePredictor','type = SimplePredictor')
        text=re.sub(r'^    source_(?:exodus|timestep) = .*\n','',text,flags=re.M)
        text,count=re.subn(r'^  num_steps = 1\n','',text,flags=re.M); assert count==1
        text,count=re.subn(r'^  start_time = .*$', '  start_time = '+repr(times[-1]),text,flags=re.M); assert count==1
        text,count=re.subn(r'^  end_time = .*$', '  end_time = '+repr(target),text,flags=re.M); assert count==1
        text,count=re.subn(r'^    reset_dt = true$', '    reset_dt = false',text,flags=re.M); assert count==1
        assert '    brinkman_shear = wilson_landis_flux_gradient\n' in text
        for title in ['Materials','Kernels','DGKernels','BCs','Bounds','ScalarKernels','DiracKernels','UserObjects','AuxKernels','Functions','Postprocessors','Dampers','Outputs']:
            assert section(before,title)==section(text,title),title
        # Restore the explicit changes and compare the entire executioner.
        restored=section(text,'Executioner')
        restored=restored.replace('type = SimplePredictor','type = KGDSavedStatePredictor')
        before_executioner=section(before,'Executioner')
        predictor_sources=''.join(re.findall(r'^    source_(?:exodus|timestep) = .*\n',before_executioner,re.M))
        restored=restored.replace('    type = KGDSavedStatePredictor\n','    type = KGDSavedStatePredictor\n'+predictor_sources)
        restored=restored.replace('[Executioner]\n','[Executioner]\n  num_steps = 1\n',1)
        for parameter in ['start_time','end_time']:
            original_line=re.search(r'^  '+parameter+r' = .*$',before_executioner,re.M)[0]
            restored=re.sub(r'^  '+parameter+r' = .*$',original_line,restored,flags=re.M)
        restored=restored.replace('    reset_dt = false','    reset_dt = true')
        assert sorted(restored.splitlines())==sorted(before_executioner.splitlines())
        checkpoint=Path(qualification['native_checkpoint_path']); groups=list(checkpoint.parent.glob(checkpoint.name+'-*'))
        assert len(groups)==1+len(cpus)
        files=[p for group in groups for p in group.rglob('*') if p.is_file()]; assert files
        archive=Path('.archive')/(name+'-native-source'); archive.mkdir(exist_ok=False)
        frozen={}
        for item in files:
            destination=archive/item.relative_to(checkpoint.parent);destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(item,destination); assert sha(item)==sha(destination);frozen[str(destination)]=sha(destination)
        root.mkdir(); deck=root/'flow.i'; deck.write_text(text)
        initial_path=E/(source_case+'-selected-initial-state-r1.json'); initial=checked(initial_path)
        assert initial['passed'] and initial['selected_time']==times[0]
        p.update(name=name,stage='coupled_loading',app=str(app),start=times[-1],end=target,
            restart_from=initial['selected_state_case'],native_recovery_from=source_case,
            native_recovery_used=True,fresh_Exodus_initialization=False,known_target_guess_only=False,
            new_physical_prediction=True,native_recovery_inherited_frames=2,
            native_recovery_inherited_final_time=times[-1],inherited_saved_states=2,
            audit_initial_reference_is_selected_source_state=True,
            unloaded_profile_reference_case=checked(E/(source_case+'-input.json'))['source_case'],
            unloaded_profile_reference_state=0,requested_rank_cpus=cpus,
            temporal_accuracy_qualified=False,full_KGD_agreement_verified=False)
        paths=[Path(__file__),qualification_path,source_path,native_path,overlap_path,original,source_field,initial_path,deck,*map(Path,frozen)]
        config_path.write_text(json.dumps(dict(scope=__doc__,parameters=p,deck=str(deck),cpus=cpus,
            checkpoint=str((archive/checkpoint.name).resolve()),wall_budget_seconds=args.wall_seconds,
            preseed_exodus_source=str(source_field),preseed_exodus_sha256=sha(source_field),
            original_physical_and_nonlinear_tolerances_unchanged=True,
            native_output_history_is_partial=True,unloaded_reference_required_for_profiles=True,
            bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
        print(config_path,flush=True);return
    config=checked(config_path); assert config['cpus']==cpus and config['parameters']['end']==target
    p=copy.deepcopy(config['parameters']); assert not field.exists() and not (E/(name+'.json')).exists()
    os.sched_setaffinity(0,set(cpus)); real_popen=subprocess.Popen; real_descendants=runner.descendants
    pinned={}
    def descendants(pid):
        result=real_descendants(pid)
        for child in result:
            if str(child) in pinned: continue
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
        assert command[0]=='mpiexec'; command+=['--recover',config['checkpoint']]
        command[:]=['/usr/bin/timeout','--signal=TERM','--kill-after=10s',str(config['wall_budget_seconds']),str(Path(sys.prefix)/'bin/mpiexec'),'--bind-to','none',*command[1:]]
        kwargs.update(preexec_fn=limit,start_new_session=True);return real_popen(command,**kwargs)
    runner.RANKS=4;runner.descendants=descendants;runner.subprocess=types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
    preseed=Path(config['preseed_exodus_source']);assert sha(preseed)==config['preseed_exodus_sha256']
    shutil.copy2(preseed,field)
    if preseed.with_suffix('.csv').exists():shutil.copy2(preseed.with_suffix('.csv'),field.with_suffix('.csv'))
    p.update(physical_case_manifest=str(config_path),mpi_entrypoint_source=str(Path(__file__)))
    try: runner.run(app,Path(config['deck']),B/name,root,name,p)
    except RuntimeError:pass
    receipt=E/(name+'.json'); result=checked(receipt)
    result.update(rank_cpu_placements=pinned,all_requested_rank_cpus_observed=len(pinned)==4)
    with Dataset(preseed) as a,Dataset(field) as b:
        result['inherited_saved_output_prefix_exact']=all(equal(variable[:],b[key][:2]) for key,variable in a.variables.items() if 'time_step' in variable.dimensions)
        result['accepted_saved_states']=len(b['time_whole']); result['saved_endpoint']=float(b['time_whole'][-1])
    checkpoints=sorted((B/(name+'_cp')).glob('*-mesh.cpa.gz'))
    if checkpoints:result['native_checkpoint_path']=str(checkpoints[-1].with_name(checkpoints[-1].name.split('-mesh')[0]).resolve())
    receipt.write_text(json.dumps(result,indent=2)+'\n')
    assert result['exit_code']==0 and result['all_ranks_library_verified'] and result['inherited_saved_output_prefix_exact']
    assert abs(result['saved_endpoint']-target)<1e-9
    print(receipt,flush=True)

if __name__=='__main__':main()
