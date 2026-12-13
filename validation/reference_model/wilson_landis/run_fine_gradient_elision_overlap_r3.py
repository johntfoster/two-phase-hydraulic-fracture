# Derived from run_current_sequence_elision_overlap.py.
# Retain the original adaptive stepper when recovering its checkpoint.
# The declared resource ceiling changes from1800s to3600s for one
# fine-mesh matched advance. Physical rows, gates and rank observation
# logic are unchanged; the frozen coarse runner remains intact.
"""Run a bounded current-growth cross-library calculation overlap.

Retain the preflight deck, finite material and original six physical gates.
Observe the loaded library and preserve failed executions without accepting
their fields. Successful execution alone supplies no hydraulic validation.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,resource,signal,subprocess,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants
from kgd_actual_mesh_metadata import measured_metadata, dependencies

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input');parser.add_argument('--cpu',type=int,required=True);a=parser.parse_args()
    manifest=Path(a.input);plan=json.loads(manifest.read_text());assert plan['input_only_verified']
    for p,h in plan['bindings'].items():assert sha(p)==h,p
    E=Path('validation/evidence/reference-model');source=E/(plan['source_execution']+'.json');old=json.loads(source.read_text())
    assert old['exit_code']==0 and old['all_ranks_library_verified']
    app=Path(old['command'][old['command'].index('--n-threads=1')-1]).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest=sha(library);assert digest==old['library_sha256']
    assert plan['optimization_overlap_control']
    contract=plan['optimization_contract']
    assert digest==contract['source_library_sha256']=='f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    app=Path(contract['app']).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest=sha(library)
    assert digest==contract['target_library_sha256']=='c9da357938612ff358132c3dc45de695a745f98daf73c3b662e35a6c8ddc1358'
    p=dict(plan['parameters']);case=p['name'];deck=Path(plan['deck']);runtime=deck.parent
    assert plan['exact_time_history_required'] and p['expected_saved_time_sequence'][0]==0
    assert '    type = IterationAdaptiveDT\n' in deck.read_text()
    assert plan['original_time_stepper_and_executioner_retained']
    # Preserve the original adaptive stepper and verify the actual baseline
    # history after the advance. No new restartable stepper data are introduced.
    k=p['expected_accepted_steps']
    p.update(time_stepper=plan['parameters']['time_stepper'],
             dt=p['expected_saved_time_sequence'][k]-p['expected_saved_time_sequence'][k-1])
    assert p['execution_wall_limit_seconds']==3600
    wall_limit=p['execution_wall_limit_seconds']
    mesh_metadata=measured_metadata(p,Path('build/reference-model/wilson-landis')/(p['prepared_case']+'.e'))
    assert all(p[key]==value for key,value in mesh_metadata['parameters'].items())
    out=E/(case+'.json');base=Path('build/reference-model/wilson-landis')/case
    assert not out.exists()
    if plan.get('native_checkpoint'):
        assert base.with_suffix('.e').exists() and base.with_suffix('.csv').exists()
    else:
        assert not base.with_suffix('.e').exists()
    assert p['stage']=='coupled_loading' and p['beta_s']==0 and p['material_interface']=='one_solid_s_g_w'
    p.update(app=str(app),mpi_ranks=1,mpi_entrypoint_source=str(Path(__file__).resolve()),physical_case_manifest=str(manifest),
             spatial_refinement_source_execution=plan['source_execution'])
    control=runtime/'input-control.json';assert not control.exists()
    control.write_text(json.dumps(dict(parameters=p,input_sha256=sha(deck),input_manifest=str(manifest),
        measured_mesh_metadata=mesh_metadata),indent=2)+'\n')
    command=[str(Path(sys.prefix)/'bin/mpiexec'),'--bind-to','none','-n','1',str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
    if plan.get('native_checkpoint'):
        command += ['--recover',plan['native_checkpoint']]
    os.sched_setaffinity(0,{a.cpu});os.nice(10);resource.setrlimit(resource.RLIMIT_AS,(20*1024**3,20*1024**3))
    log=runtime/(case+'.log');observed={};guard=None;started=time.time()
    with log.open('x') as stream:
        child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
        birth=int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19])
        (runtime/'execution-handle.json').write_text(json.dumps(dict(pid=child.pid,birth_ticks=birth,command=command),indent=2)+'\n')
        while child.poll() is None:
            rss=0
            for pid in descendants(child.pid):
                try:
                    proc=Path('/proc',str(pid));rss+=int(proc.joinpath('statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')
                    loaded={v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if loaded and str(pid) not in observed:
                        rank=int(next(v.split(b'=',1)[1] for v in proc.joinpath('environ').read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                        for task in proc.joinpath('task').iterdir():os.sched_setaffinity(int(task.name),{a.cpu})
                        observed[str(pid)]=dict(rank=rank,birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]),cpu=a.cpu,libraries={v:sha(v) for v in loaded})
                except (OSError,StopIteration):pass
            available=next(int(v.split()[1])*1024 for v in Path('/proc/meminfo').read_text().splitlines() if v.startswith('MemAvailable:'))
            if guard is None and (rss>16*1024**3 or available<6*1024**3 or time.time()-started>wall_limit):
                stat=Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split();assert int(stat[19])==birth
                guard='Owned refined loading exceeded16GiB aggregate RSS, free-memory reserve fell below6GiB, or its declared3600s execution budget elapsed.';os.kill(child.pid,signal.SIGTERM)
            time.sleep(.5)
    verified={v['rank'] for v in observed.values()}=={0} and all(set(v['libraries'].values())=={digest} for v in observed.values())
    paths=[Path(__file__),*dependencies(),control,manifest,source,deck,Path(p['reference_mesh_runtime_path']),app,library,log]
    paths += [base.with_suffix(s) for s in ['.e','.csv'] if base.with_suffix(s).exists()]
    history=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    from netCDF4 import Dataset
    import numpy as np
    expected=np.asarray(p['expected_saved_time_sequence'][:p['expected_accepted_steps']+1],float)
    actual=np.array([],float)
    inherited_exact=True
    if base.with_suffix('.e').exists():
        with Dataset(str(base)+'.e') as fields:
            actual=np.asarray(fields['time_whole'][:],float)
            if plan.get('inherited_source_fields'):
                with Dataset(plan['inherited_source_fields']) as previous:
                    count=len(previous['time_whole'])
                    for name,var in previous.variables.items():
                        if name.startswith(('vals_nod_var','vals_elem_var')) or name=='time_whole':
                            new=fields[name][:count]
                            old=var[:]
                            inherited_exact &= np.array_equal(np.ma.getmaskarray(new),np.ma.getmaskarray(old))
                            inherited_exact &= np.array_equal(np.ma.getdata(new),np.ma.getdata(old))
    exact_times=bool(np.array_equal(actual,expected))
    result=dict(shared_hardware_timing=True,performance_speedup_verified=False,original_checkpoint_library_sha256=contract['source_library_sha256'],native_cross_library_overlap_only=True,inherited_physical_fields_exact=bool(inherited_exact),exact_matched_history_verified=exact_times,actual_saved_times=actual.tolist(),scope=__doc__,measured_mesh_metadata=mesh_metadata,parameters=p,command=command,exit_code=child.returncode,history=history,input_sha256=sha(deck),
        library_sha256=digest,library_unchanged=sha(library)==digest,all_ranks_library_verified=verified,
        observed_rank_processes=observed,elapsed_seconds=time.time()-started,resource_guard=guard,aggregate_RSS_limit_GiB=16,virtual_address_limit_GiB=20,minimum_available_memory_GiB=6,execution_wall_limit_seconds=wall_limit,
        own_six_physical_audits_required=True,hydraulic_or_spatial_convergence_verified=False,
        bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,flush=True)
    assert child.returncode==0 and verified and sha(library)==digest and exact_times and inherited_exact

if __name__=='__main__':main()
