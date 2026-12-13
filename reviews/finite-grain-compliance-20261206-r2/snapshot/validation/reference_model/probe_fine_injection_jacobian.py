"""Directional tangent diagnostic at the fine fixture's first injected step.

The source-free step uses a fresh same-library equilibrium. The diagnostic
exits deliberately after the first Jacobian action comparison; it is not a
completed flow history or a propagation verification.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,subprocess,time


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);p.add_argument('--variables',nargs='+',default=['ux','uy','pw']);p.add_argument('--steps',nargs='+',type=float,default=[1e-7,1e-8,1e-9]);a=p.parse_args()
    assert all(v in ['ux','uy','pw','pressure_cell','vwx','vwy'] for v in a.variables) and all(h>0 for h in a.steps)
    E=Path('validation/evidence/reference-model');out=E/(a.name+'.json');assert not out.exists()
    source=Path('.agent-runtime/reference-model/conforming-face-nested8-fresh-six-step-r1/flow.i')
    prep=E/'conforming-face-nested8-fresh-six-step-r1-prepare.json';prepared=json.loads(prep.read_text());assert prepared['exit_code']==0
    runtime=Path('.agent-runtime/reference-model')/a.name;runtime.mkdir(exist_ok=False)
    text=source.read_text();assert text.count('  type = FractureProblem\n')==1
    text=text.replace('  type = FractureProblem\n',"  type = FractureJacobianProbeProblem\n  probe_variables = '"+" ".join(a.variables)+"'\n  probe_steps = '"+" ".join(map(str,a.steps))+"'\n  probe_row_blocks = true\n  probe_direction_output = "+str((runtime/'direction').resolve())+'\n')
    deck=runtime/'probe.i';deck.write_text(text);log=runtime/'probe.log'
    app=Path('.agent-runtime/conforming-reference-face-cohort-r1/moose_app/four_phase_fracture-opt').resolve();library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();expected=sha(library);assert prepared['library_sha256']==expected
    observed={};env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
    with log.open('w') as f:
        child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck),'Outputs/file_base=build/reference-model/'+a.name],stdout=f,stderr=subprocess.STDOUT,env=env)
        (runtime/'handle.json').write_text(json.dumps(dict(pid=child.pid),indent=2)+'\n')
        while child.poll() is None:
            try:
                proc=Path('/proc')/str(child.pid)
                if not observed:
                    mapped={str(Path(v.split()[-1]).resolve()) for v in (proc/'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so' in v}
                    if mapped:observed=dict(pid=child.pid,birth_ticks=int((proc/'stat').read_text().rsplit(')',1)[1].split()[19]),libraries={s:sha(s) for s in mapped})
            except FileNotFoundError:pass
            time.sleep(.1)
    content=log.read_text()
    rows=[dict(variable=x,step=float(h),action_norm=float(v),fd_norm=float(f),error_norm=float(e),relative_error=float(r)) for x,h,v,f,e,r in re.findall(r'JACOBIAN_ACTION variable=(\w+) step=(\S+) action_norm=(\S+) fd_norm=(\S+) error_norm=(\S+) relative_error=(\S+)',content)]
    blocks=[dict(column=c,row=r,step=float(h),action_norm=float(v),error_norm=float(e)) for c,r,h,v,e in re.findall(r'JACOBIAN_ROW column=(\w+) row=(\w+) step=(\S+) action_norm=(\S+) error_norm=(\S+)',content)]
    complete=child.returncode!=0 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in content
    paths=[Path(__file__),source,prep,deck,log,app,library,*runtime.glob('direction.*.csv')]
    paths += [p for p in [Path('build/reference-model')/(a.name+suffix) for suffix in ['.e','.csv']] if p.exists()]
    for label in prepared['bindings']:
        if label.endswith('.e'):paths.append(Path(label))
    out.write_text(json.dumps(dict(scope=__doc__,diagnostic_completed=complete,variables=a.variables,steps=a.steps,expected_nonzero_exit=True,exit_code=child.returncode,rows=rows,row_blocks=blocks,observed_process=observed,library_unchanged=sha(library)==expected,history_or_propagation_verified=False,bindings={str(p):sha(p) for p in paths}),indent=2)+'\n');print(out,complete,flush=True)
    assert complete and len(rows)==len(a.variables)*len(a.steps) and observed and set(observed['libraries'].values())=={expected}


if __name__=='__main__':main()
