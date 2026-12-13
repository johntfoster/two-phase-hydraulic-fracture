"""Read back a physically qualified bracket checkpoint with zero advances.

Require the exact archived-prefix certificate first. Compare original nodal,
cell and scalar solution variables and activity masks exactly. Re-evaluated
postprocessors are reported separately. This is restart verification, not a
new coupled trajectory or KGD validation.
"""
from pathlib import Path
import argparse,json,os,re,shutil,subprocess,sys,time,traceback
import numpy as np
from netCDF4 import Dataset
from verify_kgd_bracket_prefix import checked,sha
from compare_joint_startup_scales import section
from verify_unused_gradient_coupled_parity import read
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def render(old,end,base):
    text,count=re.subn(r'^  end_time = .*$', '  end_time = '+repr(end),old,flags=re.M);assert count==1
    pp=section(text,'Postprocessors')
    final_pp,count=re.subn(r'^    execute_on = .*$', '    execute_on = FINAL',pp,flags=re.M)
    assert count==len(re.findall(r'^  \[[^]]+\]',pp,re.M))
    text=text.replace(pp,final_pp)
    outputs=section(text,'Outputs')
    final_outputs=('[Outputs]\n  csv = false\n  exodus = false\n  checkpoint = false\n'
        '  [native_bracket]\n    type = Exodus\n    execute_on = FINAL\n'
        '    file_base = '+str(base)+'\n  []\n[]\n')
    text=text.replace(outputs,final_outputs)
    mesh=section(text,'Mesh');assert 'allow_renumbering' not in mesh
    final_mesh=mesh.replace('[Mesh]\n','[Mesh]\n  allow_renumbering = false\n')
    text=text.replace(mesh,final_mesh)
    restored=text.replace(final_mesh,mesh).replace(final_outputs,outputs).replace(final_pp,pp)
    restored=re.sub(r'^  end_time = .*$',re.search(r'^  end_time = .*$',old,re.M)[0],restored,flags=re.M)
    assert restored==old
    return text


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verified-prefix',required=True);parser.add_argument('--name',required=True)
    parser.add_argument('--cpus',type=int,nargs='+',required=True);parser.add_argument('--input-only',action='store_true')
    a=parser.parse_args();E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis')
    certificate_path=E/(a.verified_prefix+'.json');certificate=checked(certificate_path)
    assert certificate['passed'] and certificate['source_history_completed']
    assert certificate['all_archived_variables_and_masks_exact'] and certificate['all_archived_states_physically_audited']
    snapshot_path=Path(certificate['snapshot']);snapshot=checked(snapshot_path)
    receipt=E/(certificate['case']+'.json');run=checked(receipt);p=run['parameters']
    assert run['exit_code']==0 and run['all_ranks_library_verified'] and run['library_unchanged']
    assert p['mpi_ranks']==snapshot['mpi_ranks']==len(a.cpus)==len(set(a.cpus))
    original=Path(run['command'][run['command'].index('-i')+1]);assert sha(original)==run['input_sha256']
    if 'archived_field' in snapshot:field=Path(snapshot['archived_field'])
    else:field=next(Path(q) for q in snapshot['bindings'] if Path(q).name==certificate['case']+'.e')
    left,_=read(str(field.resolve().with_suffix('')))
    index=certificate['selected_state_index'];end=certificate['selected_time'];assert left['time'][index]==end
    if 'archived_native_checkpoint' in snapshot:checkpoint=Path(snapshot['archived_native_checkpoint'])
    else:checkpoint=Path(snapshot['snapshot_manifest']).parent/B/(certificate['case']+'_cp')/snapshot['checkpoint_step']
    checkpoint=checkpoint.resolve();groups=list(checkpoint.parent.glob(checkpoint.name+'-*'))
    assert {g.name for g in groups}=={checkpoint.name+'-mesh.cpa.gz',*[checkpoint.name+f'-restart-{i}.rd' for i in range(p['mpi_ranks'])]}
    files=[q for g in groups for q in g.rglob('*') if q.is_file()]
    assert files and all(str(q) in {str(Path(k).resolve()) for k in snapshot['bindings']} for q in files)
    app=Path(p['app']).resolve();lib=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    assert sha(lib)==run['library_sha256']==snapshot['source_library_sha256']
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.name;base=B/a.name;out=E/(a.name+'.json')
    assert not runtime.exists() and not base.with_suffix('.e').exists() and not out.exists();runtime.mkdir()
    native_copy=Path('.archive')/(a.name+'-native-source');assert not native_copy.exists()
    assert shutil.disk_usage('.').free>2*1024**3+sum(q.stat().st_size for q in files)
    native_copy.mkdir();copied=[]
    for q in files:
        dest=native_copy/q.relative_to(checkpoint.parent)
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q,dest)
        assert sha(q)==sha(dest);copied.append(dest)
    checkpoint=(native_copy/checkpoint.name).resolve();files+=copied
    deck=runtime/'flow.i';deck.write_text(render(original.read_text(),end,base))
    plan=dict(scope=__doc__,source_case=certificate['case'],selected_time=end,selected_state_index=index,
        verified_prefix=str(certificate_path),snapshot=str(snapshot_path),checkpoint=str(checkpoint),
        only_input_changes=['end_time to selected checkpoint time','FINAL-only diagnostic outputs and postprocessors','disable mesh renumbering'],
        physical_equations_and_parameters_unchanged=True,application_executed=False,
        bindings={str(q):sha(q) for q in [Path(__file__),certificate_path,snapshot_path,receipt,original,deck,field,app,lib,*files]})
    (runtime/'input-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    if a.input_only:print(runtime/'input-plan.json');return
    launcher=Path(sys.prefix)/'bin/mpiexec';assert launcher.exists()
    assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher),'--version'],text=True)
    command=[str(launcher),'--bind-to','none','-n',str(p['mpi_ranks']),str(app),'--n-threads=1',
        '-i',str(deck),'--recover',str(checkpoint),'Outputs/file_base='+str(base)]
    os.sched_setaffinity(0,set(a.cpus));observed={};started=time.time();guard=None;log=runtime/(a.name+'.log')
    with log.open('x') as stream:
        c=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,
            env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
        (runtime/'handle.json').write_text(json.dumps(dict(pid=c.pid,birth_ticks=int(Path('/proc',str(c.pid),'stat').read_text().rsplit(')',1)[1].split()[19]),command=command),indent=2)+'\n')
        while c.poll() is None:
            for pid in descendants(c.pid):
                try:
                    proc=Path('/proc',str(pid));libs={v.split()[-1] for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if not libs or str(pid) in observed:continue
                    rank=int(next(v.split(b'=',1)[1] for v in (proc/'environ').read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                    for task in (proc/'task').iterdir():os.sched_setaffinity(int(task.name),{a.cpus[rank]})
                    observed[str(pid)]=dict(rank=rank,birth_ticks=int((proc/'stat').read_text().rsplit(')',1)[1].split()[19]),libraries={v:sha(v) for v in libs})
                    (runtime/'rank-observations.json').write_text(json.dumps(observed,indent=2)+'\n')
                except (OSError,StopIteration):pass
            if 'Time Step ' in log.read_text(errors='replace') or time.time()-started>300:
                guard='unexpected time advance' if 'Time Step ' in log.read_text(errors='replace') else 'declared300second readback guard'
                c.terminate();c.wait();break
            time.sleep(.1)
    verified=({v['rank'] for v in observed.values()}==set(range(p['mpi_ranks'])) and all(set(v['libraries'].values())=={run['library_sha256']} for v in observed.values()))
    result=dict(scope=__doc__,case=certificate['case'],diagnostic_case=a.name,command=command,exit_code=c.returncode,
        elapsed_seconds=time.time()-started,all_ranks_library_verified=verified,resource_guard=guard,
        exact_native_replay_verified=False,physical_acceptance_established=False,full_KGD_agreement_verified=False)
    paths=[*map(Path,plan['bindings']),runtime/'input-plan.json',log]
    if c.returncode==0 and base.with_suffix('.e').exists():
        paths.append(base.with_suffix('.e'))
        try:
            right,_=read(a.name);assert len(right['time'])==1 and right['time'][0]==end
            np.testing.assert_array_equal(left['points'],right['points']);assert set(left['conn'])==set(right['conn'])
            for key in left['conn']:np.testing.assert_array_equal(left['conn'][key],right['conn'][key])
            errors={}
            for kind in ['nodal','cell']:
                assert set(left[kind])==set(right[kind]),kind
                for key in left[kind]:errors[kind+'/'+key]=float(np.max(abs(left[kind][key][index]-right[kind][key][0])))
            assert set(left['masks'])==set(right['masks'])
            for key in left['masks']:np.testing.assert_array_equal(left['masks'][key][index],right['masks'][key][0])
            scalar_names=[]
            for m in re.finditer(r'^  \[([^]]+)\]\n(.*?)^  \[\]\n',section(original.read_text(),'Variables'),re.M|re.S):
                if 'family = SCALAR' not in m[2]:continue
                keys=[key for key in left['glob'] if key==m[1] or re.fullmatch(re.escape(m[1])+r'_\d+',key)]
                assert keys;scalar_names+=keys
            assert scalar_names and set(left['glob'])==set(right['glob'])
            for key in scalar_names:errors['scalar/'+key]=float(abs(left['glob'][key][index]-right['glob'][key][0]))
            result.update(zero_new_advances=True,solution_field_differences=errors,scalar_solution_names=scalar_names,
                all_solution_fields_and_masks_exact=all(v==0 for v in errors.values()),
                postprocessor_differences={key:float(abs(left['glob'][key][index]-right['glob'][key][0])) for key in left['glob'] if key not in scalar_names})
            result['exact_native_replay_verified']=bool(verified and all(v==0 for v in errors.values()))
        except Exception as error:result.update(comparison_error=repr(error),traceback=traceback.format_exc())
    result['source_and_checkpoint_inputs_unchanged']=all(sha(q)==h for q,h in plan['bindings'].items())
    result['exact_native_replay_verified']=bool(result['exact_native_replay_verified'] and result['source_and_checkpoint_inputs_unchanged'])
    result['bindings']={str(q):sha(q) for q in paths};out.write_text(json.dumps(result,indent=2)+'\n');print(out,flush=True)
    assert result['exact_native_replay_verified']
if __name__=='__main__':main()
