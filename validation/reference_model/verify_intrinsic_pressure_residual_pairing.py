"""Pair exported compiled pressure rows with independent finite-material work.

The exported state has zero fluid and skeleton velocities. Consequently its
fluid residual contains pressure work alone. Nonzero continuous quadratic
tests exercise the volume, enriched-pressure face and exterior terms.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from intrinsic_pressure_work import Reference
from verify_intrinsic_pressure_work_reader import fixture,sha


def fields(variable):
    X,u,d,pw,p0,S,s0,tests,data,_=fixture('two-fluid' if variable else 'water')
    x,y=X[...,0],X[...,1]
    bubble=np.where(x>1,(x-1)*(2-x),0.)
    u=np.stack([.03*x*x+.04*x*y+.02*bubble,
                .02*y*y-.01*x*y+.01*bubble*y*(1-y)],axis=-1)
    x,y=x[:,:4],y[:,:4]
    d=.35+.04*x-.03*y+.02*x*y
    if not variable:
        pw[:]=0.;p0[:]=.3;data.capillary_offset=data.capillary_curvature=0.
    return X,u,d,pw,p0,S,s0,tests,data


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operator',required=True)
    parser.add_argument('--name',required=True)
    args=parser.parse_args();E=Path('validation/evidence/reference-model')
    source=E/(args.operator+'.json');output=E/(args.name+'.json')
    assert not output.exists();op=json.loads(source.read_text());assert op['passed']
    analytic_path=E/'intrinsic-pressure-work-reader-controls-r1.json'
    analytic=json.loads(analytic_path.read_text());assert analytic['passed']
    for data in (op,analytic):
        for name,digest in data['bindings'].items():assert sha(name)==digest,name
    runtime=Path('.agent-runtime/reference-model')/args.operator
    records=[];paths=[Path(__file__),source,analytic_path]
    for variable in (False,True):
        X,u,d,pw,p0,S,s0,tests,data=fields(variable)
        for order,q in [('FIFTH',3),('NINTH',5),('THIRTEENTH',7),('SEVENTEENTH',9)]:
            expected=Reference(X,data,.0375,q).work(u,d,pw,p0,S,s0,tests)
            for omission in ([None,'face','exterior'] if variable and q==9 else [None]):
                name=('variable' if variable else 'constant')+'-'+order+'-gradient'+('-omit-'+omission if omission else '')
                terms={a:dict(v) for a,v in expected['per_phase'].items()}
                if omission:
                    for v in terms.values():v['pressure_jump_face' if omission=='face' else 'exterior']=0.
                compiled={a:0. for a in tests}
                for a in tests:
                    for axis,b in enumerate(('x','y')):
                        path=runtime/(name+'.v'+a+b+'.0.csv')
                        assert str(path) in op['bindings'];paths.append(path)
                        rows=list(csv.DictReader(path.open()))
                        assert len(rows)==15 and all(float(r['solution'])==0 for r in rows)
                        for row in rows:
                            x,y=float(row['x']),float(row['y'])
                            test=(.2+.1*x+.07*y+.01*x*x) if axis==0 else (-.04+.03*y+.02*x*y)
                            if a=='g':test*=.7 if axis==0 else -.4
                            compiled[a]+=float(row['residual'])*test
                errors={a:abs(compiled[a]-sum(terms[a].values())) for a in tests}
                assert max(errors.values())<2e-12,(name,errors,compiled,terms)
                records.append(dict(case=name,gauss_points_per_direction=q,per_phase_reader_terms=terms,
                    per_phase_compiled_row_pairing=compiled,maximum_absolute_pairing_error=max(errors.values())))
    paths += [Path('validation/reference_model/intrinsic_pressure_work.py'),
              Path('validation/reference_model/verify_intrinsic_pressure_work_reader.py')]
    result=dict(passed=True,scope=__doc__,records=records,absolute_pairing_gate=2e-12,
        compiled_residual_pairing_verified=True,finite_grain_compliance=.0375,
        all_three_pressure_terms_and_omission_controls_included=True,
        coupled_mass_or_work_verified=False,physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in paths})
    with output.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
    print(output,max(r['maximum_absolute_pairing_error'] for r in records),flush=True)


if __name__=='__main__':main()
