"""Check all state columns of the compiled intrinsic pressure-work fixture.

Reaction rows keep prescribed-state variables in the nonlinear system. They
are diagnostic rows, not the mixture mechanics or phase mass balances.
Fluid-row actions include finite geometry, enriched pressure and capillarity,
interior faces, exterior pressure work, intrinsic shear and Darcy drag.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import time

from verify_intrinsic_pressure_operator import block, deck, sha


def jacobian_deck(prefix):
    text=deck('gradient','NINTH',prefix,variable_pressure=True)
    moved=[]
    for name in ('ux','uy','d','pw','sg','p0','s0'):
        match=re.search(r'^  \['+name+r'\]\n.*?^  \[\]\n',text,flags=re.M|re.S)
        assert match,name
        moved.append(match.group())
        text=text[:match.start()]+text[match.end():]
    text=text.replace('[Variables]\n','[Variables]\n'+''.join(moved),1)
    reactions=''.join(block('prescribed_'+name,dict(type='Reaction',variable=name))
                      for name in ('ux','uy','d','pw','sg','p0','s0'))
    text=text.replace('[Kernels]\n','[Kernels]\n'+reactions,1)
    text=text.replace('  type = FractureResidualExportProblem\n',
        "  type = FractureJacobianProbeProblem\n"
        "  probe_variables = 'ux uy d pw sg p0 s0 vgx vgy vwx vwy'\n"
        "  probe_steps = '1e-4 1e-5 1e-6'\n  probe_row_blocks = true\n")
    text=re.sub(r'^  export_(?:variables|prefix) = .*\n','',text,flags=re.M)
    return text


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True)
    parser.add_argument('--app',required=True,type=Path)
    parser.add_argument('--input-only',action='store_true')
    args=parser.parse_args()
    app=args.app.resolve(); source=app.parent.parent/'source-manifest.json'
    manifest=json.loads(source.read_text())
    for name,digest in manifest['all_source_bindings'].items():
        assert sha(app.parent/name)==digest,name
    runtime=Path('.agent-runtime/reference-model')/args.name
    runtime.mkdir(exist_ok=False)
    output=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    inp=runtime/'jacobian.i'; log=runtime/'jacobian.log'
    inp.write_text(jacobian_deck(runtime/'jacobian'))
    if args.input_only:
        print(inp,flush=True);return
    library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    env=dict(os.environ, OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    env.pop('LD_PRELOAD',None)
    observed={}
    with log.open('x') as stream:
        child=subprocess.Popen([str(app),'--n-threads=1','-i',str(inp)],env=env,
            stdout=stream,stderr=subprocess.STDOUT)
        while child.poll() is None:
            try:
                loaded={str(Path(v.split()[-1]).resolve()) for v in
                    Path('/proc',str(child.pid),'maps').read_text().splitlines()
                    if 'libfour_phase_fracture-opt.so' in v}
                if loaded: observed={p:sha(p) for p in loaded}
            except FileNotFoundError:
                pass
            time.sleep(.02)
    message=log.read_text()
    assert child.returncode!=0 and 'JACOBIAN_ACTION_PROBE_COMPLETE' in message,log
    assert observed=={str(library):sha(library)},observed
    actions=[dict(variable=m[0],step=float(m[1]),action_norm=float(m[2]),
        fd_norm=float(m[3]),error_norm=float(m[4]),relative_error=float(m[5])) for m in
        re.findall(r'JACOBIAN_ACTION variable=(\w+) step=(\S+) action_norm=(\S+) fd_norm=(\S+) error_norm=(\S+) relative_error=(\S+)',message)]
    rows=[dict(column=m[0],row=m[1],step=float(m[2]),action_norm=float(m[3]),error_norm=float(m[4])) for m in
        re.findall(r'JACOBIAN_ROW column=(\w+) row=(\w+) step=(\S+) action_norm=(\S+) error_norm=(\S+)',message)]
    assert len(actions)==33 and len(rows)==363,(len(actions),len(rows))
    columns={v['variable'] for v in actions}
    best={name:min(v['relative_error'] for v in actions if v['variable']==name) for name in columns}
    assert max(best.values())<2e-6,best
    fluid_rows=[r for r in rows if r['row'] in ('vgx','vgy','vwx','vwy')]
    best_rows={}
    for column in columns:
        for row in ('vgx','vgy','vwx','vwy'):
            sample=[r for r in fluid_rows if r['column']==column and r['row']==row]
            # A structurally zero action uses an absolute roundoff gate.
            minimum=min(r['error_norm']/max(r['action_norm'],1e-12) for r in sample)
            assert minimum<2e-6,(column,row,sample)
            best_rows[column+'->'+row]=minimum
    for column in ('ux','uy','d','pw','p0','sg','s0'):
        assert max(r['action_norm'] for r in fluid_rows if r['column']==column)>1e-6,column
    paths=[Path(__file__),Path('validation/reference_model/verify_intrinsic_pressure_operator.py'),
        source,inp,log,app,library,Path('validation/intrinsic_pressure_work_traceability.yml')]
    result=dict(passed=True,scope=__doc__,actions=actions,rows=rows,
        best_relative_error_by_column=best,best_fluid_row_scaled_error=best_rows,
        relative_gate=2e-6,zero_action_normalization_floor=1e-12,
        mapped_libraries=observed,exit_code=child.returncode,expected_diagnostic_exit=True,
        physical_trajectory_or_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths})
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
    print(output,max(best.values()),max(best_rows.values()),flush=True)


if __name__=='__main__':
    main()
