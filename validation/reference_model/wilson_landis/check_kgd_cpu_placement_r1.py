"""Reversible CPU-placement trial for owned live KGD jobs.

Only a process/thread affinity mask changes. No signal, field, input,
constitutive law, nonlinear tolerance or numerical acceptance gate changes.
Shared workload timings are operational observations, not isolated speedups.
"""
from pathlib import Path
import hashlib,json,os,re,statistics,time,traceback

E=Path('validation/evidence/reference-model');D=Path('.agent-runtime/detached-launches')
NAME='KGD-replay-viscosity-placement-r1'
TARGET=dict(pid=407844,birth_ticks=34661383)
PARTNERS=[dict(pid=1445182,birth_ticks=37888687),dict(pid=1445183,birth_ticks=37888687)]
CASES=['KGD-coarse-fine-history-through0p09002-r2','KGD-low-storage-viscosity-profile-t2p51002-r1']

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def live(h):
    try:
        f=Path('/proc',str(h['pid']),'stat').read_text().rsplit(')',1)[1].split()
        return f[0] not in ['Z','X'] and int(f[19])==h['birth_ticks']
    except FileNotFoundError:return False

def timings(case):
    p=Path('.agent-runtime/reference-model/wilson-landis')/case/(case+'.log')
    text=re.sub(r'\x1b\[[0-9;]*m','',p.read_text(errors='replace'))
    return [float(v) for v in re.findall(r'Computing Jacobian[^\n]*?\[\s*([\d.]+) s\]',text)]

def tasks():
    assert live(TARGET)
    return {int(p.name):sorted(os.sched_getaffinity(int(p.name))) for p in Path('/proc',str(TARGET['pid']),'task').iterdir()}

def main():
    os.sched_setaffinity(0,{0})
    plan_path=E/(NAME+'-plan.json');result_path=E/(NAME+'.json');restore_path=E/(NAME+'-restore.json')
    handle_path=D/(NAME+'-handle.json');state_path=D/(NAME+'-state.json')
    assert not any(p.exists() for p in [plan_path,result_path,restore_path,handle_path,state_path])
    assert live(TARGET) and all(live(p) for p in PARTNERS)
    original=tasks();assert original and all(v==[6] for v in original.values())
    nice=os.getpriority(os.PRIO_PROCESS,TARGET['pid'])
    before={c:timings(c) for c in CASES};assert all(len(v)>=3 for v in before.values())
    dependencies=[json.loads((D/(n+'-handle.json')).read_text()) for n in ['KGD-coarse-fine-history-r2','KGD-matched-mesh-comparison-r2','KGD-matched-mesh-damage-wakes-r2']]
    self_handle=dict(pid=os.getpid(),birth_ticks=int(Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()[19]),owner=str(Path(__file__)),owner_sha256=sha(__file__))
    handle_path.write_text(json.dumps(self_handle,indent=2)+'\n')
    state=dict(stage='preflight',target=TARGET,passed=False,affinity_restored=False)
    def save():
        state['observed_unix']=time.time();tmp=state_path.with_suffix('.tmp');tmp.write_text(json.dumps(state,indent=2)+'\n');tmp.replace(state_path)
    plan=dict(scope=__doc__,target=TARGET,partners=PARTNERS,original_task_affinities=original,new_affinity=[14,15],nice_unchanged=nice,
        trial_seconds=180,baseline_last_three_jacobian_wall_seconds={c:v[-3:] for c,v in before.items()},
        competing_hypotheses=['Moving the serial work across the two replay CPUs reduces imbalance from sharing only one physical core.','Time sharing and cache migration erase or reverse the expected benefit.'],
        decision='Discard first newly completed mixed-placement Jacobian on each job; retain temporarily only if replay median drops at least10% and viscosity median rises no more than10%, with one full new observation per job. Otherwise restore.',
        restore_after='All three matched replay/comparison/wake owners terminate, or target process terminates; also restore on any trial error.',
        numerical_parameters_changed=False,physical_gates_unchanged=True,dependencies=dependencies,
        bindings={str(Path(__file__)):sha(__file__)})
    plan_path.write_text(json.dumps(plan,indent=2)+'\n');save()
    retained=False;changed=False;error=None;started=time.time()
    try:
        for tid in original:
            assert live(TARGET);os.sched_setaffinity(tid,{14,15})
        changed=True;state.update(stage='measuring_180_second_placement_trial',initial_affinities_after_change=tasks());save()
        while time.time()-started<180:
            assert live(TARGET) and all(live(p) for p in PARTNERS)
            assert os.getpriority(os.PRIO_PROCESS,TARGET['pid'])==nice
            time.sleep(min(10,max(.01,180-(time.time()-started))))
            save()
        records={}
        for c in CASES:
            current=timings(c);assert current[:len(before[c])]==before[c]
            added=current[len(before[c]):];full=added[1:]
            baseline=statistics.median(before[c][-3:])
            records[c]=dict(baseline_median=baseline,newly_completed_jacobians=added,full_new_placement_jacobians=full,
                median=statistics.median(full) if full else None,ratio_to_baseline=statistics.median(full)/baseline if full else None)
        a,b=[records[c] for c in CASES]
        retained=bool(a['median'] is not None and b['median'] is not None and a['ratio_to_baseline']<=.9 and b['ratio_to_baseline']<=1.1)
        result=dict(scope=__doc__,operational_trial_completed=True,records=records,temporary_placement_retained=retained,
            target=TARGET,original_task_affinities=original,trial_affinity=[14,15],nice_unchanged=nice,
            isolated_speedup_verified=False,physical_result_qualified_by_this_trial=False,all_original_physical_gates_still_required=True,
            bindings={str(p):sha(p) for p in [Path(__file__),plan_path]})
        result_path.write_text(json.dumps(result,indent=2)+'\n')
        print(result_path,json.dumps(records),retained,flush=True)
        if retained:
            state.update(stage='temporary_placement_retained_until_replay_owners_end',passed=True);save()
            while live(TARGET) and any(live(h) for h in dependencies):time.sleep(10);save()
    except BaseException as exc:
        error=dict(error=repr(exc),traceback=traceback.format_exc());state.update(error)
        if not result_path.exists():result_path.write_text(json.dumps(dict(scope=__doc__,operational_trial_completed=False,**error,bindings={str(p):sha(p) for p in [Path(__file__),plan_path]}),indent=2)+'\n')
    finally:
        restored={}
        if changed and live(TARGET):
            for tid in list(tasks()):
                try:os.sched_setaffinity(tid,set(original.get(tid,[6])))
                except ProcessLookupError:pass
            restored=tasks();assert all(v==[6] for v in restored.values())
        state.update(stage='placement_trial_finished',passed=error is None,affinity_restored=bool(restored),target_terminated=not live(TARGET));save()
        restore_path.write_text(json.dumps(dict(scope=__doc__,restoration_completed=True,restored_affinities=restored,
            target_terminated=not live(TARGET),timing_decision_retained_placement_temporarily=retained,
            physical_or_numerical_parameters_changed=False,error=error,
            bindings={str(p):sha(p) for p in [Path(__file__),plan_path,result_path]}),indent=2)+'\n')
        print(restore_path,flush=True)

if __name__=='__main__':main()
