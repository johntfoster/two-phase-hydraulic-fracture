"""Close an assembled accepted prefix with an actual zero-advance native solve.

The producer's failed exit remains separate. Accept a verified partial-history
schedule as well as the older explicit future-time schedule. Its accepted raw substeps are
joined to the qualified source without changing either file. Decode the actual
native endpoint into a fresh file before allowing physical audits or recovery.
"""
from pathlib import Path
import argparse,copy,csv,json,os,re,shutil,subprocess,sys,time,traceback
import numpy as np
from netCDF4 import Dataset
from replay_kgd_bracket_native import render
from compare_joint_startup_scales import section
from verify_unused_gradient_coupled_parity import read
from verify_kgd_bracket_prefix import checked,sha
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',required=True);parser.add_argument('--name',required=True)
    parser.add_argument('--cpus',type=int,nargs='+',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model');B=Path('build/reference-model/wilson-landis')
    output=E/(args.name+'.json');assert not output.exists()
    proof=Path(args.snapshot);snapshot=checked(proof)
    assert snapshot['snapshot_integrity_verified'] and snapshot['all_former_MPI_workers_terminal']
    assert not snapshot['physical_history_qualified'] and not snapshot['source_case_request_completed']
    failed_path=E/(snapshot['source_case']+'.json');failed=checked(failed_path)
    assert not failed['passed'] and failed['runs'][-1]['resource_guard']=='declared wall limit'
    copies={r['source']:Path(r['archived']) for r in snapshot['preserved_files']}
    plan_path=copies[str(E/(snapshot['source_case']+'-plan.json'))];plan=checked(plan_path)
    source_path=E/(plan['source_case']+'.json');source=checked(source_path)
    suite_path=E/(plan['source_case']+'-constraint-audits-r3-execution.json');suite=checked(suite_path)
    assert suite['passed'] and source['exit_code']==0 and source['exact_prescribed_history_verified']
    for row in suite['stages']:assert checked(row['receipt'])['passed']
    p=copy.deepcopy(source['parameters']);assert p['mpi_ranks']==len(args.cpus)==len(set(args.cpus))==2
    paths=[Path(__file__),proof,failed_path,plan_path,source_path,suite_path]
    result=dict(scope=__doc__,passed=False,original_application_exit_code=failed['runs'][-1]['exit_code'],
                producer_request_completed=False,history_is_assembly_of_prior_accepted_states=True,
                own_six_physical_audits_required=True)
    try:
        left,source_field=read(plan['source_case']);raw,raw_field=read(snapshot['source_case']+'-raw')
        assert sha(raw_field)==snapshot['bindings'][str(copies[str(raw_field)])]
        original=copies[str(Path('.agent-runtime/reference-model/wilson-landis')/snapshot['source_case']/'flow.i')]
        before=original.read_text();scalar=[]
        for match in re.finditer(r'^  \[([^]]+)\]\n(.*?)^  \[\]\n',section(before,'Variables'),re.M|re.S):
            if 'family = SCALAR' in match[2]:
                scalar += [key for key in left['glob'] if key==match[1] or re.fullmatch(re.escape(match[1])+r'_\d+',key)]
        assert scalar
        np.testing.assert_array_equal(left['points'],raw['points'])
        for key in left['conn']:np.testing.assert_array_equal(left['conn'][key],raw['conn'][key])
        for group in ['nodal','cell','masks']:
            assert set(left[group])==set(raw[group])
            for key in left[group]:np.testing.assert_array_equal(left[group][key][-1],raw[group][key][0])
        for key in scalar:assert left['glob'][key][-1]==raw['glob'][key][0]
        assert raw['time'][0]==left['time'][-1]
        if 'partial_history_schedule_proof' in plan:
            schedule_path=Path(plan['partial_history_schedule_proof']);schedule=checked(schedule_path)
            assert schedule['passed'] and schedule['coarse_source_case']==plan['source_case']
            expected=np.asarray(schedule['expected_physical_times'],float)
            np.testing.assert_array_equal(left['time'],expected[:len(left['time'])])
            expected_future=expected[len(left['time']):];paths.append(schedule_path)
            p['partial_history_schedule_proof']=str(schedule_path)
        else:
            expected_future=np.asarray(plan['prescribed_future_physical_times'],float)
        np.testing.assert_array_equal(raw['time'][1:],expected_future[:len(raw['time'])-1])
        times=np.concatenate([left['time'],raw['time'][1:]]);end=float(times[-1]);start=len(left['time'])
        base=B/args.name;assert not base.with_suffix('.e').exists()
        shutil.copy2(source_field,base.with_suffix('.e'))
        with Dataset(base.with_suffix('.e'),'a') as combined,Dataset(raw_field) as fresh:
            assert set(combined.variables)==set(fresh.variables)
            for key,var in combined.variables.items():
                if 'time_step' in var.dimensions:var[start:]=fresh[key][1:]
                elif key not in ['qa_records','info_records']:np.testing.assert_array_equal(var[:],fresh[key][:])
        with Dataset(source_field) as old,Dataset(base.with_suffix('.e')) as combined:
            for key,var in old.variables.items():
                np.testing.assert_array_equal(var[:],combined[key][:start] if 'time_step' in var.dimensions else combined[key][:])
        old_rows=list(csv.DictReader(source_field.with_suffix('.csv').open()))
        raw_rows=list(csv.DictReader(raw_field.with_suffix('.csv').open()))
        assert old_rows[0].keys()==raw_rows[0].keys() and len(old_rows)==start
        with base.with_suffix('.csv').open('x') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(old_rows[0]));writer.writeheader();writer.writerows(old_rows+raw_rows[1:])
        fields,_=read(args.name);np.testing.assert_array_equal(fields['time'],times)
        root=Path('.agent-runtime/reference-model/wilson-landis')/args.name;root.mkdir(exist_ok=False)
        continuation=root/'continuation.i';text,count=re.subn(r'^  end_time = .*$', '  end_time = '+repr(end),before,flags=re.M);assert count==1;continuation.write_text(text)
        decoder_name=args.name+'-actual-native-closure';decoded_base=B/decoder_name
        deck=root/'native-zero.i';deck.write_text(render(before,end,decoded_base))
        checkpoint=Path(snapshot['archived_native_checkpoint']);assert checkpoint.name==snapshot['native_checkpoint_counter']
        app=Path(p['app']).resolve();library=app.parent/'lib/libfour_phase_fracture-opt.so.0';digest=sha(library);assert digest==source['library_sha256']
        command=[str(Path(sys.prefix)/'bin/mpiexec'),'--bind-to','none','-n',str(len(args.cpus)),str(app),'--n-threads=1','-i',str(deck),'--recover',str(checkpoint),'Outputs/file_base='+str(decoded_base)]
        os.sched_setaffinity(0,set(args.cpus));log=root/'native-zero.log';observed={};guard=None;started=time.time()
        with log.open('x') as stream:
            child=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
            while child.poll() is None:
                for pid in descendants(child.pid):
                    try:
                        proc=Path('/proc',str(pid));libs={line.split()[-1] for line in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in line}
                        if not libs or str(pid) in observed:continue
                        rank=int(next(v.split(b'=',1)[1] for v in (proc/'environ').read_bytes().split(b'\0') if v.startswith(b'OMPI_COMM_WORLD_RANK=')))
                        for task in (proc/'task').iterdir():os.sched_setaffinity(int(task.name),{args.cpus[rank]})
                        observed[str(pid)]=dict(rank=rank,libraries={str(f):sha(f) for f in libs})
                    except (OSError,StopIteration):pass
                if guard is None and ('Time Step ' in log.read_text(errors='replace') or time.time()-started>900):
                    guard='Unexpected advance or900-second native closure cap';child.terminate()
                time.sleep(.1)
        verified={r['rank'] for r in observed.values()}==set(range(len(args.cpus))) and all(set(r['libraries'].values())=={digest} for r in observed.values())
        assert child.returncode==0 and verified and guard is None
        decoded,decoded_field=read(decoder_name);assert len(decoded['time'])==1 and decoded['time'][0]==end
        np.testing.assert_array_equal(fields['points'],decoded['points'])
        for key in fields['conn']:np.testing.assert_array_equal(fields['conn'][key],decoded['conn'][key])
        for group in ['nodal','cell','masks']:
            assert set(fields[group])==set(decoded[group])
            for key in fields[group]:np.testing.assert_array_equal(fields[group][key][-1],decoded[group][key][0],err_msg=group+'/'+key)
        for key in scalar:assert fields['glob'][key][-1]==decoded['glob'][key][0],key
        p.update(name=args.name,end=end,comparison_end=end/p['time_scale'],prescribed_time_sequence=times.tolist(),expected_accepted_steps=len(times)-1,native_recovery_used=False,native_restart_used=True,native_restart_from=plan['source_case'],native_restart_start_step=start-1,combined_history_inherited_states=start,source_requested_rank_cpus=source['parameters'].get('requested_rank_cpus'),requested_rank_cpus=list(args.cpus))
        paths += [source_field,raw_field,original,continuation,deck,log,base.with_suffix('.e'),base.with_suffix('.csv'),decoded_field,app,library]
        result.update(passed=True,parameters=p,command=command,exit_code=child.returncode,
            input_sha256=sha(deck),continuation_input=str(continuation),continuation_input_sha256=sha(continuation),
            all_ranks_library_verified=verified,observed_rank_processes=observed,library_sha256=digest,library_unchanged=sha(library)==digest,
            history=old_rows+raw_rows[1:],native_checkpoint_path=str(checkpoint.resolve()),native_displayed_step=int(checkpoint.name),
            combined_history_endpoint_index=len(times)-1,combined_history_inherited_prefix_exact=True,
            exact_prescribed_history_verified=True,zero_new_advances_and_endpoint_unknowns_exact=True,
            full_KGD_agreement_verified=False)
    except Exception as error:result.update(error=repr(error),traceback=traceback.format_exc())
    finally:
        result['bindings']={str(p):sha(p) for p in paths if p.exists()};output.write_text(json.dumps(result,indent=2)+'\n');print(output,result['passed'],flush=True)
    assert result['passed'],result.get('error')


if __name__=='__main__':main()
