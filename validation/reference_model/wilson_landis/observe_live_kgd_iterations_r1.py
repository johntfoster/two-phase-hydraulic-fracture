"""Freeze solver-log observations from a verified live KGD owner.

Convergence messages count solver-accepted increments only. They do not
replace damage, mass, work or admissibility audits. Rounded printed times
are labeled as such and cannot establish exact matched loading histories.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,time
from verify_kgd_bracket_prefix import checked,sha
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mpi_case_runner import descendants


def live(h):
    try:
        s=Path('/proc',str(h['pid']),'stat').read_text().rsplit(')',1)[1].split()
        return s[0] not in ['Z','X'] and int(s[19])==h['birth_ticks']
    except FileNotFoundError:
        return False


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--owner',required=True);p.add_argument('--case',required=True)
    p.add_argument('--name',required=True);a=p.parse_args()
    D=Path('.agent-runtime/detached-launches');E=Path('validation/evidence/reference-model')
    handle_path=D/(a.owner+'-handle.json');h=json.loads(handle_path.read_text())
    assert live(h) and sha(h['owner'])==h['owner_sha256']
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/a.case
    input_path=runtime/'input-control.json';control=checked(input_path)
    source=checked(control['source_execution']);library=source['library_sha256']
    rows=[]
    for pid in descendants(h['pid']):
        try:
            proc=Path('/proc',str(pid));libs={v.split()[-1] for v in proc.joinpath('maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
            if libs:
                record=dict(pid=pid,birth_ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19]),affinity=sorted(os.sched_getaffinity(pid)),libraries={v:sha(v) for v in libs})
                assert set(record['libraries'].values())=={library};rows.append(record)
        except FileNotFoundError:
            pass
    assert len(rows)==control['parameters']['mpi_ranks']
    log=runtime/(a.case+'.log');copy=D/(a.name+'-frozen.log');out=E/(a.name+'.json')
    assert not copy.exists() and not out.exists();copy.write_bytes(log.read_bytes())
    text=re.sub(r'\x1b\[[0-9;]*m','',copy.read_text())
    starts=list(re.finditer(r'^Time Step (\d+), time = ([^,]+), dt = ([^\n]+)',text,re.M));records=[]
    for i,m in enumerate(starts):
        block=text[m.end():starts[i+1].start() if i+1<len(starts) else len(text)]
        iterations=re.findall(r'^\s*(\d+) Nonlinear \|R\| = (\S+)',block,re.M)
        records.append(dict(step=int(m[1]),rounded_printed_time=float(m[2]),rounded_printed_dt=float(m[3]),solver_converged='Solve Converged!' in block,solver_failed='Solve Did NOT Converge!' in block,newton_updates=None if not iterations else int(iterations[-1][0]),last_printed_residual=None if not iterations else float(iterations[-1][1]),predictor_applied='Applying predictor with scale factor = 1' in block))
    accepted=[r for r in records if r['solver_converged']]
    result=dict(scope=__doc__,case=a.case,owner_verified_live=live(h),owner_handle=h,actual_workers=rows,observed_unix=time.time(),records=records,solver_accepted_new_increments=len(accepted),accepted_update_range=None if not accepted else [min(r['newton_updates'] for r in accepted),max(r['newton_updates'] for r in accepted)],independent_physical_audits_completed=False,exact_time_history_verified=False,isolated_speedup_measurement=False,full_KGD_validation=False,bindings={str(v):sha(v) for v in [Path(__file__),handle_path,Path(h['owner']),input_path,copy]})
    assert result['owner_verified_live'];out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['solver_accepted_new_increments'],result['accepted_update_range'])


if __name__=='__main__':
    main()
