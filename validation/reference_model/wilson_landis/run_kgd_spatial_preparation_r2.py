"""Solve a qualified spatial-refinement preparation on a separately owned core.

Retain the preflight deck, finite material and original preparation gates.
Observe the loaded library and preserve failed executions without accepting
their fields. This mechanical solve supplies no hydraulic validation.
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
    manifest=Path(a.input);plan=json.loads(manifest.read_text());assert plan['input_and_geometry_preflight_passed']
    for p,h in plan['bindings'].items():assert sha(p)==h,p
    E=Path('validation/evidence/reference-model');source=E/(plan['source_preparation']+'.json');old=json.loads(source.read_text())
    assert old['exit_code']==0 and old['all_ranks_library_verified']
    app=Path(old['command'][old['command'].index('--n-threads=1')-1]).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest=sha(library);assert digest==old['library_sha256']
    p=dict(plan['parameters']);case=p['name'];deck=Path(plan['deck']);runtime=deck.parent
    mesh_metadata=measured_metadata(p)
    assert mesh_metadata['parameters']['bulk_cells']==plan['bulk_elements']
    assert mesh_metadata['parameters']['mesh_nodes']==plan['nodes']
    p.update(mesh_metadata['parameters'])
    out=E/(case+'.json');base=Path('build/reference-model/wilson-landis')/case
    assert not out.exists() and not base.with_suffix('.e').exists()
    assert p['stage']=='mechanical_preparation' and p['beta_s']==0 and p['material_interface']=='one_solid_s_g_w'
    p.update(app=str(app),mpi_ranks=1,mpi_entrypoint_source=str(Path(__file__).resolve()),physical_case_manifest=str(manifest),
             exterior_faces=plan['outer_faces'],spatial_refinement_source_preparation=plan['source_preparation'])
    command=[str(Path(sys.prefix)/'bin/mpiexec'),'--bind-to','none','-n','1',str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
    os.sched_setaffinity(0,{a.cpu});resource.setrlimit(resource.RLIMIT_AS,(12*1024**3,12*1024**3))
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
            if guard is None and (rss>12*1024**3 or available<6*1024**3):
                stat=Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split();assert int(stat[19])==birth
                guard='Owned preparation exceeded12GiB aggregate RSS or free-memory reserve fell below6GiB.';os.kill(child.pid,signal.SIGTERM)
            time.sleep(.5)
    verified={v['rank'] for v in observed.values()}=={0} and all(set(v['libraries'].values())=={digest} for v in observed.values())
    paths=[Path(__file__),*dependencies(),manifest,source,deck,Path(p['reference_mesh_runtime_path']),app,library,log]
    paths += [base.with_suffix(s) for s in ['.e','.csv'] if base.with_suffix(s).exists()]
    history=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    result=dict(scope=__doc__,measured_mesh_metadata=mesh_metadata,parameters=p,command=command,exit_code=child.returncode,history=history,input_sha256=sha(deck),
        library_sha256=digest,library_unchanged=sha(library)==digest,all_ranks_library_verified=verified,
        observed_rank_processes=observed,elapsed_seconds=time.time()-started,resource_guard=guard,
        own_equilibrium_and_domain_audits_required=True,hydraulic_or_spatial_convergence_verified=False,
        bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,flush=True)
    assert child.returncode==0 and verified and sha(library)==digest

if __name__=='__main__':main()
