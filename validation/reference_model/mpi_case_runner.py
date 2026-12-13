"""Observed MPI execution and exact-input replay of a completed MOOSE case.

Rank processes, loaded application libraries, inputs and outputs are recorded.
A successful replay is an execution control, not propagation convergence.
"""
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,time

RANKS=4

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def descendants(pid):
    pending=[pid];seen=set()
    while pending:
        child=pending.pop()
        if child in seen:continue
        seen.add(child)
        try:pending.extend(map(int,Path(f'/proc/{child}/task/{child}/children').read_text().split()))
        except FileNotFoundError:pass
    return seen


def run(app,deck,base,runtime,name,parameters):
    app=Path(app).resolve();lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve();digest=sha(lib)
    command=['mpiexec','-n',str(RANKS),str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
    env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
    log=runtime/(name+'.log');observed={}
    with log.open('w') as f:
        child=subprocess.Popen(command,env=env,stdout=f,stderr=subprocess.STDOUT)
        (runtime/(name+'-handle.json')).write_text(json.dumps(dict(pid=child.pid,command=command),indent=2)+'\n')
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc=Path('/proc')/str(pid)
                    loaded={str(Path(v.split()[-1]).resolve()) for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                    if not loaded or str(pid) in observed:continue
                    rank=[v.split(b'=',1)[1] for v in (proc/'environ').read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')]
                    observed[str(pid)]=dict(birth_ticks=int((proc/'stat').read_text().rsplit(')',1)[1].split()[19]),rank=int(rank[0]) if rank else None,libraries={p:sha(p) for p in loaded})
                except (FileNotFoundError,ProcessLookupError):pass
            time.sleep(.1)
    rank_ids={v['rank'] for v in observed.values()};verified=rank_ids==set(range(RANKS)) and all(set(v['libraries'].values())=={digest} for v in observed.values())
    history=list(csv.DictReader(base.with_suffix('.csv').open())) if base.with_suffix('.csv').exists() else []
    paths=[Path(__file__),deck,log,app,lib]+[base.with_suffix(s) for s in ['.e','.csv'] if base.with_suffix(s).exists()]
    for key in ['reference_mesh_runtime_path','physical_case_manifest','mpi_entrypoint_source']:
        if parameters.get(key):paths.append(Path(parameters[key]))
    for key in ['prepared_from','preparation_initial_guess']:
        if parameters.get(key):paths += [Path('validation/evidence/reference-model')/(parameters[key]+'.json'),Path('build/reference-model')/(parameters[key]+'.e')]
    target=Path('validation/evidence/reference-model')/(name+'.json');assert not target.exists()
    receipt=dict(scope=__doc__,parameters=dict(parameters,mpi_ranks=RANKS),exit_code=child.returncode,history=history,
        input_sha256=sha(deck),library_sha256=digest,library_unchanged=sha(lib)==digest,
        observed_rank_processes=observed,all_ranks_library_verified=verified,command=command,
        bindings={str(p):sha(p) for p in paths})
    target.write_text(json.dumps(receipt,indent=2)+'\n');print(target,'exit',child.returncode,'ranks verified',verified,flush=True)
    if child.returncode or not verified or sha(lib)!=digest:raise RuntimeError('Preserve failed MPI execution: '+str(target))
    return receipt


def main():
    global RANKS
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('--name',required=True);p.add_argument('--ranks',type=int,default=4);a=p.parse_args();RANKS=a.ranks
    assert RANKS>0
    E=Path('validation/evidence/reference-model');source=E/(a.source+'.json');old=json.loads(source.read_text());assert old['exit_code']==0
    original=Path('.agent-runtime/reference-model')/a.source/'flow.i';assert sha(original)==old['input_sha256']
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(exist_ok=False);deck=runtime/'flow.i';deck.write_bytes(original.read_bytes())
    parameters=dict(old['parameters'],name=a.name,mpi_replay_source_case=a.source,mpi_replay_source_receipt_sha256=sha(source))
    app=Path(parameters['app']).resolve();assert sha(app.parent/'lib/libfour_phase_fracture-opt.so.0')==old['library_sha256']
    run(app,deck,Path('build/reference-model')/a.name,runtime,a.name,parameters)


if __name__=='__main__':main()
