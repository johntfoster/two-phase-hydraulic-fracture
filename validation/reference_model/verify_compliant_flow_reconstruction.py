"""Exact affine-map, enriched-state and Newtonian heating profile controls.

The independent closed mineral root uses Lambert W, while the reader uses
its bracketed scalar root. Both zero and physical compliance are tested in
fully and partially damaged water and gas-water states, at two viscosity scales.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from scipy.special import lambertw

from model import Data
from measure_compliant_flow_profiles import reconstruct
from wilson_landis.verify_opening_geometry import SQUARE


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    X=SQUARE.copy();F=np.array([[1.1,.08],[-.03,1.2]]);inverse=np.linalg.inv(F);J=np.linalg.det(F)
    u=X@(F-np.eye(2)).T;dt=.07;A=np.array([[0.,.02],[.01,0.]])
    solid=X@A.T+np.array([.07,-.03]);previous=u-dt*solid
    z=np.array([.17,.31]);vs=A@z+np.array([.07,-.03]);gradvs=A@inverse
    pressure_nodes=.05+.1*X[:,0]+.06*X[:,1];pressure=.05+.1*z[0]+.06*z[1]+.13
    data=Data(G=np.array([.3,0.]),K=np.array([.6,0.]),Ks=np.array([3.,1.]),phi0=np.array([.8,0.]),rho0=np.array([1.,1.,2.,3.]),fluid_bulk=np.array([1.,10.]),Gc=np.array([.0025,0.]),ell=np.array([.5,1.]),shape=np.array([1.01,1.01]),capillary_offset=0.,capillary_curvature=.2)
    records=[];negative=0.
    for phases in [['w'],['g','w']]:
        s_nodes=np.zeros(9) if phases==['w'] else .2+.03*X[:,0]+.02*X[:,1]
        sc=0. if phases==['w'] else .1;S=0. if phases==['w'] else .2+.03*z[0]+.02*z[1]+sc
        for mode in ['full','partial']:
            d_nodes=np.ones(9) if mode=='full' else .35+.05*X[:,0]+.03*X[:,1]
            damage=1. if mode=='full' else .35+.05*z[0]+.03*z[1]
            gradient=np.zeros(2) if mode=='full' else inverse.T@np.array([.05,.03])
            h=.0025/2*(damage**2/.5+.5*(gradient@gradient));chi=damage**2*(3-2*damage)
            for beta in [0.,1/3]:
                C=(.8-.6/3)/3*(1-chi)+.8*beta*chi
                b=C*(pressure+.2*S*S/2+h);c=(.6/3)*(1-chi)*np.log(J)/.8
                r=float(np.exp(c-lambertw(b/.8*np.exp(c)).real));pore=1-.8*r/J
                legacy_b=(.8-.6/3)/3*(1-chi)*(pressure+.2*S*S/2+h)
                old_r=float(np.exp(c-lambertw(legacy_b/.8*np.exp(c)).real))
                if beta:negative=max(negative,abs(.8*(r-old_r)/J))
                for scale,mu in [('verification',dict(g=.05,w=.2)),('physical_nondimensional',dict(g=1.5e-12,w=8.333333333333333e-11))]:
                    material=dict(degradation_shape=1.01,gas_viscosity=mu['g'],water_viscosity=mu['w'])
                    amplitudes=dict(g=.4,w=.8)
                    velocities={f:np.column_stack([amplitudes[f]*(1-X[:,1]**2)+.04*X[:,0]*X[:,1],.02*X[:,0]**2]) for f in phases}
                    actual=reconstruct(X,u,previous,d_nodes,pressure_nodes,s_nodes,velocities,.13,sc,z,dt,material,data,phases,beta_s=beta)
                    errors=[float(np.max(abs(np.array(actual['vs'])-vs)/abs(vs)))];phase_records=[]
                    for i,f in enumerate(phases):
                        j=0 if f=='g' else 1;fraction=pore*(S if f=='g' else 1-S)
                        velocity=np.array([amplitudes[f]*(1-z[1]**2)+.04*z[0]*z[1],.02*z[0]**2])
                        grad=np.array([[.04*z[1],-2*amplitudes[f]*z[1]+.04*z[0]],[.04*z[0],0.]])@inverse
                        tensor=np.zeros((3,3));tensor[:2,:2]=grad;sym=(tensor+tensor.T)/2;dev=sym-np.eye(3)*np.trace(sym)/3
                        g=-1.01*np.expm1(np.log(.01/1.01)*(1-damage)**2)
                        phase_pressure=pressure+(.2*S if f=='g' else 0.)
                        dp=np.array([.1,.06])+(.2*np.array([.03,.02]) if f=='g' else 0.)
                        expected=dict(phi=fraction,q=fraction*(velocity-vs),rho=data.rho0[j+2]*(1+phase_pressure/data.fluid_bulk[j]),
                            physical_shear_heating=2*(1-g)*fraction*mu[f]*np.sum(dev*dev),
                            intrinsic_velocity_normal_gradient=grad[0,1],relative_velocity_normal_gradient=(grad-gradvs)[0,1],pressure=phase_pressure,pressure_gradient=(dp@inverse)[0])
                        defects={key:float(np.max(abs(np.asarray(actual[key][i])-value)/abs(np.asarray(value)))) for key,value in expected.items()}
                        errors.extend(defects.values());phase_records.append(dict(phase=f,relative_errors=defects))
                    maximum=max(errors);assert maximum<2e-12,(mode,beta,scale,maximum)
                    records.append(dict(phases=phases,damage_mode=mode,beta_s=beta,viscosity_scale=scale,maximum_relative_defect=maximum,components=phase_records))
    assert negative>1e-3,'Controls must distinguish physical compliance from the legacy fraction reader.'
    paths=[Path(__file__),Path(__file__).with_name('measure_compliant_flow_profiles.py'),Path(__file__).with_name('measure_intrinsic_flow_profiles.py'),Path(__file__).with_name('damaged_grain_reference.py'),Path(__file__).with_name('transverse_mesh.py'),Path(__file__).parent/'wilson_landis/circular_mesh.py',Path(__file__).parent/'wilson_landis/verify_opening_geometry.py']
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,relative_gate=2e-12,records=records,legacy_fraction_negative_control_defect=negative,physical_propagation_verified=False,bindings={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}),indent=2)+'\n');print(out,True,'max relative',max(r['maximum_relative_defect'] for r in records),'legacy fraction defect',negative)


if __name__=='__main__':main()
