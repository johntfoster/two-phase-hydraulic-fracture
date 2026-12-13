"""Phase-specific current-frame derivatives, covariance and horizontal reduction."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'wilson_landis'))
from model import Data
from wilson_landis.verify_opening_geometry import SQUARE
from conditioned_compliant_flow_profiles import reconstruct as original
from deformed_normal_flow import reconstruct


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    data=Data(G=np.array([.3,0.]),K=np.array([.6,0.]),Ks=np.array([3.,1.]),phi0=np.array([.8,0.]),
        rho0=np.array([1.,1.,2.,3.]),fluid_bulk=np.array([1.,10.]),Gc=np.array([.0025,0.]),
        ell=np.array([.5,1.]),shape=np.array([1.01,1.01]),capillary_offset=0.,capillary_curvature=.2)
    material=dict(degradation_shape=1.01,gas_viscosity=1.5e-12,water_viscosity=8.333333333333333e-11)
    X=SQUARE*.25;A=np.array([[1.1,.04],[.03,.95]])
    u=X@(A-np.eye(2)).T;dt=.07
    Ms=np.array([[.01,.02],[.03,.01]]);solid=X@Ms.T+[.07,-.03]
    previous=u-dt*solid
    matrices={'g':np.array([[.04,-.4],[.02,.03]]),'w':np.array([[.04,-.8],[.02,.03]])}
    velocities={f:X@M.T+[scale,.11] for (f,M),scale in zip(matrices.items(),[.4,.8])}
    pw=.05+X@np.array([.1,.06]);S=.2+X@np.array([.02,-.01])
    t=A[:,0]/np.linalg.norm(A[:,0]);n=np.array([-t[1],t[0]])
    records=[];horizontal=[]
    def defect(value,expected):
        value,expected=np.asarray(value),np.asarray(expected)
        return float(np.max(abs(value-expected)/np.maximum(abs(expected),1e-30)))
    for beta in [0.,1/3]:
        for damage in [.4,1.]:
            for local in [[.17,.31],[-.6,.2]]:
                args=(X,u,previous,np.full(9,damage),pw,S,velocities,.13,.1,local,dt,material,data,['g','w'])
                base=original(*args,beta_s=beta)
                flat=reconstruct(*args,beta_s=beta,normal=[0.,1.])
                differences={key:defect(flat[key],base[key]) for key in base}
                assert max(differences.values())<2e-12
                horizontal.append(dict(beta_s=beta,damage=damage,local=local,errors=differences))
                reference=reconstruct(*args,beta_s=beta,normal=n)
                exact_intrinsic=[float(t@M@np.linalg.inv(A)@n) for M in matrices.values()]
                exact_relative=[float(t@(M-Ms)@np.linalg.inv(A)@n) for M in matrices.values()]
                exact_pressure=[float((np.array([.1,.06])+(data.capillary_curvature*np.array([.02,-.01]) if f=='g' else 0))@np.linalg.inv(A)@t) for f in ['g','w']]
                for angle in [0.,.71,1.8]:
                    R=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
                    rotated_u=(X+u)@R.T+[.2,-.1]-X
                    rotated_previous=(X+previous)@R.T+[.2,-.1]-X
                    rotated_velocities={f:v@R.T for f,v in velocities.items()}
                    actual=reconstruct(X,rotated_u,rotated_previous,np.full(9,damage),pw,S,rotated_velocities,
                        .13,.1,local,dt,material,data,['g','w'],beta_s=beta,normal=R@n)
                    errors={key:defect(actual[key],reference[key]) for key in ['phi','rho','pressure','physical_shear_heating']}
                    errors.update(q=defect(actual['q'],np.asarray(reference['q'])@R.T),
                        vs=defect(actual['vs'],np.asarray(reference['vs'])@R.T),
                        intrinsic_derivative=defect(actual['intrinsic_velocity_normal_gradient'],exact_intrinsic),
                        relative_derivative=defect(actual['relative_velocity_normal_gradient'],exact_relative),
                        pressure_derivative=defect(actual['pressure_gradient'],exact_pressure))
                    assert max(errors.values())<2e-12,(angle,beta,damage,errors)
                    records.append(dict(angle=angle,beta_s=beta,damage=damage,local=local,errors=errors))
    paths=[Path(__file__),Path('validation/reference_model/deformed_normal_flow.py'),
        Path('validation/reference_model/conditioned_compliant_flow_profiles.py'),
        Path('validation/reference_model/damaged_grain_reference.py')]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,records=records,horizontal_reduction=horizontal,
        relative_gate=2e-12,separate_gas_water_derivatives_verified=True,capillary_curvature=.2,
        physical_opening_resolution_verified=False,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(out,len(records),max(max(r['errors'].values()) for r in records),flush=True)


if __name__=='__main__':main()
