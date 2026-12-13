"""Re-run moving-wall residual controls on a frozen maintained-source build.

Use the previously qualified analytical input family and Jacobian-report
reader. Twelve solves and two deliberately terminated Jacobian probes check
compilation, registration, interpolation and AD coupling, not fracture flow.
"""
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
import sys
import types

import mpi_case_runner as runner
from verify_solid_following_fluid_boundary import deck_text
from qualify_solid_following_boundary_controls import unique_reports
from accepted_history_snapshot import sha


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',required=True)
    parser.add_argument('--name',required=True)
    parser.add_argument('--cpus',type=int,nargs=2,required=True)
    args=parser.parse_args()
    assert len(set(args.cpus))==2
    E=Path('validation/evidence/reference-model')
    build_path=E/(args.build+'.json')
    build=json.loads(build_path.read_text())
    assert build['passed'] and build['compiled'] and build['snapshot_exact']
    assert build['protected_libraries_and_executable_unchanged']
    for p,h in build['bindings'].items():assert sha(p)==h,p
    app=Path(build['app']);library=app.parent/'lib/libfour_phase_fracture-opt.so.0'
    digest=sha(library);assert digest==build['library_sha256']
    output=E/(args.name+'.json');assert not output.exists()
    os.sched_setaffinity(0,set(args.cpus));os.nice(10)
    launcher=Path(sys.prefix)/'bin/mpiexec'
    assert 'Open MPI) 5.0.8' in subprocess.check_output([str(launcher),'--version'],text=True)
    def launch(command,**kwargs):
        command[:]=['/usr/bin/timeout','90',str(launcher),'--bind-to','none',*command[1:]]
        return subprocess.Popen(command,**kwargs)
    runner.subprocess=types.SimpleNamespace(Popen=launch,STDOUT=subprocess.STDOUT)
    variables=['ux','uy','vwx','vwy'];records=[]
    paths=[Path(__file__),build_path,library,Path('validation/reference_model/verify_solid_following_fluid_boundary.py'),Path('validation/reference_model/qualify_solid_following_boundary_controls.py')]
    trials=[('linear-dt0p1',1,.1,.1,False,False),('quadratic-dt0p1',2,.1,.1,False,False),
        ('linear-dt0p05',1,.05,.1,False,False),('quadratic-dt0p05',2,.05,.1,False,False),
        ('zero-motion',2,.1,0.,False,False),('wrong-displacement-data',2,.1,.1,True,False),
        ('boundary-Jacobian',2,.1,.1,False,True)]
    for ranks in [1,2]:
        runner.RANKS=ranks
        for label,power,dt,amplitude,wrong,probe in trials:
            case=args.name+'-mpi'+str(ranks)+'-'+label
            runtime=Path('.agent-runtime/reference-model')/case;runtime.mkdir(exist_ok=False)
            deck=runtime/'control.i';deck.write_text(deck_text(power,dt,amplitude,wrong,probe))
            try:
                runner.run(app,deck,runtime/'result',runtime,case,
                    dict(app=str(app),stage='maintained-source discrete moving-wall control',
                         mpi_entrypoint_source=str(Path(__file__))))
            except RuntimeError:
                pass
            receipt=E/(case+'.json');run=json.loads(receipt.read_text())
            assert run['all_ranks_library_verified'] and run['library_sha256']==digest and run['library_unchanged']
            log=runtime/(case+'.log');content=log.read_text()
            record=dict(case=case,mpi_ranks=ranks,exit_code=run['exit_code'])
            if probe:
                assert run['exit_code']==1 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in content
                actions=[dict(variable=v,step=float(h),norm=float(n),error=float(e)) for v,h,n,e in re.findall(
                    r'JACOBIAN_ACTION variable=(\w+) step=(\S+) action_norm=(\S+) fd_norm=\S+ error_norm=\S+ relative_error=(\S+)',content)]
                blocks=[dict(column=v,row=r,step=float(h),norm=float(n),error=float(e)) for v,r,h,n,e in re.findall(
                    r'JACOBIAN_ROW column=(\w+) row=(\w+) step=(\S+) action_norm=(\S+) error_norm=(\S+)',content)]
                actions,ac=unique_reports(actions,['variable','step'],{(v,h) for v in variables[:2] for h in [1e-6,1e-7]},ranks)
                blocks,bc=unique_reports(blocks,['column','row','step'],{(v,r,h) for v in variables[:2] for r in variables for h in [1e-6,1e-7]},ranks)
                cross=[r for r in blocks if (r['column'],r['row']) in [('ux','vwx'),('uy','vwy')]]
                assert max(r['error'] for r in actions)<1e-7 and len(cross)==4 and min(r['norm'] for r in cross)>.01
                record.update(passed=True,intentional_probe_exit=True,actions=actions,blocks=blocks,
                    identical_action_copies=ac,identical_block_copies=bc)
            else:
                assert run['exit_code']==0 and len(run['history'])>=4
                errors={v:max(float(r[v+'_error']) for r in run['history'][1:]) for v in variables}
                if wrong:assert max(errors['ux'],errors['uy'])<1e-11 and min(errors['vwx'],errors['vwy'])>1e-3
                else:assert max(errors.values())<1e-11
                record.update(passed=True,errors=errors,wrong_data_rejected=wrong)
            records.append(record);paths += [receipt,deck,log]
            print(case,'passed',flush=True)
    assert sha(library)==digest
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,records=records,
        maintained_source_build_tested=True,library_sha256=digest,
        twelve_solution_exit0_and_two_intentional_probe_exit1=True,
        physical_fracture_or_transport_verified=False,production_adoption=False,
        bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(output,flush=True)


if __name__=='__main__':
    main()
