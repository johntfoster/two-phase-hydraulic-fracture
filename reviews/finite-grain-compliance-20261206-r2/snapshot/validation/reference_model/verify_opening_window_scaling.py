"""Length covariance and known-opening controls for reference patch selection."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from measure_intrinsic_opening import sampling_plan,damage_widths
from opening_side_patch import fit_patches,background


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    old=sampling_plan(.5)
    assert old['normal_windows']==[(1.5,2.),(1.75,2.25),(2.,2.75)] and old['sample_extent']==2.75 and old['tangent_half_width']==.25
    records=[]
    for length in [.5,.1,1.e-4]:
        plan=sampling_plan(length);points=length*np.array([[x,y] for x in np.linspace(-.5,.5,7) for y in np.linspace(-5.5,5.5,321)])
        damage=np.exp(-abs(points[:,1])/length)
        for opening_ratio in [0.,.08,-.04]:
            opening=length*opening_ratio
            z=np.clip(points[:,1]/length,-1.,1.);transition=(3*z-z**3)/2
            for degree in [1,2]:
                # A matching polynomial background permits an independent exact
                # trace, including a finite shear that cancels from the opening.
                u=points@np.array([[.1,.2],[.03,-.04]]).T
                if degree==2:
                    u+=np.column_stack([.01*points[:,0]*points[:,1]/length,.02*points[:,0]**2/length+.01*points[:,1]**2/length])
                u[:,1]+=opening*transition/2
                errors=[]
                for threshold in [.025,.05,.1]:
                    for window in plan['normal_windows']:
                        fit=fit_patches(points,u,damage,[0.,0.],[0.,1.],[0.,1.],window,plan['tangent_half_width'],degree,threshold)
                        errors.append(abs(fit['opening']-opening)/length)
                        assert not fit['physical_side_identification_accepted']
                assert max(errors)<2e-12,(length,opening_ratio,degree,max(errors))
                records.append(dict(length=length,opening_ratio=opening_ratio,degree=degree,maximum_opening_error_over_length=max(errors)))
    for options in [(0.,None,None),(.1,.2,None),(.1,None,0.)]:
        try:sampling_plan(*options)
        except ValueError:pass
        else:raise AssertionError('Invalid sampling controls accepted.')
    geometry={'chords':[dict(cell=0,clipped_interval=[-1.,1.])]}
    widths=damage_widths(geometry,lambda cell,s:1-abs(s))
    assert max(abs(r['current_width']-2*(1-r['damage_threshold'])) for r in widths)<2e-12
    plateau=damage_widths(geometry,lambda cell,s:.5)
    assert plateau[1]['ambiguous'] and plateau[1]['current_width'] is None and plateau[1]['flat_contour_intervals']
    paths=[Path(__file__),Path(__file__).with_name('measure_intrinsic_opening.py'),Path(__file__).parent/'wilson_landis/opening_side_patch.py']
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,default_old_length_controls_unchanged=True,records=records,actual_physical_sides_accepted=False,item9='outstanding',bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(out,max(r['maximum_opening_error_over_length'] for r in records))


if __name__=='__main__':main()
