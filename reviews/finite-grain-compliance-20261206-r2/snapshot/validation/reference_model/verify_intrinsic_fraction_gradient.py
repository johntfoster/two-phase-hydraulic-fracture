"""Complex-step implicit-root and polynomial Hessian controls for phase gradients."""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np

from model import Data,evaluate
from intrinsic_fraction_gradient import fractions_and_gradient,rectangle_shape_hessians
SQUARE=np.array([[-1.,-1.],[1.,-1.],[1.,1.],[-1.,1.],[0.,-1.],[1.,0.],[0.,1.],[-1.,0.],[0.,0.]])


def field(point, kind):
    x,y=point[:2];F=np.eye(3,dtype=np.result_type(point));F[0,0]+= .04+.03*x+.006*y;F[0,1]=.006*x
    F[1,0]=-.004*y;F[1,1]+=-.02+.024*y-.004*x
    d=.4+.1*x-.05*y+.03*x*y;g=np.array([.1+.03*y,-.05+.03*x,0]);H=np.zeros((3,3));H[0,1]=H[1,0]=.03
    if kind!='variable':d=0. if kind=='intact' else 1.;g=g*0;H=H*0
    return F,d,g,.2+.04*x-.03*y+.01*x*y,.25+.04*x+.02*y+.01*x*y,H,np.array([.04+.01*y,-.03+.01*x,0]),np.array([.04+.01*y,.02+.01*x,0])


def complex_fractions(point, kind, data):
    F,d,g,p,S,_,_,_=field(point,kind);J=np.linalg.det(F);z=np.linalg.solve(F.T,g)
    phi=data.phi0[0];a=data.K[0]/data.Ks[0];b=(phi-a)/data.Ks[0];c=1-d*d*(3-2*d)
    h=data.Gc[0]/2*(d*d/data.ell[0]+data.ell[0]*np.dot(z,z));pE=p-data.capillary_offset+data.capillary_curvature*S*S/2
    r=1.+0j
    for _ in range(40):r-=(phi*np.log(r)-a*c*np.log(J)+b*c*(pE+h)*r)/(phi/r+b*c*(pE+h))
    pore=1-phi*r/J
    return pore*np.array([S,1-S])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--name',required=True);args=parser.parse_args()
    output=Path('validation/evidence/reference-model')/(args.name+'.json');assert not output.exists()
    data=Data(G=np.array([.3,0.]),K=np.array([.6,0.]),Ks=np.array([3.,1.]),phi0=np.array([.8,0.]),Gc=np.array([.0025,0.]),ell=np.array([.5,1.]),shape=np.array([1.01,1.01]),capillary_offset=.01,capillary_curvature=.2)
    dF=np.zeros((3,3,3));dF[0,0,0]=.03;dF[0,0,1]=dF[0,1,0]=.006;dF[1,0,1]=dF[1,1,0]=-.004;dF[1,1,1]=.024
    records=[];omitted=[]
    for kind in ['variable','intact','full']:
        for x in [-.3,.1,.6]:
            for y in [-.2,.2,.5]:
                point=np.array([x,y,0.]);F,d,g,p,S,H,gp,gS=field(point,kind)
                result=fractions_and_gradient(F,d,g,p,S,dF,H,gp,gS,data)
                expected=np.zeros((2,3));epsilon=1e-28
                for k in range(3):
                    shifted=point.astype(complex);shifted[k]+=1j*epsilon
                    expected[:,k]=complex_fractions(shifted,kind,data).imag/epsilon
                derivative_error=float(np.max(abs(result['reference_fraction_gradient']-expected)))
                scalar=evaluate(F,d,g,p,S,data);root_error=float(np.max(abs(result['fractions']-scalar['fractions'])))
                assert derivative_error<3e-12 and root_error<1e-13
                records.append(dict(kind=kind,point=point.tolist(),derivative_error=derivative_error,scalar_fraction_error=root_error))
                if kind=='variable':
                    wrong=fractions_and_gradient(F,d,g,p,S,np.zeros_like(dF),H,gp,gS,data)
                    omitted.append(float(np.max(abs(wrong['reference_fraction_gradient']-expected))))
    assert max(omitted)>1e-4
    hessian_errors=[]
    for width,height in [(.7,.03),(.75,.001)]:
        X=SQUARE*np.array([width/2,height/2])+[.2,.1];x,y=X.T
        u=np.column_stack([.04*x+.015*x*x+.006*x*y,-.02*y+.012*y*y-.004*x*y]);damage=.4+.1*x-.05*y+.03*x*y
        Hu,Hd=rectangle_shape_hessians(.17,-.23,width,height)
        actual=np.zeros((3,3,3));actual[:2]=np.einsum('ni,njk->ijk',u,Hu)
        damage_H=np.einsum('n,njk->jk',damage[:4],Hd)
        error=max(float(np.max(abs(actual-dF))),float(np.max(abs(damage_H-np.array([[0,.03,0],[.03,0,0],[0,0,0]])))))
        assert error<1e-9;hessian_errors.append(error)
    paths=[Path(__file__),Path(__file__).with_name('intrinsic_fraction_gradient.py'),Path(__file__).with_name('model.py')]
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,controls=records,complex_step_gate=3e-12,scalar_root_gate=1e-13,rectangle_hessian_gate=1e-9,rectangle_hessian_errors=hessian_errors,omitted_F_gradient_maximum_error=max(omitted),coupled_flow_verified=False,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(output)


if __name__=='__main__':main()
