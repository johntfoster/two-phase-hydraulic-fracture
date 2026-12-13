"""Continue from a physically audited and time-qualified startup state.

Retain the finite solid, source-matched flow correction, material parameters,
row weights and nonlinear controls. Restore the original adaptive timestepper
starting at the verified half-step size, and extend the observation endpoint.
Require the predeclared startup temporal targets and all six physical audits.
Same-library, same-rank recovery and execution do not establish KGD agreement.
"""
from pathlib import Path
import argparse
import copy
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
    parser.add_argument('--temporal-comparison',required=True)
    parser.add_argument('--name',required=True);parser.add_argument('--comparison-end',type=float,default=3.5)
    parser.add_argument('--cpu',type=int,default=1);parser.add_argument('--input-only',action='store_true')
    a=parser.parse_args();E=Path('validation/evidence/reference-model')
    source=E/(a.source+'.json');run=checked(source)
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and run['library_unchanged']
    summary=E/(a.audit_summary+'.json');audit=checked(summary)
    assert audit['passed'] and audit['case']==a.source and audit['original_physical_gates_unchanged']
    required={'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
    assert {r['label'] for r in audit['stages']}==required
    gates=[]
    for row in audit['stages']:
        path=Path(row['receipt']);gate=checked(path);assert row['exit_code']==0 and gate['passed'] and gate['case']==a.source
        if row['label']=='common-damage':assert gate['gates']['common_scaled_inactive_damage_l2']==1e-12
        if row['label']=='damage-history':assert gate['all_noninitial_saved_states_selected'] and gate['all_requested_states_audited']
        if row['label']=='mass':assert gate['scalar_precision_qualification']['passed'] and gate['original_mass_audit_bytecode_unchanged']
        if row['label']=='admissibility':assert gate['raw_fields_used_without_clipping']
        if row['label']=='work':assert gate['relative_work_gate']==2e-6
        gates.append(path)
    p=copy.deepcopy(run['parameters'])
    temporal_path=E/(a.temporal_comparison+'.json');temporal=checked(temporal_path)
    assert temporal['passed'] and temporal['fine_case']==a.source
    assert temporal['primary_relative_target']==.005 and temporal['damage_absolute_target']==.001
    assert all(temporal['working_target_checks'].values()) and not temporal['full_baseline_changed_or_promoted']
    assert p['fixed_step_startup_control'] and p['time_stepper']=='ConstantDT'
    assert temporal['comparison_steps'][1]==p['comparison_dt'] and temporal['comparison_end']==p['comparison_end']
    verified_step=float(temporal['verified_dimensional_steps'][1])
    assert abs(verified_step-p['comparison_dt']*p['time_scale'])<1e-10
    if isinstance(p['dt'],str):
        assert p['dt']==p['initial_dt']==f"{p['native_recovery_inherited_frames']-1:04d}"
        assert any(r['case']==a.source and r['verified_dt']==verified_step and not r['original_records_modified']
                   for r in temporal['source_timestep_metadata_dispositions'])
        p['source_timestep_metadata_correction']='Use hashed input and actual saved increments; original source records unchanged.'
    else:assert abs(float(p['dt'])-verified_step)<1e-10
    p.update(dt=verified_step,initial_dt=verified_step)
    assert p['optimal_iterations']==12 and p['iteration_window']==2 and p['growth_factor']==1.2 and p['cutback_factor']==.5
    assert p['beta_s']==0 and p['water_bulk']==0 and p['regime']=='toughness' and p['mpi_ranks']==1
    assert p['material_interface']=='one_solid_s_g_w' and p['nl_abs_tol']==1e-12
    assert p['printed_trace'] and p['apparent_viscosity_geometry']=='source_Q1_vertex_reconstruction'
    assert p['pressure_row_scaling_factor']>0 and p['reference_storage']>0
    target=a.comparison_end*p['time_scale'];assert target>p['end']
    original=Path(run['command'][run['command'].index('-i')+1]);assert sha(original)==run['input_sha256']
    old=original.read_text();text,count=re.subn(r'^  end_time = .+$','  end_time = '+repr(target),old,flags=re.M);assert count==1
    restored=re.sub(r'^  end_time = .+$',re.search(r'^  end_time = .+$',old,re.M).group(),text,flags=re.M);assert restored==old
    previous_stepper=re.search(r'^  \[TimeStepper\]\n.*?^  \[\]\n',text,re.M|re.S)
    assert previous_stepper and '    type = ConstantDT\n' in previous_stepper[0]
    adaptive='  [TimeStepper]\n    type = IterationAdaptiveDT\n    dt = '+repr(p['dt'])+'\n    reset_dt = true\n    optimal_iterations = 12\n    iteration_window = 2\n    growth_factor = 1.2\n    cutback_factor = 0.5\n  []\n'
    text=text[:previous_stepper.start()]+adaptive+text[previous_stepper.end():]
    restored=text.replace(adaptive,previous_stepper[0])
    restored=re.sub(r'^  end_time = .+$',re.search(r'^  end_time = .+$',old,re.M).group(),restored,flags=re.M)
    assert restored==old
    assert '    brinkman_shear = wilson_landis_flux_gradient\n' in text and '  num_steps = ' not in text
    app=Path(p['app']).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';digest=sha(library);assert digest==run['library_sha256']
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name
    base=Path('build/reference-model/wilson-landis')/a.name;out=E/(a.name+'.json')
    assert not runtime.exists() and not base.with_suffix('.e').exists() and not out.exists()
    runtime.mkdir();deck=runtime/'flow.i';deck.write_text(text)
    if a.input_only:
        (runtime/'input-only.json').write_text(json.dumps(dict(scope=__doc__,application_executed=False,
            source=str(source),audit_summary=str(summary),deck=str(deck),deck_sha256=sha(deck),
            target_end=target,only_input_changes=['end_time','Restore original adaptive timestepper from qualified half-step size'],
            temporal_comparison=str(temporal_path),source_parameters=p),indent=2)+'\n')
        print(runtime/'input-only.json',flush=True);return
    launcher=Path(sys.prefix)/'bin/mpiexec';assert launcher.exists()
    version=subprocess.check_output([str(launcher),'--version'],text=True)
    assert 'Open MPI) 5.0.8' in version,'Execute in the pinned MOOSE environment.'
    source_field=Path('build/reference-model/wilson-landis')/(a.source+'.e')
    with Dataset(source_field) as f:times=f['time_whole'][:].tolist()
    assert abs(times[-1]-p['end'])<1e-10 and times[0]==0
    cpdir=Path(str(source_field.with_suffix(''))+'_cp');step=f'{len(times)-1:04d}'
    groups=list(cpdir.glob(step+'-*'));assert len(groups)==2
    files=sorted(v for g in groups for v in g.rglob('*') if v.is_file());assert len(files)==6
    assert shutil.disk_usage('.').free>2*1024**3+source_field.stat().st_size+sum(v.stat().st_size for v in files)
    archive=Path('.archive')/(a.name+'-native-source');archive.mkdir(exist_ok=False);frozen={}
    for file in files:
        h=sha(file);to=archive/file.relative_to(cpdir);to.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(file,to);assert sha(to)==h==sha(file);frozen[str(to)]=h
    shutil.copyfile(source_field,base.with_suffix('.e'));assert sha(base.with_suffix('.e'))==run['bindings'][str(source_field)]==sha(source_field)
    source_csv=source_field.with_suffix('.csv');assert source_csv.exists();shutil.copyfile(source_csv,base.with_suffix('.csv'))
    assert sha(base.with_suffix('.csv'))==sha(source_csv)
    p.update(name=a.name,end=target,comparison_end=a.comparison_end,
        time_stepper='IterationAdaptiveDT',initial_dt=p['dt'],fixed_step_startup_control=False,
        startup_temporal_comparison=str(temporal_path),startup_temporal_comparison_sha256=sha(temporal_path),
        pressure_row_qualification_run_only=False,native_recovery_used=True,native_recovery_from=a.source,
        native_recovery_inherited_frames=len(times),native_recovery_inherited_final_time=times[-1],
        source_audit_summary=str(summary),source_audit_summary_sha256=sha(summary),
        requested_benchmark_scope='Full toughness KGD trajectory; acceptance remains outstanding')
    manifest=runtime/'input-control.json';manifest.write_text(json.dumps(dict(scope=__doc__,parameters=p,
        input_sha256=sha(deck),source_input=str(original),source_input_sha256=sha(original),
        only_input_changes=['end_time','Restore original adaptive timestepper from qualified half-step size'],checkpoint_files_sha256=frozen,
        temporal_comparison=str(temporal_path),temporal_comparison_sha256=sha(temporal_path),
        source_execution=str(source),source_audit_summary=str(summary)),indent=2)+'\n')
    checkpoint=(archive/step).resolve()
    command=[str(launcher),'--bind-to','none','-n','1',str(app),'--n-threads=1','-i',str(deck),'--recover',str(checkpoint),'Outputs/file_base='+str(base)]
    resource.setrlimit(resource.RLIMIT_AS,(12*1024**3,12*1024**3));os.sched_setaffinity(0,{a.cpu})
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
                    for task in proc.joinpath('task').iterdir():os.sched_setaffinity(int(task.name),{a.cpu})
                    observed[str(pid)]=dict(rank=rank,birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]),cpu=a.cpu,libraries={v:sha(v) for v in loaded})
                except (OSError,StopIteration):pass
            available=next(int(v.split()[1])*1024 for v in Path('/proc/meminfo').read_text().splitlines() if v.startswith('MemAvailable:'))
            if guard is None and (available<6*1024**3 or shutil.disk_usage('.').free<2*1024**3):
                stat=Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split();assert int(stat[19])==birth
                guard='Available RAM below6GiB or disk below2GiB; signaled only verified owned MPI launcher.';os.kill(child.pid,signal.SIGTERM)
            time.sleep(.5)
    verified={v['rank'] for v in observed.values()}=={0} and all(set(v['libraries'].values())=={digest} for v in observed.values())
    history=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    paths=[Path(__file__),source,summary,temporal_path,*gates,original,deck,manifest,source_field,source_csv,log,app,library,*map(Path,frozen),base.with_suffix('.e')]
    if base.with_suffix('.csv').exists():paths.append(base.with_suffix('.csv'))
    result=dict(scope=__doc__,parameters=p,command=command,exit_code=child.returncode,history=history,
        all_ranks_library_verified=verified,observed_rank_processes=observed,library_sha256=digest,
        library_unchanged=sha(library)==digest,input_sha256=sha(deck),elapsed_seconds=time.time()-started,
        resource_guard=guard,full_KGD_agreement_verified=False,physical_gates_weakened=False,
        bindings={str(v):sha(v) for v in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,child.returncode,verified,flush=True)


if __name__=='__main__':main()
