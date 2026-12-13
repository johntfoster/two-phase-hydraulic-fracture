"""Compare the compiled numerical merit with an independent reference integral."""
from pathlib import Path
import argparse
import json
import re
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked,sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--audit',required=True)
    parser.add_argument('--name',required=True);parser.add_argument('--require-search',action='store_true')
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    rp=E/(args.case+'.json');run=checked(rp);assert run['exit_code']==0 and run['all_ranks_library_verified']
    ap=E/(args.audit+'.json');audit=checked(ap);assert audit['passed'] and audit['case']==args.case
    assert run['parameters']['numerical_energy_globalization']
    rows=[]
    for step in audit['steps']:
        matches=[r for r in run['history'] if abs(float(r['time'])-step['numerical_time'])<1e-12]
        assert len(matches)==1
        expected=step['independent_state']['energy']+step['independent_state']['proximal_penalty']
        actual=float(matches[0]['initialization_merit']);error=abs(actual/expected-1)
        rows.append(dict(step=step['numerical_step'],compiled=actual,independent=expected,
                         relative_error=error,passed=error<1e-10))
    log=Path('.agent-runtime/reference-model')/args.case/(args.case+'.log')
    search=[]
    for values in re.findall(r'STATIC_ENERGY_STEP old=(\S+) new=(\S+) work=(\S+) lambda=(\S+) cuts=(\d+) fallback=(\d+)',log.read_text(errors='replace')):
        old,new,work,lam=map(float,values[:4]);allowance=32*np.finfo(float).eps*max(abs(old),1e-10)
        search.append(dict(old=old,new=new,projected_gradient_work=work,step_fraction=lam,
                           cuts=int(values[4]),gradient_fallback=bool(int(values[5])),
                           passed=bool(work<0 and new<=old+1e-4*work+allowance and new<=old+allowance)))
    passed=all(r['passed'] for r in rows+search) and (bool(search) or not args.require_search)
    out=E/(args.name+'.json');assert not out.exists()
    paths=[Path(__file__),rp,ap,log]
    out.write_text(json.dumps(dict(scope=__doc__,passed=passed,case=args.case,
        numerical_merit_values=rows,accepted_searches=search,search_required=args.require_search,
        independent_finite_difference_gradient_control_still_required=True,
        fine_initialization_qualified=False,physical_opening_gate9_qualified=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out,passed,flush=True);assert passed


if __name__=='__main__':main()
