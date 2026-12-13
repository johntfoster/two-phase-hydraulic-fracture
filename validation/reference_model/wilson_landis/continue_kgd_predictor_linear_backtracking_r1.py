"""One-factor linear-backtracking control on a qualified fine increment.

Derived from continue_kgd_profile_range.py; accept the explicit discrete
constraint-work audit extension at the same tolerance, and
retain an existing qualified
endpoint tolerance on successive windows. Derived originally from continue_verified_mpi_kgd.py with the same source qualification
and physical gates.
Continue a fully audited KGD checkpoint with the same MPI rank count.

Retain the finite solid, source-matched flow correction, material parameters
and row weights. Select an endpoint and optionally a constant step with a
shared cap for a time-refinement pair. Recover an immutable same-library, same-rank native checkpoint. Startup
qualification and a successful execution do not establish KGD agreement.
"""
from pathlib import Path
import argparse
import copy
import math
import csv
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import time
import signal
from netCDF4 import Dataset
from capture_wl_diagnostic_states import sha

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def checked(path):
    record=json.loads(Path(path).read_text())
    for item,digest in record.get('bindings',{}).items():assert sha(item)==digest,item
    return record


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source');parser.add_argument('--audit-summary',required=True)
    parser.add_argument('--predictor-readback',required=True);parser.add_argument('--predictor-state',required=True)
    parser.add_argument('--name',required=True);parser.add_argument('--comparison-end',type=float,default=3.5)
    parser.add_argument('--keep-adaptive-dt',action='store_true');parser.add_argument('--comparison-step',type=float);parser.add_argument('--comparison-step-cap',type=float);parser.add_argument('--cpus',type=int,nargs='+',required=True);parser.add_argument('--input-only',action='store_true')
    parser.add_argument('--optimal-iterations',type=int,default=20)
    parser.add_argument('--iteration-window',type=int,default=4)
    parser.add_argument('--nonlinear-iteration-budget',type=int,default=40)
    parser.add_argument('--wall-limit-seconds',type=float,default=21600)
    parser.add_argument('--stop-on-first-solve-failure',action='store_true')
    a=parser.parse_args();assert a.optimal_iterations>0 and 0<a.iteration_window<a.optimal_iterations
    assert a.nonlinear_iteration_budget>0 and a.wall_limit_seconds>0
    E=Path('validation/evidence/reference-model')
    source=E/(a.source+'.json');run=checked(source)
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and run['library_unchanged']
    summary=E/(a.audit_summary+'.json');audit=checked(summary)
    assert audit['passed'] and audit['case']==a.source
    assert audit.get('original_physical_gates_unchanged', False) or (
        audit.get('damage_constraint_work_accounted', False) and
        audit.get('physical_tolerances_unchanged', False))
    required={'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
    assert {r['label'] for r in audit['stages']}==required
    gates=[]
    for row in audit['stages']:
        path=Path(row['receipt']);gate=checked(path);assert row['exit_code']==0 and gate['passed'] and gate['case']==a.source
        if row['label']=='common-damage':assert gate['gates']['common_scaled_inactive_damage_l2']==1e-12
        if row['label']=='damage-history':assert gate['all_noninitial_saved_states_selected'] and gate['all_requested_states_audited']
        if row['label']=='mass':assert gate['scalar_precision_qualification']['passed'] and gate['original_mass_audit_bytecode_unchanged']
        if row['label']=='admissibility':assert gate['raw_fields_used_without_clipping']
        if row['label']=='work':
            assert gate['relative_work_gate']==2e-6
            if audit.get('damage_constraint_work_accounted', False):
                assert gate['all_noninitial_saved_states_audited']
                assert gate['original_records_unchanged']
        gates.append(path)
    predictor_readback=E/(a.predictor_readback+'.json')
    replay=checked(predictor_readback)
    assert replay['case']==a.source and replay['exact_native_replay_verified']
    assert replay['all_ranks_library_verified'] and replay['exit_code']==0
    predictor_state=E/(a.predictor_state+'.json')
    raw_state=checked(predictor_state)
    assert raw_state['passed'] and raw_state['source_case']==a.source
    gates += [predictor_readback,predictor_state]
    p=copy.deepcopy(run['parameters'])
    assert p['beta_s']==0 and p['water_bulk']==0 and p['regime']=='toughness' and p['mpi_ranks']==len(a.cpus) and len(set(a.cpus))==len(a.cpus)
    assert p['material_interface']=='one_solid_s_g_w' and p['nl_abs_tol']==1e-12
    assert p['printed_trace'] and p['apparent_viscosity_geometry']=='source_Q1_vertex_reconstruction'
    assert p['pressure_row_scaling_factor']>0 and p['reference_storage']>0
    target=a.comparison_end*p['time_scale'];assert target>p['end']
    original=Path(run['command'][run['command'].index('-i')+1]);assert sha(original)==run['input_sha256']
    old=original.read_text();text,count=re.subn(r'^  end_time = .+$','  end_time = '+repr(target),old,flags=re.M);assert count==1
    restored=re.sub(r'^  end_time = .+$',re.search(r'^  end_time = .+$',old,re.M).group(),text,flags=re.M);assert restored==old
    assert '    brinkman_shear = wilson_landis_flux_gradient\n' in text and '  num_steps = ' not in text
    changes=['end_time']
    if a.comparison_step is not None:
        step=a.comparison_step*p['time_scale'];assert step>0
        source_stepper=re.search(r'^  \[TimeStepper\]\n.*?^  \[\]\n',text,re.M|re.S)
        assert source_stepper and any('    type = '+kind+'\n' in source_stepper[0] for kind in ['ConstantDT','IterationAdaptiveDT'])
        replacement='  [TimeStepper]\n    type = ConstantDT\n    dt = '+repr(step)+'\n    reset_dt = true\n  []\n'
        text=text[:source_stepper.start()]+replacement+text[source_stepper.end():]
        old_dtmax=re.search(r'^  dtmax = .+$',old,re.M);assert old_dtmax
        cap=step if a.comparison_step_cap is None else a.comparison_step_cap*p['time_scale'];assert cap>=step
        new_dtmax=max(p['dtmax'],cap)
        text,count=re.subn(r'^  dtmax = .+$','  dtmax = '+repr(new_dtmax),text,flags=re.M);assert count==1
        restored=text.replace(replacement,source_stepper[0])
        restored=re.sub(r'^  dtmax = .+$',old_dtmax[0],restored,flags=re.M)
        restored=re.sub(r'^  end_time = .+$',re.search(r'^  end_time = .+$',old,re.M)[0],restored,flags=re.M)
        assert restored==old
        advances=(target-p['end'])/step;assert advances>0 # Adaptive histories need no integer fixed-step count.
        p.update(dt=step,initial_dt=step,dtmax=new_dtmax,comparison_dt=a.comparison_step,expected_new_advances=round(advances),time_stepper='ConstantDT')
        changes += ['ConstantDT step and reset_dt','dtmax raised only when required by the tested step']
    p.update(milestone_timestep_control=a.comparison_step is not None,fixed_step_startup_control=False)
    # Keep the stopping tolerance below the endpoint comparison tolerance.
    # This does not change nonlinear or physical acceptance tolerances.
    # Use the already qualified16-ULP synchronization rule. This absolute
    # clock tolerance is distinct from nonlinear and physical acceptance.
    clock_scale=max(1.,abs(target),abs(p['end']))
    precision_floor=16*math.ulp(clock_scale)
    existing=re.findall(r'^  timestep_tolerance = (.+)$',text,re.M)
    assert len(existing)<=1
    previous=float(existing[0]) if existing else 1e-10
    assert previous>0
    tolerance=max(previous,precision_floor)
    assert tolerance/p['time_scale']<1e-12
    if existing:
        text,count=re.subn(r'^  timestep_tolerance = .+$','  timestep_tolerance = '+repr(tolerance),text,flags=re.M)
        assert count==1
    else:
        text=text.replace('[Executioner]', '[Executioner]\n  timestep_tolerance = '+repr(tolerance))
    changes.append('Absolute clock synchronization tolerance max(existing,16ULP endpoint); nonlinear/physical gates unchanged')
    p.update(timestep_tolerance=tolerance,time_sync_precision_floor=precision_floor,
             normalized_time_sync_tolerance=tolerance/p['time_scale'])
    assert a.comparison_step is not None
    block=re.search(r'^  \[TimeStepper\]\n.*?^  \[\]\n',text,re.M|re.S);assert block
    adaptive=('  [TimeStepper]\n    type = IterationAdaptiveDT\n    dt = '+repr(step)+
              '\n    reset_dt = '+('false' if a.keep_adaptive_dt else 'true')+
              '\n    optimal_iterations = '+str(a.optimal_iterations)+'\n    iteration_window = '+str(a.iteration_window)+'\n    growth_factor = 1.25\n    cutback_factor = 0.5\n  []\n')
    text=text[:block.start()]+adaptive+text[block.end():]
    changes=[value for value in changes if not value.startswith('ConstantDT')]
    changes.append('IterationAdaptiveDT: target'+str(a.optimal_iterations)+'iterations/window'+str(a.iteration_window)+', growth1.25, cutback0.5; unchanged physical/nonlinear gates')
    p.update(adaptive_optimal_iterations=a.optimal_iterations, adaptive_iteration_window=a.iteration_window,
        time_stepper='IterationAdaptiveDT',milestone_timestep_control=False,
        adaptive_profile_exploration=True,expected_new_advances=None,
        profile_maximum_normalized_step=a.comparison_step_cap,reset_adaptive_dt=not a.keep_adaptive_dt,
        temporal_accuracy_qualified=False)
    original_budget=re.search(r'^  nl_max_its = (\d+)$',text,re.M);assert original_budget
    assert a.nonlinear_iteration_budget>=int(original_budget[1])
    text,count=re.subn(r'^  nl_max_its = \d+$','  nl_max_its = '+str(a.nonlinear_iteration_budget),text,flags=re.M);assert count==1
    changes.append('Nonlinear iteration budget '+original_budget[1]+' to '+str(a.nonlinear_iteration_budget)+'; stopping tolerances unchanged')
    p.update(nonlinear_iteration_budget=a.nonlinear_iteration_budget,execution_wall_limit_seconds=a.wall_limit_seconds)
    predictor='  [Predictor]\n    type = SimplePredictor\n    scale = 1\n    skip_after_failed_timestep = true\n  []\n'
    assert '  [Predictor]' not in text
    unpredicted=text
    text=text.replace('[Executioner]\n','[Executioner]\n'+predictor)
    assert text.replace(predictor,'')==unpredicted
    changes.append('SimplePredictor scale1 changes only the Newton initial guess')
    p.update(newton_predictor='SimplePredictor',newton_predictor_scale=1.,predictor_raw_state_admissibility=str(predictor_state),predictor_native_readback=str(predictor_readback))
    assert '[Problem]\n' in text and 'use_hash_table_matrix_assembly' not in text
    text=text.replace('[Problem]\n','[Problem]\n  use_hash_table_matrix_assembly = true\n  restore_original_nonzero_pattern = false\n')
    changes.append('Hash-table Jacobian storage assembly only; original residuals and convergence tolerances unchanged')
    p.update(hash_table_matrix_assembly=True,restore_original_nonzero_pattern=False,production_matrix_equivalence_verified=False)
    # Change only the polynomial order of the existing PETSc backtracking.
    option_line=re.search(r"^  petsc_options_iname = '([^']*)'$",text,re.M)
    value_line=re.search(r"^  petsc_options_value = '([^']*)'$",text,re.M)
    assert option_line and value_line and '-snes_linesearch_order' not in option_line[1]
    assert '-snes_linesearch_type' in option_line[1].split()
    option_words=option_line[1].split();value_words=value_line[1].split()
    assert len(option_words)==len(value_words) and value_words[option_words.index('-snes_linesearch_type')]=='bt'
    text=text.replace(option_line[0],"  petsc_options_iname = '"+option_line[1]+" -snes_linesearch_order'")
    text=text.replace(value_line[0],"  petsc_options_value = '"+value_line[1]+" 1'")
    changes.append('PETSc backtracking order1 only; equations, tangents and stopping tolerances unchanged')
    p.update(backtracking_polynomial_order=1,solver_control_only=True,production_solver_promoted=False)
    app=Path(p['app']).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';digest=sha(library);assert digest==run['library_sha256']
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name
    base=Path('build/reference-model/wilson-landis')/a.name;out=E/(a.name+'.json')
    assert not runtime.exists() and not base.with_suffix('.e').exists() and not out.exists()
    runtime.mkdir();deck=runtime/'flow.i';deck.write_text(text)
    if a.input_only:
        (runtime/'input-only.json').write_text(json.dumps(dict(scope=__doc__,application_executed=False,
            source=str(source),audit_summary=str(summary),deck=str(deck),deck_sha256=sha(deck),
            target_end=target,only_input_changes=changes,source_parameters=p),indent=2)+'\n')
        print(runtime/'input-only.json',flush=True);return
    launcher=Path(sys.prefix)/'bin/mpiexec';assert launcher.exists()
    version=subprocess.check_output([str(launcher),'--version'],text=True)
    assert 'Open MPI) 5.0.8' in version,'Execute in the pinned MOOSE environment.'
    source_field=Path('build/reference-model/wilson-landis')/(a.source+'.e')
    with Dataset(source_field) as f:times=f['time_whole'][:].tolist()
    from run_clock_qualified_kgd_audit_r1 import qualify_clock
    clock=qualify_clock(float(times[-1]),p['end'],p['timestep_tolerance'],p['time_scale']);assert times[0]==0
    assert raw_state['source_time']==float(times[-1])
    assert math.isclose(raw_state['proposed_dt'],step,rel_tol=0,abs_tol=16*math.ulp(step))
    p['source_endpoint_clock_qualification']=clock
    if run.get('zero_new_advances_and_all_saved_variables_identical',False):
        checkpoint_source=Path(run['command'][run['command'].index('--recover')+1])
        cpdir=checkpoint_source.parent;step=checkpoint_source.name
        assert int(step)==len(times)-1
        source_native_binding={Path(item).resolve():digest for item,digest in run['bindings'].items()}
        native_files=[v for group in cpdir.glob(step+'-*') for v in group.rglob('*') if v.is_file()]
        assert native_files and all(source_native_binding.get(v.resolve())==sha(v) for v in native_files)
    else:
        cpdir=Path(str(source_field.with_suffix(''))+'_cp');step=f'{len(times)-1:04d}'
    groups=list(cpdir.glob(step+'-*'));assert len(groups)==1+p['mpi_ranks']
    assert {g.name for g in groups}=={step+'-mesh.cpa.gz',*[step+f'-restart-{rank}.rd' for rank in range(p['mpi_ranks'])]}
    files=sorted(v for g in groups for v in g.rglob('*') if v.is_file());assert files and all(g.is_dir() and any(v.is_file() for v in g.rglob('*')) for g in groups)
    assert shutil.disk_usage('.').free>2*1024**3+source_field.stat().st_size+sum(v.stat().st_size for v in files)
    archive=Path('.archive')/(a.name+'-native-source');archive.mkdir(exist_ok=False);frozen={}
    for file in files:
        h=sha(file);to=archive/file.relative_to(cpdir);to.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(file,to);assert sha(to)==h==sha(file);frozen[str(to)]=h
    shutil.copyfile(source_field,base.with_suffix('.e'));assert sha(base.with_suffix('.e'))==run['bindings'][str(source_field)]==sha(source_field)
    source_csv=source_field.with_suffix('.csv');assert source_csv.exists();shutil.copyfile(source_csv,base.with_suffix('.csv'))
    assert sha(base.with_suffix('.csv'))==sha(source_csv)
    p.update(name=a.name,end=target,requested_rank_cpus=a.cpus,comparison_end=a.comparison_end,
        pressure_row_qualification_run_only=False,native_recovery_used=True,native_recovery_from=a.source,
        native_recovery_inherited_frames=len(times),native_recovery_inherited_final_time=times[-1],
        source_audit_summary=str(summary),source_audit_summary_sha256=sha(summary),
        requested_benchmark_scope='Provisional KGD profile-range exploration; complete time, mesh, opening-scale and observable agreement remain outstanding')
    manifest=runtime/'input-control.json';manifest.write_text(json.dumps(dict(scope=__doc__,parameters=p,
        input_sha256=sha(deck),source_input=str(original),source_input_sha256=sha(original),
        only_input_changes=changes,checkpoint_files_sha256=frozen,
        source_execution=str(source),source_audit_summary=str(summary)),indent=2)+'\n')
    checkpoint=(archive/step).resolve()
    command=[str(launcher),'--bind-to','none','-n',str(p['mpi_ranks']),str(app),'--n-threads=1','-i',str(deck),'--recover',str(checkpoint),'Outputs/file_base='+str(base)]
    resource.setrlimit(resource.RLIMIT_AS,(12*1024**3,12*1024**3));os.sched_setaffinity(0,set(a.cpus))
    env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
    observed={};guard=None;started=time.time();log=runtime/(a.name+'.log')
    with log.open('x') as stream:
        child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=env)
        birth=int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19])
        (runtime/'handle.json').write_text(json.dumps(dict(pid=child.pid,birth_ticks=birth,command=command),indent=2)+'\n')
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc=Path('/proc',str(pid));loaded={v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if not loaded or str(pid) in observed:continue
                    rank=int(next(v.split(b'=',1)[1] for v in proc.joinpath('environ').read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                    for task in proc.joinpath('task').iterdir():os.sched_setaffinity(int(task.name),{a.cpus[rank]})
                    observed[str(pid)]=dict(rank=rank,birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]),cpu=a.cpus[rank],libraries={v:sha(v) for v in loaded})
                except (OSError,StopIteration):pass
            if guard is None and a.stop_on_first_solve_failure and 'Solve Did NOT Converge!' in log.read_text():
                stat=Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split();assert int(stat[19])==birth
                guard='First failed nonlinear attempt in declared iteration-budget control; signaled only verified owned MPI launcher.';os.kill(child.pid,signal.SIGTERM)
            if guard is None and time.time()-started>a.wall_limit_seconds:
                stat=Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split();assert int(stat[19])==birth
                guard='Declared iteration-budget control wall limit; signaled only verified owned MPI launcher.';os.kill(child.pid,signal.SIGTERM)
            available=next(int(v.split()[1])*1024 for v in Path('/proc/meminfo').read_text().splitlines() if v.startswith('MemAvailable:'))
            if guard is None and (available<6*1024**3 or shutil.disk_usage('.').free<2*1024**3):
                stat=Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split();assert int(stat[19])==birth
                guard='Available RAM below6GiB or disk below2GiB; signaled only verified owned MPI launcher.';os.kill(child.pid,signal.SIGTERM)
            time.sleep(.5)
    verified={v['rank'] for v in observed.values()}==set(range(p['mpi_ranks'])) and all(set(v['libraries'].values())=={digest} for v in observed.values())
    placements=runtime/'rank-placements.json';placements.write_text(json.dumps(dict(all_requested_cores_observed=verified,placements={pid:dict(rank=row['rank'],cpu=row['cpu'],birth_ticks=row['birth_ticks']) for pid,row in observed.items()}),indent=2)+'\n')
    history=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    paths=[Path(__file__),placements,source,summary,*gates,original,deck,manifest,source_field,source_csv,log,app,library,*map(Path,frozen),base.with_suffix('.e')]
    if base.with_suffix('.csv').exists():paths.append(base.with_suffix('.csv'))
    result=dict(scope=__doc__,parameters=p,command=command,exit_code=child.returncode,history=history,
        all_ranks_library_verified=verified,observed_rank_processes=observed,library_sha256=digest,
        library_unchanged=sha(library)==digest,input_sha256=sha(deck),elapsed_seconds=time.time()-started,
        resource_guard=guard,full_KGD_agreement_verified=False,physical_gates_weakened=False,
        bindings={str(v):sha(v) for v in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,child.returncode,verified,flush=True)


if __name__=='__main__':main()
