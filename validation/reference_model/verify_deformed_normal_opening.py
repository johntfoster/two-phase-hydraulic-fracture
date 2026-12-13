"""Known openings under affine shear, finite rotation and translation.

Check actual Q2 maps and current normal cuts, including zero/negative openings.
No solved fracture state or physical-wall identification is implied.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from deformed_normal_opening import OpeningField,sampling_plan
from conditioned_opening_geometry import inverse_map
from opening_side_patch import background,excess_normal_gradient


def fixture(A, opening):
    cells=[]
    for lo,hi in zip([-1.,-.1,0.,.1],[-.1,0.,.1,1.]):
        mid=(lo+hi)/2
        cells.append([[-.6,lo],[.6,lo],[.6,hi],[-.6,hi],[0,lo],[.6,mid],[0,hi],[-.6,mid],[0,mid]])
    X=np.array(cells)
    tangent=A[:,0]/np.linalg.norm(A[:,0]);normal=np.array([-tangent[1],tangent[0]])
    Y=X@A.T+opening/2*np.clip(X[:,:,1]/.1,-1,1)[:,:,None]*normal+[2.,-1.]
    damage=np.maximum(0.,1-abs(X[:,:,1])/.1)
    return OpeningField(X,Y-X,damage),normal


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    records=[]
    for angle in [0.,.71,1.8]:
        R=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
        for affine in [np.eye(2),np.array([[1.2,.3],[.1,.9]])]:
            for opening in [0.,.02,-.01]:
                field,normal=fixture(R@affine,opening)
                result=field.measure(0.,0.,sampling_plan(.1),localization=False)
                fit=result['primary_candidate'];error=abs(fit['opening']-opening)
                assert error<2e-12,(angle,opening,error)
                assert np.max(abs(np.array(result['current_normal'])-normal))<2e-12
                for candidate in result['fit_candidates']:
                    assert abs(candidate['opening']-opening)<2e-12
                # Integrate the signed density directly on each actual current
                # chord. No positive-part quantile of roundoff is requested in
                # the zero/negative-opening manufactured controls.
                signed=0.;z,w=np.polynomial.legendre.leggauss(12)
                origin=np.array(result['current_section_origin'])
                for chord in result['sampling_section_geometry']['chords']:
                    lo,hi=chord['clipped_interval'];cell=chord['cell']
                    for coordinate,weight in zip((lo+hi)/2+(hi-lo)/2*z,(hi-lo)/2*w):
                        local=inverse_map(field.current[cell],origin+normal*coordinate)
                        assert local is not None
                        _,_,F,point=field.interpolate(cell,local)
                        _,B=background(fit,point,'plus' if point[1]>=0 else 'minus')
                        signed+=weight*excess_normal_gradient(F,B,normal)
                integral_error=abs(signed-opening)
                assert integral_error<2e-11,(angle,affine,opening,integral_error)
                assert not result['physical_side_identification_accepted']
                geometry=result.get('candidate_opening_current_geometry')
                if opening>0:
                    assert geometry and geometry['effective_current_elements']>0
                records.append(dict(angle=angle,affine=affine.tolist(),opening=opening,
                    measured_opening=fit['opening'],opening_error=error,
                    signed_excess_integral_error=integral_error,
                    maximum_normal_error=float(np.max(abs(np.array(result['current_normal'])-normal))),
                    positive_candidate_has_current_geometry=geometry is not None))
                print(angle,opening,error,integral_error,flush=True)
    paths=[Path(__file__),Path('validation/reference_model/deformed_normal_opening.py'),
        Path('validation/reference_model/conditioned_opening_geometry.py'),
        Path('validation/reference_model/measure_centered_gradient_opening.py'),
        Path('validation/reference_model/wilson_landis/opening_side_patch.py'),
        Path('validation/reference_model/wilson_landis/section_profiles.py')]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,records=records,
        opening_absolute_gate=2e-12,signed_excess_integral_gate=2e-11,
        physical_opening_acceptance=False,zero_or_negative_opening_adaptive_positive_quantiles_claimed=False,signed_integral_method='Independent fixed Gauss12 on each deformed chord; original adaptive localization unchanged in production reader.',bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(out,flush=True)


if __name__=='__main__':main()
