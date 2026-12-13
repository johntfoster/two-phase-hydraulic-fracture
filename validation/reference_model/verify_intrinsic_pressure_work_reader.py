"""Check the new pressure-work reader against analytic old-form weak work.

Fully damaged zero-compliance grains give a constant pore volume on an affine
finite map. Known fraction derivatives provide an independent original-form
volume and fraction-face integral. Exterior tests are nonzero. Pure fluids,
capillary two-fluid fields and a superposed rotation are included.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from intrinsic_pressure_work import Reference
from model import Data


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(kind,rotation=0.):
    local=np.array([[0,0],[1,0],[1,1],[0,1],[.5,0],[1,.5],[.5,1],[0,.5],[.5,.5]])
    X=np.stack([local,local+[1,0]])
    F=np.array([[1.08,.04],[-.02,.98]])
    Q=np.array([[np.cos(rotation),-np.sin(rotation)],[np.sin(rotation),np.cos(rotation)]])
    u=np.einsum('ij,enj->eni',Q@F-np.eye(2),X)
    pw=.02*X[:,:4,0]-.01*X[:,:4,1];p0=np.array([.3,.34])
    sg=.25+.02*X[:,:4,0]-.01*X[:,:4,1];s0=np.array([.01,-.01])
    if kind=='water':sg[:]=0;s0[:]=0
    if kind=='gas':sg[:]=1;s0[:]=0
    tests={}
    for a in (('g','w') if kind=='two-fluid' else ('g',) if kind=='gas' else ('w',)):
        x,y=X[...,0],X[...,1]
        v=np.stack([.2+.1*x+.07*y+.01*x*x,-.04+.03*y+.02*x*y],axis=-1)
        if a=='g':v*=np.array([.7,-.4])
        tests[a]=np.einsum('ij,enj->eni',Q,v)
    data=Data(G=np.array([3.,0.]),K=np.array([8.,0.]),Ks=np.array([8/.3,1.]),
        phi0=np.array([.8,0.]),rho0=np.array([2.,1.,.8,1.2]),
        fluid_bulk=np.array([4.,8.]),Gc=np.array([.04,0.]),ell=np.array([.6,1.]),
        shape=np.array([1.01,1.01]),capillary_offset=.05,capillary_curvature=.2)
    return X,u,np.ones((2,4)),pw,p0,sg,s0,tests,data,F


def original_integral(kind,F):
    J=np.linalg.det(F);pore=1-.8/J
    cof=J*np.linalg.inv(F).T
    nodes,weights=np.polynomial.legendre.leggauss(5)
    phases=('g','w') if kind=='two-fluid' else ('g',) if kind=='gas' else ('w',)
    terms={a:dict(volume=0.,fraction_face=0.) for a in phases}
    def values(cell,x,y,a):
        S=.25+.02*x-.01*y+(.01 if cell==0 else -.01)
        gradS=np.array([.02,-.01])
        if kind in ('gas','water'):
            S=1. if kind=='gas' else 0.;gradS[:]=0
        pressure=.02*x-.01*y+(.3 if cell==0 else .34)+(.2*S if a=='g' else 0.)
        phi=pore*(S if a=='g' else 1-S)
        gradphi=pore*gradS*(1 if a=='g' else -1)
        v=np.array([.2+.1*x+.07*y+.01*x*x,-.04+.03*y+.02*x*y])
        gradient=np.array([[.1+.02*x,.07],[.02*y,.03+.02*x]])
        if a=='g':
            v*=np.array([.7,-.4]);gradient*=np.array([.7,-.4])[:,None]
        return phi,gradphi,pressure,v,gradient
    for cell in (0,1):
        for xi,wx in zip(nodes,weights):
            for eta,wy in zip(nodes,weights):
                x,y=cell+(xi+1)/2,(eta+1)/2
                for a in phases:
                    phi,g,p,v,G=values(cell,x,y,a)
                    terms[a]['volume']-=wx*wy/4*p*np.sum(cof*(phi*G+np.outer(v,g)))
    for z,w in zip(nodes,weights):
        y=(z+1)/2
        for a in phases:
            l=values(0,1,y,a);r=values(1,1,y,a)
            terms[a]['fraction_face']+=w/2*(l[2]+r[2])/2*(l[0]-r[0])*np.dot(cof[:,0],l[3])
    return {a:sum(v.values()) for a,v in terms.items()}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True)
    args=parser.parse_args();output=Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists();records=[];negatives=[]
    for kind in ('water','gas','two-fluid'):
        X,u,d,pw,p0,S,s0,tests,data,F=fixture(kind)
        expected=original_integral(kind,F)
        for q in (3,5,9):
            value=Reference(X,data,0.,q).work(u,d,pw,p0,S,s0,tests)
            errors={a:abs(sum(value['per_phase'][a].values())-expected[a]) for a in tests}
            assert max(errors.values())<2e-13,(kind,q,errors)
            X,v,dd,p,pp,s,ss,t,dat,_=fixture(kind,rotation=.31)
            rotated=Reference(X,dat,0.,q).work(v,dd,p,pp,s,ss,t)
            invariance=max(abs(value[key]-rotated[key]) for key in ('volume','pressure_jump_face','exterior','total'))
            assert invariance<2e-13,invariance
            records.append(dict(case=kind,gauss_points_per_direction=q,per_phase=value['per_phase'],
                old_form_expected_per_phase=expected,maximum_absolute_work_error=max(errors.values()),
                superposed_rotation_error=invariance))
            if kind=='two-fluid' and q==5:
                for omitted in ('pressure_jump_face','exterior'):
                    defect=abs(value[omitted]);assert defect>1e-5,(omitted,defect)
                    negatives.append(dict(omitted=omitted,work_defect=defect,rejected=True))
    paths=[Path(__file__),Path('validation/reference_model/intrinsic_pressure_work.py'),
        Path('validation/reference_model/model.py'),Path('validation/reference_model/transverse_mesh.py'),
        Path('validation/reference_model/batched_bracketed_compliant_reference.py')]
    result=dict(passed=True,scope=__doc__,records=records,omission_controls=negatives,
        absolute_work_gate=2e-13,compiled_residual_pairing_verified=False,
        coupled_mass_or_work_verified=False,physical_opening_range_verified=False,
        bindings={str(p):sha(p) for p in paths})
    with output.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
    print(output,max(r['maximum_absolute_work_error'] for r in records),flush=True)


if __name__=='__main__':main()
