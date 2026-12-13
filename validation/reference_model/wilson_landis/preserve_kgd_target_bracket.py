"""Preserve a native state immediately below a requested KGD profile length.

This copies accepted data only. It supplies no physical-audit, exact native
replay, profile-agreement or convergence verdict. Completed-source audits and
an exact prefix/replay check are required before target-refinement reuse.
"""
from pathlib import Path
import argparse,datetime,hashlib,json,shutil
import numpy as np
from netCDF4 import Dataset,chartostring

R=Path('.agent-runtime/reference-model/wilson-landis')
B=Path('build/reference-model/wilson-landis')
D=Path('.agent-runtime/detached-launches')
E=Path('validation/evidence/reference-model')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def inspect(case,target):
    assert target in [25.,50.,75.]
    control=json.loads((R/case/'input-control.json').read_text())
    p=control['parameters'];assert p['regime'] in ['toughness','viscosity']
    assert p['beta_s']==0 and p['mpi_ranks'] in [1,2,4]
    field=B/(case+'.e')
    with Dataset(field) as f:
        times=np.asarray(f['time_whole'][:]);names=chartostring(f['name_nod_var'][:]).tolist()
        x=np.asarray(f['coordx'][:]);y=np.asarray(f['coordy'][:])
        vertices=np.unique(np.asarray(f['connect1'][:,:4])-1)
        ids=vertices[abs(y[vertices])<1e-10];ids=ids[np.argsort(x[ids])]
        damage=np.asarray(f['vals_nod_var'+str(names.index('d')+1)][:,ids])
    assert times[0]==0 and np.all(np.diff(times)>0) and np.all(np.isfinite(damage))
    tips=[]
    for d in damage:
        below=np.flatnonzero(d<.5);assert len(below) and below[0]>0
        j=below[0];a,b=ids[j-1:j+1]
        tips.append(float(x[a]+(.5-d[j-1])*(x[b]-x[a])/(d[j]-d[j-1])))
    above=np.flatnonzero(np.asarray(tips)>=target)
    out=dict(case=case,regime=p['regime'],mpi_ranks=p['mpi_ranks'],target_half_length=target,
        accepted_times_observed=times.tolist(),damage_half_lengths_observed=tips,
        crossing_available=bool(len(above)),last_observed_time=float(times[-1]),
        last_observed_half_length=tips[-1],physical_qualification_claimed=False)
    if len(above):
        upper=int(above[0]);assert upper>0
        lower=upper-1;step=f'{lower:04d}'
        groups=list((B/(case+'_cp')).glob(step+'-*'))
        expected={step+'-mesh.cpa.gz',*[step+f'-restart-{i}.rd' for i in range(p['mpi_ranks'])]}
        out.update(selected_state_index=lower,checkpoint_step=step,
            lower_time=float(times[lower]),lower_half_length=tips[lower],
            upper_time=float(times[upper]),upper_half_length=tips[upper],
            native_lower_checkpoint_available=({g.name for g in groups}==expected))
    return out


def preserve(case,target,controller,name,archive):
    info=inspect(case,target)
    assert info['crossing_available'] and info['native_lower_checkpoint_available']
    owner=json.loads((D/(controller+'-launch.json')).read_text())
    proc=Path('/proc',str(owner['pid']));st=(proc/'stat').read_text().rsplit(')',1)[1].split()
    assert int(st[19])==owner['birth_ticks'] and st[0] not in ['Z','X']
    assert owner['script'].encode() in (proc/'cmdline').read_bytes()
    assert sha(owner['script'])==owner['script_sha256']
    state=json.loads((D/(controller+'-state.json')).read_text())
    cases=[r['case'] for r in state.get('milestone_reports',[])]
    cases+=state.get('active_child',{}).get('command',[])
    assert case in cases,'Case must belong to the verified live producer'
    root=Path(archive);out=E/(name+'.json');assert not root.exists() and not out.exists()
    parameters=json.loads((R/case/'input-control.json').read_text())['parameters']
    library=Path(parameters['app']).resolve().parent/'lib/libfour_phase_fracture-opt.so.0'
    library_digest=sha(library)
    assert library_digest=='f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5'
    cpdir=B/(case+'_cp');groups=list(cpdir.glob(info['checkpoint_step']+'-*'))
    field=B/(case+'.e');csv=B/(case+'.csv')
    files=[field,csv,R/case/'flow.i',R/case/'input-control.json']
    files += [p for g in groups for p in g.rglob('*') if p.is_file()]
    assert all(g.is_dir() and any(p.is_file() for p in g.rglob('*')) for g in groups)
    root.mkdir();bindings={}
    for p in files:
        digest=sha(p);dest=root/p;dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,dest);assert sha(dest)==digest==sha(p),str(p)
        bindings[str(dest)]=digest
    with Dataset(root/field) as f:
        assert f['time_whole'][:].tolist()==info['accepted_times_observed']
    result=dict(scope=__doc__,recorded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        snapshot_integrity_verified=True,source_controller_verified_live=owner,
        source_case=case,source_solution_mutated=False,application_executed_by_snapshot=False,
        source_library_sha256=library_digest,
        complete_source_physical_qualification_claimed=False,
        full_KGD_agreement_verified=False,exact_native_replay_verified=False,
        archived_field=str(root/field),archived_native_checkpoint=str((root/cpdir/info['checkpoint_step']).resolve()),
        required_before_reuse=['Completed source must pass all six physical audits',
            'Verify every archived field and mask against the completed source prefix',
            'Verify selected native checkpoint by exact zero-advance replay',
            'Use matching application and MPI rank count; audit every refined history'],
        **info,bindings=bindings)
    manifest=root/'snapshot.json';manifest.write_text(json.dumps(result,indent=2)+'\n')
    result['bindings'][str(manifest)]=sha(manifest)
    result['bindings'][str(Path(__file__))]=sha(__file__)
    result['bindings'][str(library)]=library_digest
    out.write_text(json.dumps(result,indent=2)+'\n');return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case')
    p.add_argument('--target',required=True,type=float);p.add_argument('--inspect-only',action='store_true')
    p.add_argument('--controller');p.add_argument('--name');p.add_argument('--archive');a=p.parse_args()
    if a.inspect_only:print(json.dumps(inspect(a.case,a.target),indent=2))
    else:
        assert a.controller and a.name and a.archive
        print(preserve(a.case,a.target,a.controller,a.name,a.archive),flush=True)
if __name__=='__main__':main()
