"""Bounded final-interval moving-water overlap in the maintained app.

This replays one existing interval from the old closed history. Field parity
alone does not qualify mass/work, propagation or opening flow.
"""
from pathlib import Path
import copy, csv, json, os, re, shutil, subprocess, sys, time
import numpy as np
from netCDF4 import Dataset, chartostring
from continue_audited_compliant_water import restart_input
from mpi_case_runner import descendants, sha


def checked(path):
    r=json.loads(Path(path).read_text())
    for p,h in r.get('bindings',{}).items():assert sha(p)==h,p
    return r


def main():
    name='localwell-moving-water-maintained-overlap-r1'
    E=Path('validation/evidence/reference-model');B=Path('build/reference-model')
    source='localwell-n48-moving-water-native-to1-r1'
    sp=E/(source+'.json');old=checked(sp)
    chain=E/'localwell-moving-water-through1s-qualified-chain-r1.json';qualified=checked(chain)
    assert qualified['passed'] and qualified['segment_physical_ledgers_passed']
    assert old['exit_code']==0 and old['all_ranks_library_verified']
    p=copy.deepcopy(old['parameters']);assert p['gas']==0 and p['mpi_ranks']==1
    assert p['beta_s']==1/p['material']['K_s'] and p['grain_compliance_choice']=='physical'
    app=Path('.agent-runtime/maintained-pressure-work-source-r1/moose_app/four_phase_fracture-opt').resolve()
    lib=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    assert sha(lib)=='7b03500cb7c2d47735d00dfd4fcc9cdd071a0df74a9da42f5d70879f56bc67af'
    runtime=Path('.agent-runtime/reference-model')/name;runtime.mkdir(exist_ok=False)
    archive=Path('.archive')/(name+'-native-source');archive.mkdir(exist_ok=False)
    cpdir=B/(source+'_cp');groups=list(cpdir.glob('0013-*'));assert len(groups)==2
    for g in groups:
        if g.is_dir():shutil.copytree(g,archive/g.name)
        else:shutil.copy2(g,archive/g.name)
    native=[q for q in archive.rglob('*') if q.is_file()];assert native
    for f in native:assert sha(f)==sha(cpdir/f.relative_to(archive))
    original=Path('.agent-runtime/reference-model')/source/'flow.i'
    assert sha(original)==old['input_sha256']
    end=float(old['history'][-1]['time']);assert end==1.
    with Dataset(B/(source+'.e')) as source_data:start=float(source_data['time_whole'][-2])
    assert abs(start-.95)<1e-12
    mesh=archive/'0013-mesh.cpa.gz';checkpoint=(archive/'0013').resolve()
    text=restart_input(original.read_text(),mesh,checkpoint,start,end,True)
    deck=runtime/'flow.i';deck.write_text(text)
    p.update(name=name,app=str(app),start_time=start,end=end,readback_source=source,
             native_restart_from=source,native_checkpoint_base=str(checkpoint),
             diagnostic_zero_advance=False,overlapping_advance_qualified=False)
    command=['/usr/bin/timeout','900',str(Path(sys.prefix)/'bin/mpiexec'),'--bind-to','none','-n','1',str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base='+str(B/name)]
    plan=runtime/'input-control.json'
    plan.write_text(json.dumps(dict(scope=__doc__,source=str(sp),source_sha256=sha(sp),
        checkpoint_files={str(q):sha(q) for q in native},source_library_sha256=old['library_sha256'],
        target_library_sha256=sha(lib),start_time=start,end_time=end,wall_limit_seconds=900,cpu=0,
        overlap_of_existing_interval=True,command=command,parameters=p),indent=2)+'\n')
    os.sched_setaffinity(0,{0});os.nice(19)
    env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
    log=runtime/(name+'.log');observed={};started=time.time()
    with log.open('x') as stream:
        proc=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=env)
        handle=runtime/'handle.json';handle.write_text(json.dumps(dict(pid=proc.pid,birth_ticks=int(Path('/proc',str(proc.pid),'stat').read_text().rsplit(')',1)[1].split()[19]),command=command),indent=2)+'\n')
        while proc.poll() is None:
            for pid in descendants(proc.pid):
                try:
                    path=Path('/proc',str(pid));libs={str(Path(v.split()[-1]).resolve()) for v in (path/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if not libs or str(pid) in observed:continue
                    rank=int(next(v.split(b'=',1)[1] for v in (path/'environ').read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                    observed[str(pid)]=dict(rank=rank,birth_ticks=int((path/'stat').read_text().rsplit(')',1)[1].split()[19]),libraries={v:sha(v) for v in libs})
                except (OSError,StopIteration):pass
            time.sleep(.05)
    target=B/(name+'.e');paths=[Path(__file__),sp,chain,original,deck,plan,log,app,lib,*native]
    paths += [q for q in [target,(B/name).with_suffix('.csv')] if q.exists()]
    verified={v['rank'] for v in observed.values()}=={0} and all(set(v['libraries'].values())=={sha(lib)} for v in observed.values())
    execution=E/(name+'.json');assert not execution.exists()
    execution.write_text(json.dumps(dict(scope=__doc__,exit_code=proc.returncode,parameters=p,
        elapsed_seconds=time.time()-started,command=command,all_ranks_library_verified=verified,
        history=list(csv.DictReader((B/name).with_suffix('.csv').open())),
        library_unchanged=sha(lib)=='7b03500cb7c2d47735d00dfd4fcc9cdd071a0df74a9da42f5d70879f56bc67af',
        observed_rank_processes=observed,source_library_sha256=old['library_sha256'],library_sha256=sha(lib),
        input_sha256=sha(deck),native_state_internal_history_qualified=False,
        bindings={str(q):sha(q) for q in paths}),indent=2)+'\n')
    assert proc.returncode==0 and verified,(proc.returncode,verified)
    differences={};source_field=B/(source+'.e')
    with Dataset(source_field) as a,Dataset(target) as b:
        assert len(b['time_whole'])==2
        np.testing.assert_allclose(b['time_whole'][:],a['time_whole'][-2:],rtol=0,atol=1e-12)
        for key in ['coordx','coordy','connect1']:
            np.testing.assert_array_equal(a[key][:],b[key][:])
        for namevar,prefix in [('name_nod_var','vals_nod_var'),('name_elem_var','vals_elem_var')]:
            left=list(chartostring(a[namevar][:]));right=list(chartostring(b[namevar][:]));assert left==right
            for i,n in enumerate(left,1):
                key=prefix+str(i)+('eb1' if namevar=='name_elem_var' else '')
                if key not in a.variables:
                    assert key not in b.variables
                    continue
                av,bv=a[key][-2:],b[key][:]
                np.testing.assert_array_equal(np.ma.getmaskarray(av),np.ma.getmaskarray(bv))
                delta=np.ma.filled(av-bv,0);differences[str(n)]=float(np.max(abs(delta)))
    maximum=max(differences.values());assert maximum<5e-11,maximum
    out=E/'localwell-moving-water-maintained-overlap-r1-verification.json';assert not out.exists()
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,case=name,source_case=source,
        zero_new_advances=False,replayed_existing_interval=[start,end],physical_field_differences=differences,maximum_absolute_field_difference=maximum,
        absolute_field_gate=5e-11,source_and_target_geometry_exact=True,
        native_state_internal_history_qualified=False,overlapping_advance_qualified=False,
        physical_propagation_verified=False,opening_resolution_verified=False,
        canonical_manuscript_changed=False,bindings={str(q):sha(q) for q in [Path(__file__),execution,source_field,target]}),indent=2)+'\n')
    print(out,maximum,flush=True)


if __name__=='__main__':main()
