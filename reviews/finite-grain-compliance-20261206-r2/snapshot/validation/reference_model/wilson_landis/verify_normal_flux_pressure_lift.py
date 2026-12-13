"""Constant normal-reaction multiplier with explicit boundary pressure work.

This tests a replacement for the failed DG1 conditioning candidate. It does
not weaken that gate or implement a MOOSE boundary condition.
"""
from pathlib import Path
import json
import hashlib
import numpy as np
from circular_mesh import quarter_disk
from verify_normal_trace_space import operator


def main():
    out=Path('validation/evidence/reference-model/normal-flux-pressure-lift-reference-r1.json');assert not out.exists()
    runtime=Path('.agent-runtime/reference-model/wilson-landis/normal-flux-pressure-lift-reference-r1');assert not runtime.exists();runtime.mkdir(parents=True)
    rng=np.random.default_rng(20261205);records=[]
    for n in [4,8,16,32]:
        path=runtime/f'n{n}.msh';points,_,boundary=quarter_disk(path,cells=n,radial_cells=2*n)
        for F in [np.eye(2),np.array([[1.04,.17],[-.03,.98]])]:
            B1,ids=operator(points,boundary,F)
            B=B1[::2]+B1[1::2];A=B/np.linalg.norm(B,axis=1)[:,None]
            _,s,V=np.linalg.svd(A,full_matrices=False)
            assert s[-1]>.05,s[-1]
            # An arbitrary flux satisfying constant moments need not have
            # zero work against a discontinuous linear pressure trace.
            raw=rng.normal(size=B.shape[1]);q=raw-V.T@(V@raw)
            pressure=rng.normal(size=B1.shape[0]);reaction=rng.normal(size=B.shape[0])
            pressure_lift=float(pressure@B1@q);mass_boundary=-float((B1@q)@pressure)
            reaction_work=float(reaction@B@q)
            scale=max(1.,np.linalg.norm(B1)*np.linalg.norm(q)*max(np.linalg.norm(pressure),np.linalg.norm(reaction)))
            assert abs(pressure_lift+mass_boundary)/scale<1e-13
            assert abs(reaction_work)/scale<1e-13
            assert abs(mass_boundary)/scale>1e-6
            x=points[ids];tangent=np.array([-x[:,1],x[:,0]]).T@F.T;target=np.r_[tangent[:,0],tangent[:,1]]
            tangential=target-V.T@(V@target);retained=np.linalg.norm(tangential)/np.linalg.norm(target)
            assert retained>.9
            records.append(dict(n=n,F=F.tolist(),multiplier_dofs=B.shape[0],flux_dofs=B.shape[1],
                minimum_row_normalized_singular_value=float(s[-1]),
                relative_pressure_mass_work_defect=abs(pressure_lift+mass_boundary)/scale,
                relative_reaction_work=abs(reaction_work)/scale,
                missing_pressure_lift_relative_defect=abs(mass_boundary)/scale,
                fraction_of_tangential_motion_retained=float(retained)))
    source=[Path(__file__),Path(__file__).with_name('verify_normal_trace_space.py'),Path(__file__).with_name('circular_mesh.py')]
    out.write_text(json.dumps(dict(scope='Independent fixed-state boundary algebra for DG0 normal-reaction multipliers and explicit phase-pressure lifting. No MOOSE object, coupled flow, uniform bulk inf-sup theorem or source comparison.',
        cases=records,original_conditioning_threshold=.05,
        minimum_tested_singular_value=min(r['minimum_row_normalized_singular_value'] for r in records),
        source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in source}),indent=2)+'\n')
    print(out,min(r['minimum_row_normalized_singular_value'] for r in records),flush=True)


if __name__=='__main__':main()
