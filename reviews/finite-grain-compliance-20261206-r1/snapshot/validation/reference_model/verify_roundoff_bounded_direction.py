"""Qualify coefficient directions within the material's existing 32-epsilon interval.

Use raw coefficients below zero and above one, keep them unchanged, and
compare the diagnostic direction and actions against independent Q1
quadrature. A crossing step must still be rejected. No physical gate changes.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from recover_late_jacobian_log import recover


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True); args=parser.parse_args()
    E=Path('validation/evidence/reference-model'); source=E/'bounded-late-jacobian-known-states-r2.json'
    qualified=json.loads(source.read_text()); assert qualified['passed']
    sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for path,digest in qualified['bindings'].items(): assert sha(path)==digest,path
    app=Path('.agent-runtime/bounded-late-jacobian-cohort-r1/moose_app/four_phase_fracture-opt').resolve()
    library=(app.parent/'lib/libfour_phase_fracture-opt.so.0').resolve()
    assert sha(library)==qualified['library_sha256']
    template=Path('.agent-runtime/reference-model/bounded-late-jacobian-known-states-r2/affine-endpoints.i')
    runtime=Path('.agent-runtime/reference-model')/args.name;runtime.mkdir(exist_ok=False)
    output=E/(args.name+'.json');assert not output.exists()
    tol=32*np.finfo(float).eps;lower=-tol;upper=1+tol
    values=np.array([-1e-20,.25,1+4*np.finfo(float).eps,.75])
    assert values.min()<0 and values.max()>1 and np.all(values>=lower) and np.all(values<=upper)
    records=[];paths=[Path(__file__),source,template,app,library]
    env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
    for reject in [False,True]:
        label='reject' if reject else 'admissible';deck=runtime/(label+'.i');log=runtime/(label+'.log')
        prefix=(runtime/(label+'-direction')).resolve();text=template.read_text()
        text=text.replace("expression = '.3*x+.7*y'","expression = '-1e-20+.25*x+.75*y+8.881784197001252e-16*x*y'")
        text=text.replace('  probe_bounded_variables = p\n',f'  probe_bounded_variables = p\n  probe_lower_bound = {lower:.17g}\n  probe_upper_bound = {upper:.17g}\n')
        text=re.sub(r'^  probe_direction_output = .*$',f'  probe_direction_output = {prefix}',text,flags=re.M)
        if reject:text=text.replace("probe_steps = '1e-4 1e-6 1e-8'","probe_steps = '1'")
        deck.write_text(text);observed=None
        with log.open('x') as stream:
            child=subprocess.Popen([str(app),'--n-threads=1','-i',str(deck)],stdout=stream,stderr=subprocess.STDOUT,env=env)
            while child.poll() is None:
                try:
                    libs={v.split()[-1] for v in Path('/proc',str(child.pid),'maps').read_text().splitlines() if 'libfour_phase_fracture-opt.so.' in v}
                    if libs:observed={p:sha(p) for p in libs}
                except OSError:pass
                time.sleep(.02)
        assert child.returncode!=0 and observed and set(observed.values())=={qualified['library_sha256']}
        content=log.read_text();paths += [deck,log]+list(runtime.glob(label+'-direction.*.csv'))
        if reject:
            assert 'Bounded diagnostic step crosses a coefficient bound' in content
            assert 'JACOBIAN_ACTION_PROBE_COMPLETE' not in content
            records.append(dict(label=label,expected_bound_rejection=True,exit_code=child.returncode));continue
        result=recover(content);assert result['completion_marker_present'] and len(result['actions'])==6
        rows=list(csv.DictReader(Path(str(prefix)+'.p.0.csv').open()))
        coordinates=[(0.,0.),(1.,0.),(1.,1.),(0.,1.)]
        ordered=[next(r for r in rows if (float(r['x']),float(r['y']))==xy) for xy in coordinates]
        dofs=np.array([int(r['dof']) for r in ordered]);actual=np.array([float(r['direction']) for r in ordered])
        expected=(values-lower)*(upper-values)*np.sin(.73*(dofs+1));expected/=abs(expected).max()
        np.testing.assert_allclose(actual,expected,rtol=2e-14,atol=1e-30)
        for h in [1e-4,1e-6,1e-8]:
            assert np.all(values-h*actual>=lower) and np.all(values+h*actual<=upper)
        M=np.zeros((4,4));nodes,weights=np.polynomial.legendre.leggauss(4)
        for x,wx in zip(nodes,weights):
            for y,wy in zip(nodes,weights):
                N=np.array([(1-x)*(1-y),(1+x)*(1-y),(1+x)*(1+y),(1-x)*(1+y)])/4
                M+=wx*wy/4*np.outer(N,N)/(1+N@values)
        norms=dict(p=float(np.linalg.norm(M@actual)),a=2.)
        error=max(abs(r['action_norm']-norms[r['variable']]) for r in result['actions'])
        assert error<1e-13 and max(r['relative_error'] for r in result['actions'])<2e-8
        records.append(dict(label=label,raw_base_coefficients=values.tolist(),direction=actual.tolist(),
                            maximum_action_norm_error=error,actions=result['actions'],base_coefficients_clipped=False))
    paths += [app.parent/'src/materials/ADReferenceDamageEnergy.C']
    output.write_text(json.dumps(dict(scope=__doc__,passed=True,records=records,
        lower_bound=float(lower),upper_bound=float(upper),material_roundoff_allowance=float(tol),
        material_allowance_unchanged=True,action_norm_gate=1e-13,relative_FD_gate=2e-8,
        library_sha256=qualified['library_sha256'],bindings={str(p):sha(p) for p in paths}),indent=2)+'\n')
    print(output,True,flush=True)


if __name__=='__main__':main()
