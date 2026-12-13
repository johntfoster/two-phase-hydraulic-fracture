"""Measure frozen Newton, reversed and diagonal directions without accepting updates."""
from pathlib import Path
import argparse,csv,json,math,os,re,resource,subprocess,time
from mpi_case_runner import descendants,sha

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-receipt',required=True);p.add_argument('--build-receipt',required=True)
    p.add_argument('--name',required=True);p.add_argument('--cpu',type=int,required=True);p.add_argument('--wall',type=int,default=1800)
    a=p.parse_args();E=Path('validation/evidence/reference-model');folder=Path('.agent-runtime/reference-model')/a.name
    out=E/(a.name+'.json');assert not out.exists() and not folder.exists();folder.mkdir()
    source_path=Path(a.input_receipt);source=json.loads(source_path.read_text());original=Path(source['deck']);assert sha(original)==source['deck_sha256']
    bp=Path(a.build_receipt);build=json.loads(bp.read_text());assert build['passed'] and build['protected_libraries_and_executable_unchanged']
    app=Path(build['app']);lib=app.parent/'lib/libfour_phase_fracture-opt.so.0';assert sha(lib)==build['library_sha256']
    text=original.read_text();assert text.count('type = StaticEnergyLineSearch')==1
    modified=text.replace('type = StaticEnergyLineSearch','type = StaticEnergyLineSearch\n    frozen_direction_probe = true');deck=folder/'probe.i';deck.write_text(modified)
    assert modified.replace('\n    frozen_direction_probe = true','')==text
    os.sched_setaffinity(0,{a.cpu});os.nice(10);resource.setrlimit(resource.RLIMIT_AS,(20*1024**3,20*1024**3))
    base=Path('build/reference-model')/a.name;log=folder/'probe.log';observed={}
    command=['/usr/bin/timeout','--signal=TERM','--kill-after=10s',str(a.wall),'/home/jfoster/miniconda3/envs/moose/bin/mpiexec','--bind-to','none','-n','1',str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(base)]
    started=time.time()
    with log.open('x') as stream:
        child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
        handle=folder/'handle.json';handle.write_text(json.dumps(dict(pid=child.pid,birth_ticks=int(Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()[19]),command=command),indent=2)+'\n')
        while child.poll() is None:
            for pid in descendants(child.pid):
                try:
                    proc=Path('/proc',str(pid));loaded={r.split()[-1] for r in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in r}
                    if loaded and str(pid) not in observed:
                        observed[str(pid)]=dict(birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]),libraries={q:sha(q) for q in loaded})
                except (OSError,ProcessLookupError):pass
            time.sleep(.2)
    content=log.read_text(errors='replace');parse=lambda line:{k:float(v) for k,v in re.findall(r'(\w+)=([^\s]+)',line)}
    initial=[parse(r) for r in content.splitlines() if 'FROZEN_DIRECTION_INITIAL ' in r]
    directions=[parse(r) for r in content.splitlines() if 'FROZEN_DIRECTION candidate=' in r]
    trials=[parse(r) for r in content.splitlines() if 'FROZEN_DIRECTION_TRIAL ' in r]
    restored=[parse(r) for r in content.splitlines() if 'FROZEN_DIRECTION_PROBE_COMPLETE ' in r]
    complete=len(initial)==1 and len(directions)==3 and len(trials)==12 and len(restored)==1
    if initial:
        for row in trials:
            row['domain_admissible']=math.isfinite(row['merit'])
            if row['domain_admissible']:
                row['energy_change']=row['merit']-initial[0]['merit'];row['linear_prediction_error']=row['energy_change']-row['work']
                row['relative_work_error']=abs(row['linear_prediction_error'])/abs(row['work']) if row['work'] else None
            else:
                row['merit']=None;row['energy_change']=None;row['linear_prediction_error']=None;row['relative_work_error']=None
    verified=bool(observed) and all(set(r['libraries'].values())=={build['library_sha256']} for r in observed.values())
    no_update='STATIC_ENERGY_STEP ' not in content
    passed=complete and verified and no_update and child.returncode!=0 and child.returncode!=124 and restored[0]['restored']==initial[0]['merit']
    paths=[Path(__file__),source_path,original,bp,deck,log,handle,app,lib]
    paths.extend(base.with_suffix(s) for s in ['.e','.csv'] if base.with_suffix(s).exists())
    result=dict(scope=__doc__,passed=passed,exit_code=child.returncode,elapsed_seconds=time.time()-started,command=command,
        input_only_enables_frozen_probe=True,source_original_initial_state=True,terminal_unsaved_Newton_state_reconstructed=False,
        initial=initial,directions=directions,trials=trials,restored=restored,no_update_accepted=no_update,
        diagnostic_termination_expected=True,observed_processes=observed,loaded_library_verified=verified,
        physical_equilibrium_verified=False,physical_opening_resolution_verified=False,bindings={str(q):sha(q) for q in paths})
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');print(out,passed,flush=True);assert passed
if __name__=='__main__':main()
