"""Independent polynomial and rejection controls for graded KGD trace lookup."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from rectangular_core_lookup import RectangularCore
from circular_kgd_fields import basis


def cells(x, y):
    result=[]
    for b,d in zip(y[:-1],y[1:]):
        for a,c in zip(x[:-1],x[1:]):
            corners=np.array([[a,b],[c,b],[c,d],[a,d]])
            result.append(np.concatenate([corners,(corners+np.roll(corners,-1,axis=0))/2,
                                          np.array([[(a+c)/2,(b+d)/2]])]))
    return np.array(result)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    records=[];paths=[Path(__file__),Path(__file__).with_name('rectangular_core_lookup.py'),
                       Path(__file__).with_name('circular_kgd_fields.py'),Path(__file__).resolve().parents[1]/'transverse_mesh.py',
                       Path(__file__).with_name('circular_mesh.py')]
    for label,x,y in [('uniform',np.linspace(0,3,7),np.linspace(0,1.2,5)),
                       ('graded',np.array([0,.03,.2,.9,1.4,3]),np.array([0,.001,.04,.1,.35,1.2]))]:
        X=cells(x,y)
        # A valid exterior cell is outside the declared core and must be ignored.
        exterior=cells([3,4],[0,1.2]);all_cells=np.concatenate([X,exterior])
        # Shuffle cell order so neither row-major numbering nor source mesh tags locate the trace.
        order=np.random.default_rng(721).permutation(len(all_cells));all_cells=all_cells[order]
        core=RectangularCore(all_cells,3,1.2)
        points=np.array([(u,v) for u in np.r_[x,(x[:-1]+x[1:])/2,np.linspace(0,3,47)]
                         for v in np.r_[y,(y[:-1]+y[1:])/2,np.linspace(0,1.2,21)]])
        e,xi,eta=core.locate(points[:,0],points[:,1]);N,G,P,B=basis(xi,eta)
        mapped=np.einsum('en,eni->ei',N,all_cells[e])
        polynomial=lambda z:1+.2*z[...,0]-.3*z[...,1]+.17*z[...,0]**2+.11*z[...,0]*z[...,1]-.23*z[...,1]**2
        q2=np.einsum('en,en->e',N,polynomial(all_cells[e]))
        # Continuous bilinear pressure plus a deliberately discontinuous cell constant.
        pressure=lambda z:2+.4*z[...,0]+.7*z[...,1]+.13*z[...,0]*z[...,1]
        q1=np.einsum('en,en->e',P,pressure(all_cells[e,:4]))
        cell_values=np.arange(len(all_cells))*.31
        sampled_pressure=q1+cell_values[e]
        pressure_error=float(np.max(abs(sampled_pressure-(pressure(points)+cell_values[e]))))
        i=np.minimum(np.searchsorted(x,points[:,0],side='right')-1,len(x)-2)
        j=np.minimum(np.searchsorted(y,points[:,1],side='right')-1,len(y)-2)
        expected_lower=np.column_stack([x[i],y[j]])
        side_error=float(np.max(abs(all_cells[e,0]-expected_lower)))
        errors={'mapping':float(np.max(abs(mapped-points))),
                'quadratic_displacement':float(np.max(abs(q2-polynomial(points)))),
                'enriched_pressure':pressure_error,'one_sided_cell_selection':side_error}
        assert max(errors.values())<5e-14,errors
        rejected=[]
        for point in [(-1e-8,.5),(3+1e-8,.5),(1.,-1e-8),(1.,1.2+1e-8),(np.nan,.5)]:
            try:core.locate(*point)
            except ValueError:rejected.append(repr(point))
            else:raise AssertionError('Outside/nonfinite point was accepted.')
        for kind,bad in [('missing',all_cells[np.arange(len(all_cells))!=np.flatnonzero(order==0)[0]]),
                         ('warped',all_cells.copy())]:
            if kind=='warped':bad[np.flatnonzero(order==0)[0],8,0]+=1e-4
            try:RectangularCore(bad,3,1.2)
            except ValueError:rejected.append(kind)
            else:raise AssertionError('Invalid core was accepted: '+kind)
        records.append(dict(mesh=label,points=len(points),errors=errors,rejected=rejected,shuffled_cell_numbering=True,exterior_excluded=True))
    sha=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,gate=5e-14,records=records,
                                  physical_surface_identification_verified=False,
                                  bindings={str(path):sha(path) for path in paths}),indent=2)+'\n')
    print(out,True,records,flush=True)


if __name__=='__main__':main()
