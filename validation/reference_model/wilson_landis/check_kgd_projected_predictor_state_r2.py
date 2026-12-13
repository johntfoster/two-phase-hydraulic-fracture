"""Check the bound-projected Newton initial guess without changing accepted fields.

The proposed Newton initial guess extrapolates every solution variable using
its preceding accepted increment. Check damage bounds and material domains at
volume quadrature, face quadrature and corners. This is sampled admissibility,
not an accepted solution or a convergence result. The diagnostic projects only
the Newton initial guess onto the damage bounds; accepted fields stay unchanged.
"""
from pathlib import Path
import json,os,argparse
import numpy as np
from circular_kgd_fields import Fields,edge_point
from verify_kgd_bracket_prefix import checked,sha

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--name',required=True);parser.add_argument('--cpu',type=int,required=True)
    args=parser.parse_args();os.sched_setaffinity(0,{args.cpu});E=Path('validation/evidence/reference-model')
    case=args.case;f=Fields(case);k=len(f.times)-1
    ap=E/(case+'-constraint-audits-r3-execution.json');audit=checked(ap)
    assert audit['passed'] and audit['physical_tolerances_unchanged'];paths=[Path(__file__),f.receipt_path,f.exodus,ap,Path(__file__).with_name('circular_kgd_fields.py')]
    for row in audit['stages']:
        assert checked(row['receipt'])['passed'];paths.append(Path(row['receipt']))
    dt=f.times[k]-f.times[k-1];assert dt>0
    previous_damage=f.nodal['d'][k].copy()
    for values in f.nodal.values():values[k]=2*values[k]-values[k-1]
    for name in ['pressure_cell']:f.cell[name][k]=2*f.cell[name][k]-f.cell[name][k-1]
    f.u[k]=2*f.u[k]-f.u[k-1];f.q[k]=2*f.q[k]-f.q[k-1]
    raw=f.nodal['d'][k].copy()
    projection_path=E/'KGD-predictor-bound-projection-r1.json';projection=checked(projection_path);assert projection['passed'];paths.append(projection_path)
    corners=np.unique(f.conn[:,:4]);projected=np.maximum(previous_damage,np.minimum(raw,1.))
    projected_count=int(np.count_nonzero(projected[corners]!=raw[corners]))
    f.nodal['d'][k]=projected
    d=f.nodal['d'][k];assert np.min(d)>=0 and np.max(d)<=1 and np.min(d-previous_damage)>=0
    minima={key:float('inf') for key in ['J','pore_fraction','mineral_volume','d']};maxima={key:-float('inf') for key in minima}
    elements=np.arange(len(f.conn));q,_=np.polynomial.legendre.leggauss(3)
    points=[(x,y) for x in q for y in q]+[edge_point(side,s) for side in range(4) for s in q]+[(-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.)]
    for x,y in points:
        s=f.state(k,elements,x,y,material=True)
        for key in minima:
            assert np.isfinite(s[key]).all();minima[key]=min(minima[key],float(np.min(s[key])));maxima[key]=max(maxima[key],float(np.max(s[key])))
    assert minima['J']>0 and minima['pore_fraction']>0 and maxima['pore_fraction']<1 and minima['mineral_volume']>0
    result=dict(scope=__doc__,passed=True,source_case=case,source_time=float(f.times[k]),proposed_dt=float(dt),predictor_scale=1.,projected_damage_minimum=float(d.min()),projected_damage_maximum=float(d.max()),minimum_projected_damage_increment=float((d-previous_damage).min()),sampled_extrema=dict(minima=minima,maxima=maxima),reference_sample_locations=len(points),bulk_cells=len(f.conn),accepted_fields_changed=False,accepted_solution_clipping_used=False,bounded_initial_guess_only=True,raw_predictor_range=[float(raw.min()),float(raw.max())],raw_predictor_admissible=bool(raw.min()>=0 and raw.max()<=1),projected_independent_damage_dofs=projected_count,framework_projection_control=str(projection_path),newton_convergence_verified=False,bindings={str(p):sha(p) for p in paths})
    out=E/(args.name+'.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out)

if __name__=='__main__':main()
