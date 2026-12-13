"""Hydrostatic-work control for sub-ulp deformation-gradient increments."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from model import Data,mineral_volume
from verify_intrinsic_fracture_mechanical_work import fe_increment_directions
from pressure_potential_direction import directional


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    output=Path('validation/evidence/reference-model')/(a.name+'.json');assert not output.exists()
    X=np.array([[-1.,-1.],[1.,-1.],[1.,1.],[-1.,1.],[0.,-1.],[1.,0.],[0.,1.],[-1.,0.],[0.,0.]])
    data=Data(G=np.array([.3,0.]),K=np.array([.6,0.]),Ks=np.array([3.,1.]),phi0=np.array([.8,0.]),fluid_bulk=np.zeros(2),Gc=np.array([.0025,0.]),ell=np.array([.5,1.]),shape=np.array([1.01,1.01]),capillary_offset=0.,capillary_curvature=0.)
    pressure=.1;c=(.8-.6/3)/3;r=mineral_volume(.8,c*pressure,0.)
    hydrostatic_stress=pressure*(.6/3*r-1)
    records=[]
    for eps in [1e-8,1e-18,1e-24]:
        dF,dd,dgrad=fe_increment_directions((eps*X)[None],np.zeros((1,4)),.17,-.31,2.)
        actual=directional(np.eye(3)[None],np.zeros(1),np.zeros((1,3)),pressure,data,dF,dd,dgrad)[0]
        exact=2*hydrostatic_stress*eps
        assert abs(actual/exact-1)<2e-14
        formed=(np.eye(3)+dF[0])-np.eye(3)
        old=directional(np.eye(3)[None],np.zeros(1),np.zeros((1,3)),pressure,data,formed[None],dd,dgrad)[0]
        if eps<1e-16:assert abs(old)<abs(exact)*1e-12
        records.append(dict(increment=eps,expected_work=exact,direct_FE_work=float(actual),formed_F_difference_work=float(old)))
    rectangles=[]
    for width,height in [(.75,.0075),(.75,.001875)]:
        for center in [np.zeros(2),np.array([3.,3.])]:
            points=X*np.array([width,height])/2+center
            for eps in [1e-8,1e-18,1e-24]:
                du=eps*(points-center)
                delta_damage=eps*((points[:4,0]-center[0])*.1+(points[:4,1]-center[1])*.2)
                dF,dd,dgrad=fe_increment_directions(du[None],delta_damage[None],.17,-.31,reference_points=points[None])
                expected=np.zeros((3,3));expected[0,0]=expected[1,1]=eps
                error=max(float(np.max(abs(dF[0]-expected)))/eps,float(np.max(abs(dgrad[0]-np.array([.1,.2,0.])*eps)))/eps)
                assert error<5e-12
                rectangles.append(dict(width=width,height=height,center=center.tolist(),increment=eps,maximum_relative_direction_defect=error))
    paths=[Path(__file__),Path(__file__).with_name('verify_intrinsic_fracture_mechanical_work.py'),Path(__file__).with_name('model.py'),Path(__file__).parent/'wilson_landis/pressure_potential_direction.py',Path(__file__).with_name('transverse_mesh.py')]
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,records=records,
        rectangular_direction_controls=rectangles,rectangular_direction_gate=5e-12,
        field_work_balance_tested=False,relative_work_gate_changed=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(output)


if __name__=='__main__':main()
