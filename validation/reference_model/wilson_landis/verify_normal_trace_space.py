"""Independent boundary normal-moment space, before MOOSE implementation.

Test pressure/reaction work and tangential freedom on the actual curved
QUAD9 reference boundary, including a finite affine deformation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from circular_mesh import quarter_disk


def operator(points,boundary,F):
    edges=[np.array(ids)-1 for tag,ids in boundary if tag==4]
    ids=np.unique(np.concatenate(edges));lookup={node:i for i,node in enumerate(ids)}
    B=np.zeros((2*len(edges),2*len(ids)))
    nodes,weights=np.polynomial.legendre.leggauss(5)
    cofactor=np.linalg.det(F)*np.linalg.inv(F).T
    for k,edge in enumerate(edges):
        xy=points[edge];local=np.zeros((2,2,3))
        for s,w in zip(nodes,weights):
            N=np.array([s*(s-1)/2,s*(s+1)/2,1-s*s]);dN=np.array([s-.5,s+.5,-2*s])
            tangent=dN@xy;normal_ds=np.array([tangent[1],-tangent[0]])
            multiplier=np.array([(1-s)/2,(1+s)/2])
            area=cofactor@normal_ds
            local+=w*multiplier[:,None,None]*area[None,:,None]*N[None,None,:]
        for a,node in enumerate(edge):
            for c in range(2):B[2*k:2*k+2,c*len(ids)+lookup[node]]+=local[:,c,a]
    return B,ids


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',default='normal-trace-space-r1');args=parser.parse_args()
    evidence=Path('validation/evidence/reference-model')/(args.name+'.json');assert not evidence.exists()
    runtime=Path('.agent-runtime/reference-model/wilson-landis')/args.name;assert not runtime.exists();runtime.mkdir(parents=True)
    rng=np.random.default_rng(20261204);records=[]
    for n in [4,8,16]:
        path=runtime/f'n{n}.msh';points,quads,boundary=quarter_disk(path,cells=n,radial_cells=2*n)
        for F in [np.eye(2),np.array([[1.04,.17],[-.03,.98]])]:
            B,ids=operator(points,boundary,F)
            row_norm=np.linalg.norm(B,axis=1);A=B/row_norm[:,None]
            singular=np.linalg.svd(A,compute_uv=False);assert singular[-1]>.05,singular[-1]
            x=points[ids];tangent=np.array([-x[:,1],x[:,0]]).T@F.T
            target=np.r_[tangent[:,0],tangent[:,1]]
            q=target-A.T@np.linalg.solve(A@A.T,A@target)
            moments=B@q;defect=np.linalg.norm(moments)/max(1.,np.linalg.norm(B)*np.linalg.norm(q))
            retained=np.linalg.norm(q)/np.linalg.norm(target)
            pressure=rng.normal(size=B.shape[0]);reaction=rng.normal(size=B.shape[0])
            pressure_work=float(pressure@moments);reaction_work=float(reaction@moments)
            scale=max(1.,np.linalg.norm(B)*np.linalg.norm(q)*max(np.linalg.norm(pressure),np.linalg.norm(reaction)))
            assert defect<1e-13 and abs(pressure_work)/scale<1e-13 and abs(reaction_work)/scale<1e-13
            assert retained>.9,retained
            wrong_defect=None
            if not np.array_equal(F,np.eye(2)):
                wrong,_=operator(points,boundary,np.eye(2));C=wrong/np.linalg.norm(wrong,axis=1)[:,None]
                wrong_q=target-C.T@np.linalg.solve(C@C.T,C@target)
                wrong_defect=float(np.linalg.norm(B@wrong_q)/np.linalg.norm(B@target))
                assert wrong_defect>.1,wrong_defect
            records.append(dict(n=n,F=F.tolist(),multiplier_dofs=B.shape[0],flux_trace_dofs=B.shape[1],
                minimum_row_normalized_singular_value=float(singular[-1]),relative_moment_defect=float(defect),
                pressure_work=pressure_work,reaction_work=reaction_work,work_normalization=scale,
                fraction_of_tangential_motion_retained=float(retained),omitted_pullback_relative_defect=wrong_defect,
                mesh=str(path),mesh_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    evidence.write_text(json.dumps(dict(scope='Independent curved-boundary DG1 multiplier/CG2 flux trace space and pressure/reaction work identity. No MOOSE object, bulk flow or phase-mass conservation result.',
        result='Full row rank at tested resolutions, weak zero normal moments and retained tangential motion. The tests do not assert pointwise zero normal flux.',
        cases=records,source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),Path(__file__).with_name('circular_mesh.py')]}),indent=2)+'\n')
    print(evidence,min(r['fraction_of_tangential_motion_retained'] for r in records))


if __name__=='__main__':main()
