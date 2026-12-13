"""Qualify centered affine scaling against independent high-precision inverses.

Include the saved thin-cell failure, manufactured curved cells, invalid maps,
and unchanged low-aspect chord controls. No physical opening is accepted.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import mpmath as mp
from conditioned_opening_geometry import inverse_map,mesh_section,original,shape
from nested_opening_mesh import LOCAL


def precise_inverse(nodes,point):
    mp.mp.dps=70;positions=[(0,0),(1,0),(1,1),(0,1),(2,0),(1,2),(2,1),(0,2),(2,2)]
    values=[[mp.mpf(float(v)) for v in row] for row in nodes]
    target=[mp.mpf(float(v)) for v in point]
    def residual(x,y):
        one=lambda a:[a*(a-1)/2,a*(a+1)/2,1-a*a]
        A,B=one(x),one(y)
        return tuple(sum(A[i]*B[j]*values[k][axis] for k,(i,j) in enumerate(positions))-target[axis]
                     for axis in range(2))
    roots=[mp.findroot(residual,seed,tol=mp.mpf('1e-60')) for seed in [(0,0),(-.7,-.7),(.7,.7)]]
    assert max(abs(roots[0][i]-r[i]) for r in roots for i in range(2))<mp.mpf('1e-50')
    return np.asarray([float(v) for v in roots[0]])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    witnesspath=Path('validation/evidence/reference-model/physical-water-loaded-normal8-16-plan-r1-failure.json')
    witness=json.loads(witnesspath.read_text());w=witness['witness'];records=[]
    old_rejected=False
    try:original.inverse_map(w['current_nodes'],w['point'])
    except original.MeasurementError:old_rejected=True
    assert old_rejected
    cases=[('saved-thin-cell',np.asarray(w['current_nodes']),np.asarray(w['point']))]
    X=np.asarray(LOCAL,float);z=np.array([.13,.21])
    for ratio in [1.,1e3,1e5,1e7]:
        nodes=np.column_stack([3.5+X[:,0]+.02*X[:,1]**2,3.+(X[:,1]+.1*X[:,0]*X[:,1]+.05*X[:,1]**2)/ratio])
        point=shape(*z)[0]@nodes;cases.append((f'curved-aspect-{ratio}',nodes,point))
    for name,nodes,point in cases:
        result=inverse_map(nodes,point);assert result is not None
        expected=precise_inverse(nodes,point);error=float(np.max(abs(result-expected)))
        assert error<2e-10,(name,error)
        records.append(dict(name=name,reference_inverse_error=error,
                            normalized_reference_solution=result.tolist()))
    X=np.asarray(LOCAL,float)
    for ratio in [1.,3.,10.]:
        current=X*np.array([1.,ratio]);origin=[0.,0.];interval=[-.1,.1]
        old=original.mesh_section(current[None,:,:],origin,[0.,1.],interval)
        new=mesh_section(current[None,:,:],origin,[0.,1.],interval)
        assert old==new
    rejected=0
    for nodes in [np.column_stack([X[:,0],-X[:,1]]),np.column_stack([X[:,0],0*X[:,1]])]:
        try:inverse_map(nodes,[0.,0.])
        except original.MeasurementError:rejected+=1
    assert rejected==2
    files=[Path(__file__),Path(__file__).with_name('conditioned_opening_geometry.py'),
           Path(__file__).parent/'wilson_landis/opening_geometry.py',witnesspath]
    result=dict(scope=__doc__,passed=True,records=records,original_failure_reproduced=True,
                low_aspect_chord_ledgers_identical=True,invalid_center_maps_rejected=rejected,
                global_injectivity_certificate=False,physical_opening_resolution_verified=False,
                bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    out.write_text(json.dumps(result,indent=2)+'\n');print(out,True)


if __name__=='__main__':main()
