"""Diagnose the failed multiplier gate without changing or accepting it."""
from pathlib import Path
import json
import hashlib
import numpy as np
from circular_mesh import quarter_disk
from verify_normal_trace_space import operator


def main():
    out=Path('validation/evidence/reference-model/normal-trace-conditioning-diagnostic-r1.json');assert not out.exists()
    runtime=Path('.agent-runtime/reference-model/wilson-landis/normal-trace-conditioning-diagnostic-r1');assert not runtime.exists();runtime.mkdir(parents=True)
    rng=np.random.default_rng(20261204);records=[]
    for n in [4,8,16,32]:
        path=runtime/f'n{n}.msh';points,_,boundary=quarter_disk(path,cells=n,radial_cells=2*n)
        for F in [np.eye(2),np.array([[1.04,.17],[-.03,.98]])]:
            B,ids=operator(points,boundary,F);A=B/np.linalg.norm(B,axis=1)[:,None]
            U,s,V=np.linalg.svd(A,full_matrices=False)
            rank=int(np.sum(s>s[0]*max(A.shape)*np.finfo(float).eps))
            x=points[ids];target=np.r_[(np.array([-x[:,1],x[:,0]]).T@F.T)[:,0],(np.array([-x[:,1],x[:,0]]).T@F.T)[:,1]]
            q=target-V.T@(V@target);moments=B@q
            pressure=rng.normal(size=len(moments));reaction=rng.normal(size=len(moments))
            scale=max(1.,np.linalg.norm(B)*np.linalg.norm(q)*max(np.linalg.norm(pressure),np.linalg.norm(reaction)))
            works=[float(pressure@moments),float(reaction@moments)]
            assert max(abs(v) for v in works)/scale<1e-13
            wrong=None
            if not np.array_equal(F,np.eye(2)):
                C,_=operator(points,boundary,np.eye(2));C=C/np.linalg.norm(C,axis=1)[:,None]
                _,_,V0=np.linalg.svd(C,full_matrices=False);q0=target-V0.T@(V0@target)
                wrong=float(np.linalg.norm(B@q0)/max(1.,np.linalg.norm(B)*np.linalg.norm(q0)))
            records.append(dict(n=n,F=F.tolist(),rows=A.shape[0],columns=A.shape[1],numerical_rank=rank,
                minimum_row_normalized_singular_value=float(s[-1]),row_normalized_condition_number=float(s[0]/s[-1]),
                pressure_and_reaction_work=works,work_normalization=scale,
                fraction_of_tangential_motion_retained=float(np.linalg.norm(q)/np.linalg.norm(target)),
                omitted_pullback_relative_moment_defect=wrong))
    sources=[Path(__file__),Path(__file__).with_name('verify_normal_trace_space.py'),Path(__file__).with_name('circular_mesh.py')]
    out.write_text(json.dumps(dict(scope='Rank and work diagnostic only. The first0.05 conditioning gate remains failed; uniform stability and a MOOSE normal-flow condition are not established.',
        cases=records,uniform_stability_established=False,adoption_authorized_by_this_diagnostic=False,
        source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}),indent=2)+'\n')
    print([(r['n'],r['minimum_row_normalized_singular_value']) for r in records],flush=True)


if __name__=='__main__':main()
