"""Advance a converted native state without a supplied future-field guess.

Preserve its two audited output states. Use the canonical app, a zero-scale
ordinary predictor and one already audited reference interval. Require a fresh
zero-advance decode of the actual new deck before the nonlinear advance.
Physical audits and endpoint native decoding remain separate mandatory gates.
"""
from pathlib import Path
import argparse,copy,json,os,re,resource,shutil,subprocess,sys,time,types
import numpy as np
from netCDF4 import Dataset,chartostring
from compare_joint_startup_scales import section
from verify_kgd_bracket_prefix import checked,sha
from verify_unused_gradient_coupled_parity import read
from run_kgd_exodus_zero_control_r1 import equal
from replay_kgd_bracket_native import render
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mpi_case_runner as runner

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--plan',required=True);ap.add_argument('--execute',action='store_true');a=ap.parse_args()
    E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis');pp=Path(a.plan);plan=checked(pp);name=plan['case'];source_case=plan['source_case'];root=Path('.agent-runtime/reference-model/wilson-landis')/name;cp=E/(name+'-input.json')
    qp=Path(plan['source_qualification']);q=checked(qp);assert q['passed'] and q['all_six_original_physical_checks_passed']
    source_path=E/(source_case+'.json');source=checked(source_path);assert source['exit_code']==0 and source['all_ranks_library_verified'];p=copy.deepcopy(source['parameters'])
    assert p['mpi_ranks']==plan['mpi_ranks']==len(set(plan['cpus']))
    native_proof=E/(q['canonical_native_readback']+'.json');native=checked(native_proof);assert native['exact_native_replay_verified'] and native['target_library_sha256']==plan['target_library_sha256']
    source_field=B/(source_case+'.e');reference_path=E/(plan['reference_case']+'.json');reference=checked(reference_path);ref_field=B/(plan['reference_case']+'.e')
    assert reference['exit_code']==0 and checked(E/(plan['reference_case']+'-constraint-audits-r3-execution.json'))['passed']
    original=Path(source['command'][source['command'].index('-i')+1]);assert sha(original)==source['input_sha256']
    if not a.execute:
        assert not cp.exists() and not root.exists();root.mkdir()
        with Dataset(source_field) as f:times=np.asarray(f['time_whole'][:]);assert len(times)==2
        with Dataset(ref_field) as f:ref_times=np.asarray(f['time_whole'][:])
        np.testing.assert_array_equal(times,ref_times[plan['initial_reference_index']:plan['initial_reference_index']+2]);end=float(ref_times[plan['target_reference_index']]);assert end>times[-1]
        before=original.read_text();text=before
        predictor=re.search(r'^  \[Predictor\]\n.*?^  \[\]\n',text,re.M|re.S);assert predictor and 'type = KGDSavedStatePredictor' in predictor[0]
        text=text.replace(predictor[0],'  [Predictor]\n    type = SimplePredictor\n    scale = 0\n  []\n')
        text=text.replace(section(text,'ICs'),"[ICs]\n  active = ''\n[]\n")
        assert '  num_steps = 1\n' in text;text=text.replace('  num_steps = 1\n','  num_steps = 2\n')
        text,n=re.subn(r'^  end_time = .*$', '  end_time = '+repr(end),text,flags=re.M);assert n==1
        dt=end-float(times[-1]);assert dt<=p['dtmax']
        ts=section(text,'Executioner');assert 'type = IterationAdaptiveDT' in ts and 'reset_dt = true' in ts
        text,n=re.subn(r'^    dt = .*$', '    dt = '+repr(dt),text,flags=re.M);assert n==1
        assert 'KGDSavedStatePredictor' not in text and 'source_timestep' not in text and 'source_exodus' not in text
        for title in ['Problem','Mesh','Variables','AuxVariables','Materials','Kernels','DGKernels','BCs','Bounds','ScalarKernels','DiracKernels','UserObjects','Postprocessors','Dampers','Outputs']:assert section(text,title)==section(before,title),title
        deck=root/'flow.i';deck.write_text(text)
        archive=Path('.archive')/(name+'-native-source');assert not archive.exists();archive.mkdir()
        checkpoint=Path(source['native_checkpoint_path']);groups=list(checkpoint.parent.glob(checkpoint.name+'-*'));assert len(groups)==1+plan['mpi_ranks'];copies=[]
        for group in groups:
            for old in group.rglob('*'):
                if old.is_file():
                    new=archive/old.relative_to(checkpoint.parent);new.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(old,new);assert sha(old)==sha(new);copies.append(new)
        app=Path('moose_app/four_phase_fracture-opt').resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==plan['target_library_sha256']
        p.update(name=name,stage='coupled_loading',app=str(app),end=end,start=float(times[0]),
          known_target_guess_only=False,new_physical_prediction=False,ordinary_step_without_saved_target=True,numerical_overlap_control=True,
          restart_from=source_case+'-selected-initial-state-r1',native_recovery_from=source_case,native_recovery_used=True,
          native_recovery_inherited_frames=2,native_recovery_inherited_final_time=float(times[-1]),
          inherited_saved_states=2,audit_initial_reference_is_selected_source_state=True,
          fresh_Exodus_initialization=False,native_checkpoint_recovery_used=True,requested_rank_cpus=plan['cpus'])
        paths=[Path(__file__),pp,qp,source_path,native_proof,source_field,reference_path,ref_field,original,deck,*copies,E/(source_case+'-selected-initial-state-r1.json')]
        cp.write_text(json.dumps(dict(scope=__doc__,parameters=p,deck=str(deck),checkpoint=str((archive/checkpoint.name).resolve()),cpus=plan['cpus'],target_time=end,
          preseed_exodus_source=str(source_field),preseed_exodus_sha256=sha(source_field),reference_field=str(ref_field),reference_state=plan['target_reference_index'],
          exact_native_rank_count_guard_preserved=True,no_future_field_guess_provided=True,ordinary_predictor_scale=0,
          physical_equations_and_nonlinear_tolerances_unchanged=True,bindings={str(z):sha(z) for z in paths}),indent=2)+'\n');print(cp,flush=True);return
    config=checked(cp);p=copy.deepcopy(config['parameters']);app=Path(p['app']);os.sched_setaffinity(0,set(config['cpus']));assert not (E/(name+'.json')).exists()
    # A separate FINAL-only run decodes the actual new deck at the old endpoint.
    left,_=read(source_case);zero_name=name+'-input-zero-r1';zero_base=B/zero_name;zero_deck=root/'zero.i';zero_deck.write_text(render(Path(config['deck']).read_text(),float(left['time'][-1]),zero_base))
    command=['/usr/bin/timeout','--kill-after=10s','300',str(Path(sys.prefix)/'bin/mpiexec'),'--bind-to','none','-n',str(plan['mpi_ranks']),str(app),'--n-threads=1','-i',str(zero_deck),'--recover',config['checkpoint']]
    zero_log=root/'zero.log'
    with zero_log.open('x') as f:code=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')).returncode
    assert code==0,(code,zero_log);right,zero_field=read(zero_name);assert right['time'].tolist()==left['time'][-1:].tolist()
    for key in ['points']:np.testing.assert_array_equal(left[key],right[key])
    assert set(left['conn'])==set(right['conn'])
    for key in left['conn']:np.testing.assert_array_equal(left['conn'][key],right['conn'][key])
    for group in ['nodal','cell','masks']:
        assert set(left[group])==set(right[group])
        for key in left[group]:np.testing.assert_array_equal(left[group][key][-1:],right[group][key],err_msg=group+'/'+key)
    scalars=[k for k in left['glob'] if k=='pressure_gauge' or k.startswith('amplitudes_')]
    for key in scalars:np.testing.assert_array_equal(left['glob'][key][-1:],right['glob'][key])
    zp=E/(zero_name+'.json');zp.write_text(json.dumps(dict(scope='Exact native decode of the actual ordinary-overlap deck before its forward step',passed=True,exit_code=code,exact_solution_fields_and_scalars=True,no_new_step=True,bindings={str(z):sha(z) for z in [Path(__file__),cp,zero_deck,zero_log,zero_field]}),indent=2)+'\n')
    real_popen=subprocess.Popen
    def limits():resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
    def launch(command,**kwargs):
        assert command[0]=='mpiexec';command += ['--recover',config['checkpoint']]
        command[:]=['/usr/bin/timeout','--signal=TERM','--kill-after=10s',str(plan['wall_seconds']),str(Path(sys.prefix)/'bin/mpiexec'),'--bind-to','none',*command[1:]]
        kwargs.update(preexec_fn=limits,start_new_session=True);return real_popen(command,**kwargs)
    runner.RANKS=plan['mpi_ranks'];runner.subprocess=types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
    target=B/(name+'.e');assert not target.exists();shutil.copy2(config['preseed_exodus_source'],target);assert sha(target)==config['preseed_exodus_sha256']
    p.update(physical_case_manifest=str(cp),mpi_entrypoint_source=str(Path(__file__)))
    started=time.time();result=runner.run(app,Path(config['deck']),B/name,root,name,p);result['observed_application_wall_seconds']=time.time()-started
    with Dataset(config['preseed_exodus_source']) as old,Dataset(target) as f:
        assert len(f['time_whole'])==3
        assert all(equal(v[:],f[k][:2]) for k,v in old.variables.items() if 'time_step' in v.dimensions)
    checkpoints=sorted((B/(name+'_cp')).glob('*-mesh.cpa.gz'));assert checkpoints;checkpoint=checkpoints[-1].with_name(checkpoints[-1].name.split('-mesh')[0]);result.update(native_checkpoint_path=str(checkpoint.resolve()),inherited_saved_output_prefix_exact=True,inherited_saved_output_states=2)
    rp=E/(name+'.json');rp.write_text(json.dumps(result,indent=2)+'\n')
    errors={};globals_={}
    with Dataset(config['reference_field']) as ref,Dataset(target) as f:
        assert float(f['time_whole'][-1])==config['target_time']
        for key,v in ref.variables.items():
            if 'time_step' in v.dimensions and key not in ['time_whole','vals_glo_var']:
                np.testing.assert_array_equal(np.ma.getmaskarray(v[config['reference_state']]),np.ma.getmaskarray(f[key][-1]));errors[key]=float(np.max(abs(np.ma.filled(f[key][-1]-v[config['reference_state']],0))))
        names=list(chartostring(ref['name_glo_var'][:]));diff=np.asarray(f['vals_glo_var'][-1])-np.asarray(ref['vals_glo_var'][config['reference_state']]);globals_=dict(zip(map(str,names),map(float,diff)))
    maximum=max([*errors.values(),*[abs(globals_[k]) for k in scalars]]);passed=maximum<plan['absolute_field_gate']
    out=E/(name+'-comparison.json');out.write_text(json.dumps(dict(scope=__doc__,passed=passed,case=name,maximum_absolute_solution_field_difference=maximum,absolute_field_gate=plan['absolute_field_gate'],field_differences=errors,signed_global_differences=globals_,native_input_zero_exact=True,inherited_saved_output_prefix_exact=True,no_saved_target_guess=True,physical_history_qualified=False,production_handoff_qualified=False,isolated_speedup_claimed=False,bindings={str(z):sha(z) for z in [Path(__file__),pp,cp,zp,rp,target,Path(config['reference_field'])]}),indent=2)+'\n');print(out,maximum,flush=True);assert passed
if __name__=='__main__':main()
