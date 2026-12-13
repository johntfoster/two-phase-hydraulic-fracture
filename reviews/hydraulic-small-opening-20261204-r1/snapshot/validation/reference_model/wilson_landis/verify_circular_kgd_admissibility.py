"""Independently sample finite circular KGD states at volume, face and corner points.

These samples supplement solver-point checks; they do not certify positivity
at every point of a quadratic cell. No clipping or phase appearance is used.
"""
from pathlib import Path
import argparse
import json

import numpy as np

from circular_kgd_fields import Fields, edge_point
from verify_circular_kgd_mass import sha


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--name',required=True)
    p.add_argument('--accepted-prefix-of-failed-run',action='store_true',help='Diagnose saved accepted states while preserving the failed execution status.')
    a=p.parse_args();out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    f=Fields(a.case,allow_failed_prefix=a.accepted_prefix_of_failed_run);elements=np.arange(len(f.conn));q=np.polynomial.legendre.leggauss(3)[0]
    points=[('volume',x,y) for x in q for y in q]
    points += [('face',*edge_point(side,z)) for side in range(4) for z in q]
    points += [('corner',x,y) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    records=[]
    for k,t in enumerate(f.times):
        minimum=dict(volume=1.,face=1.,corner=1.);worst=None;minJ=float('inf');minD=1.;maxD=0.
        for kind,x,y in points:
            s=f.state(k,elements,x,y,material=True)
            local=float(s['pore_fraction'].min());minimum[kind]=min(minimum[kind],local)
            if worst is None or local<worst['pore_fraction']:
                e=int(np.argmin(s['pore_fraction']))
                worst=dict(element=e,kind=kind,local_coordinates=[float(x),float(y)],
                    reference_position=(s['N'][e]@f.X[e]).tolist(),pore_fraction=local,
                    J=float(s['J'][e]),damage=float(s['d'][e]),pressure=float(s['pressure'][e]))
            minJ=min(minJ,float(s['J'].min()));minD=min(minD,float(s['d'].min()));maxD=max(maxD,float(s['d'].max()))
        eps=32*np.finfo(float).eps
        records.append(dict(time=float(t),minimum_pore_fraction=minimum,minimum_J=minJ,
            raw_damage_range=[minD,maxD],worst=worst,
            passed=bool(min(minimum.values())>0 and minJ>0 and minD>=-eps and maxD<=1+eps)))
    result=dict(scope=__doc__,case=a.case,passed=all(r['passed'] for r in records),
        execution_exit_code=f.receipt['exit_code'],accepted_steps=len(f.times)-1,
        requested_end=f.p['end'],last_accepted_time=float(f.times[-1]),
        requested_time_reached=bool(abs(f.times[-1]-f.p['end'])<1e-12),
        diagnostic_scope='accepted_saved_states_of_failed_execution' if f.receipt['exit_code'] else 'completed_execution',
        records=records,points_per_element_per_state=len(points),
        raw_fields_used_without_clipping=True,global_polynomial_positivity_certificate=False,
        bindings={str(p):sha(p) for p in [Path(__file__),Path(__file__).with_name('circular_kgd_fields.py'),
            Path(__file__).with_name('batched_pressure_potential.py'),f.receipt_path,f.exodus]})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,result['passed'],[r['minimum_pore_fraction'] for r in records])
    assert result['passed'],'Preserve failed sampled-admissibility evidence.'


if __name__=='__main__':main()
