"""Analytic work controls for exterior FE lifts and phase-fraction facets."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from essential_boundary_work import test_lift, pressure_lift_volume, pressure_lift_face, work
from transverse_mesh import reference_shapes


def rectangle(x0,x1):
    return np.array([[x0,0.],[x1,0.],[x1,6.],[x0,6.],[(x0+x1)/2,0.],
        [x1,3.],[(x0+x1)/2,6.],[x0,3.],[(x0+x1)/2,3.]])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    nodes,weights=np.polynomial.legendre.leggauss(4)
    X=np.array([rectangle(0.,3.),rectangle(3.,6.)])
    def phi(e,x):return (.2+.01*x[0]+.02*x[1]) if e==0 else (.4+.03*x[0]-.01*x[1])
    def gradphi(e):return np.array([.01,.02,0.]) if e==0 else np.array([.03,-.01,0.])
    def b(x):return np.array([1+.2*x[0]-.1*x[1],.3+.1*x[0]+.4*x[1],0.])
    gb=np.array([[.2,-.1,0.],[.1,.4,0.],[0.,0.,0.]])
    def pressure(x):return 2.3+.1*x[0]+.05*x[1]
    gp=np.array([.1,.05,0.])
    volume=missing_gradient=gradient_work=face=boundary=0.
    for e in range(2):
        for xi,wx in zip(nodes,weights):
            for eta,wy in zip(nodes,weights):
                N,G,P,B,det=reference_shapes(X[e],xi,eta);x=N@X[e];weight=wx*wy*det
                volume+=weight*pressure_lift_volume(1.,pressure(x),phi(e,x),gradphi(e),b(x),gb)
                missing_gradient+=weight*pressure_lift_volume(1.,pressure(x),phi(e,x),np.zeros(3),b(x),gb)
                gradient_work+=weight*phi(e,x)*np.dot(gp,b(x))
        # Independent divergence theorem on all exterior physical edges.
        for side in range(4):
            if (e==0 and side==1) or (e==1 and side==3):continue
            for z,w in zip(nodes,weights):
                xi,eta=[(z,-1.),(1.,z),(z,1.),(-1.,z)][side]
                x=reference_shapes(X[e],xi,eta)[0]@X[e]
                normal=np.array([[0.,-1.,0.],[1.,0.,0.],[0.,1.,0.],[-1.,0.,0.]])[side]
                length=3. if side in [0,2] else 6.
                boundary+=length*w/2*pressure(x)*phi(e,x)*np.dot(b(x),normal)
    for z,w in zip(nodes,weights):
        x=np.array([3.,3*(z+1)])
        face+=3*w*pressure_lift_face(pressure(x),pressure(x),phi(0,x),phi(1,x),np.array([1.,0.,0.]),b(x))
    error=abs(volume+face-(boundary-gradient_work))
    negatives=dict(omit_facet=abs(volume-(boundary-gradient_work)),
        reverse_facet_sign=abs(volume-face-(boundary-gradient_work)),
        omit_fraction_gradient=abs(missing_gradient+face-(boundary-gradient_work)))
    assert error<2e-13 and min(negatives.values())>1e-2
    rate=np.stack([np.column_stack([1+.1*x[:,0],.2+.3*x[:,1]]) for x in X])
    lift=test_lift(X,rate)
    assert np.all(lift[:,8]==0.) and np.array_equal(lift[0,5],lift[1,7])
    boundary_mask=np.any((abs(X)<1e-12)|(abs(X-6)<1e-12),axis=-1)
    assert np.all((rate-lift)[boundary_mask]==0.)
    m=dict(G=.3,K=.6,K_s=3.,reference_solid_fraction=.8,reference_density=[1.,1.,1.],
        gas_viscosity=.05,water_viscosity=.2,permeability=1e-5,toughness=.0025,length=.5,degradation_shape=1.01)
    parameters=dict(material=m,gas=0.,water_bulk=10.,capillary_curvature=0.)
    zero_u=np.zeros((2,9,2));d=np.zeros((2,4));pw=np.zeros((2,4));S=np.zeros((2,4));dt=.2
    # Raw current solid is undeformed. Its previous field generates a chosen
    # boundary-only velocity; the fluid is stationary. Only drag work remains.
    observed=work(X,zero_u,-dt*lift,d,pw,S,{'w':zero_u},dt,parameters)
    expected=0.
    for e in range(2):
        for xi,wx in zip(nodes,weights):
            for eta,wy in zip(nodes,weights):
                N,G,P,B,det=reference_shapes(X[e],xi,eta);q=N@lift[e]
                expected+=wx*wy*det*m['water_viscosity']/(m['permeability']*1.0001)*.2**2*np.dot(q,q)
    drag_error=abs(observed['essential_test_work']-expected)/expected
    assert drag_error<2e-13 and observed['essential_test_work']>0.
    zero=work(X,zero_u,zero_u,d,pw,S,{'w':zero_u},dt,parameters)
    assert zero['essential_test_work']==0. and zero['support_cells']==0
    F=np.diag([1.02,.99,1.]);J=np.linalg.det(F);inverse=np.linalg.inv(F)
    current=np.einsum('ij,enj->eni',(F-np.eye(3))[:2,:2],X)
    affine=work(X,current,current-dt*lift,d,pw,S,{'w':lift},dt,parameters)
    # Independent intact, drained finite-deformation stress and divergence
    # theorem: the chosen boundary trace is affine, although the interior
    # nodal lift is not. The pressure and relative drag vanish in this case.
    Psolid=m['G']*J**(-2/3)*(F-np.trace(F.T@F)/3*inverse.T)+m['K']*np.log(J)*inverse.T
    rate_gradient=np.diag([.1,.3,0.])
    expected_material=36*np.sum(Psolid*rate_gradient)
    material_error=abs(affine['material_lift_work']-expected_material)/abs(expected_material)
    assert material_error<2e-12
    assert abs(affine['essential_test_work']-affine['material_lift_work'])<1e-12
    paths=[Path(__file__).resolve(),Path(__file__).with_name('essential_boundary_work.py').resolve(),
        Path(__file__).with_name('transverse_mesh.py').resolve(),Path(__file__).with_name('model.py').resolve(),
        Path(__file__).with_name('intrinsic_fraction_gradient.py').resolve(),
        Path(__file__).parent/'wilson_landis/pressure_potential_direction.py',
        Path(__file__).parent/'wilson_landis/batched_pressure_potential.py']
    out.write_text(json.dumps(dict(scope=__doc__,passed=True,variable_fraction_pressure_identity_error=error,
        missing_term_negative_controls=negatives,drag_work_relative_error=drag_error,
        finite_material_lift_relative_error=material_error,
        homogeneous_test_boundary_exact=True,zero_lift_work_exact=True,
        compiled_physics_changed=False,bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}),indent=2)+'\n')
    print(out,error,drag_error,negatives)


if __name__=='__main__':main()
