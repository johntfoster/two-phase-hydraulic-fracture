"""Independent objective background/strain controls for two-dimensional side fits."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from scipy.integrate import quad
from opening_geometry import MeasurementError
from opening_side_patch import fit_patches,background,excess_normal_gradient
from verify_opening_geometry import rotation


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    grid=np.array([[x,y] for x in np.linspace(-.3,.3,9) for y in np.linspace(-1.,1.,161)])
    center=np.zeros(2);damage=np.exp(-abs(grid[:,1])/.08);records=[]
    for angle in [0.,.71,1.8]:
        R=rotation(angle)
        for affine in [np.eye(2),np.array([[1.2,.3],[.1,.9]])]:
            A=R@affine;t=A[:,0]/np.linalg.norm(A[:,0]);n=np.array([-t[1],t[0]])
            if n@(R@np.array([0.,1.]))<0:n=-n
            for opening in [0.,.13,-.04]:
                width=.2;z=np.clip(grid[:,1]/width,-1,1);transition=(3*z-z**3)/2
                current=grid@A.T+opening/2*transition[:,None]*n+np.array([2.,-1.])
                u=current-grid
                fits=[]
                for degree in [1,2]:
                    for threshold in [.025,.05,.1]:
                        fit=fit_patches(grid,u,damage,center,[0.,1.],n,[.5,.9],.3,degree,threshold)
                        assert abs(fit['opening']-opening)<2e-12
                        for side in ['minus','plus']:
                            _,B=background(fit,[.04,.6 if side=='plus' else -.6],side)
                            assert np.max(abs(B-(A-np.eye(2))))<2e-11
                        fits.append(fit)
                # Integrate over the image of a reference fiber. Its current
                # normal coordinate satisfies ds/dy=n.A.N + jump derivative.
                fit=fits[-1]
                # For a sheared background the current normal section is not
                # the image of a fixed reference fiber. Convert its tangent
                # derivative exactly rather than assuming ds/dy above.
                def correct_density(y):
                    z=y/width;rate=opening/2*1.5/width*(1-z*z) if abs(z)<1 else 0.
                    F=A+np.outer(n,[0.,rate]);_,B=background(fit,[0.,y],'plus' if y>=0 else 'minus')
                    dsdy=1/np.linalg.solve(F,n)[1]
                    return excess_normal_gradient(F,B,n)*dsdy
                integral=quad(correct_density,-width,width,epsabs=1e-13)[0]
                assert abs(integral-opening)<2e-11
                records.append(dict(angle=angle,affine=affine.tolist(),opening=opening,
                    maximum_fit_error=max(abs(f['opening']-opening) for f in fits),integrated_excess_opening=integral,
                    single_reference_fiber_assumption_used=False))
    # Genuine quadratic background: its gradient must be differentiated in 2D.
    u=np.column_stack([.2*grid[:,0]*grid[:,1],.1*grid[:,0]**2+.05*grid[:,1]**2])
    fit=fit_patches(grid,u,damage,[0.,0.],[0.,1.],[0.,1.],[.5,.9],.3,2)
    _,B=background(fit,[.11,.63],'plus')
    assert np.max(abs(B-np.array([[.126,.022],[.022,.063]])))<1e-12
    try:fit_patches(grid,u,np.ones(len(grid)),[0.,0.],[0.,1.],[0.,1.],[.5,.9],.3)
    except MeasurementError:pass
    else:raise AssertionError('Missing intact sides were accepted.')
    paths=[Path(__file__),Path(__file__).with_name('opening_side_patch.py'),Path(__file__).with_name('opening_geometry.py'),Path(__file__).with_name('verify_opening_geometry.py')]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,controls=records,quadratic_background_gradient_passed=True,missing_sides_rejected=True,
        physical_side_identification_accepted=False,opening_resolution_item9='outstanding',bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(out)


if __name__=='__main__':main()
