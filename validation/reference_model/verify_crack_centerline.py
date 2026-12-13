"""Independent seed connectivity, endpoint and arclength controls."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from crack_centerline import connected_interval,arclength,behind_right_tip


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    x=np.arange(-4.,5.);d=np.array([0.,0.,0.,1.,1.,1.,0.,1.,0.])
    records=[]
    for threshold in [.25,.5,.75]:
        r=connected_interval(x,d,0.,threshold)
        assert r['left']==-2+threshold and r['right']==2-threshold
        # The disconnected peak at x=3 must not become the right tip.
        assert r['right']<2 and not r['threshold_topology_ambiguous']
        records.append(r)
    truncated=connected_interval(x,np.ones(len(x)),0.,.5)
    assert truncated['left'] is None and truncated['right'] is None
    flat=connected_interval(np.arange(-2.,3.),[0.,1.,1.,.5,.5],0.,.5)
    assert flat['threshold_topology_ambiguous'] and flat['right_domain_truncated']
    interpolated=connected_interval(x,d,.2,.5);assert interpolated['right']==1.5
    for angle in [0.,.7,2.1]:
        R=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
        for A in [np.eye(2),np.array([[1.3,.4],[.2,.9]])]:
            t=R@A[:,0];scale=np.linalg.norm(t)
            length=arclength(x,lambda s:t,-1.5,1.5)
            assert abs(length-3*scale)<2e-13
            r=behind_right_tip(x,lambda s:t,-1.5,1.5,.5)
            assert abs(r['reference_x']-(1.5-.5/scale))<2e-12
            assert abs(np.dot(r['current_tangent'],r['current_normal']))<2e-14
            assert not behind_right_tip(x,lambda s:t,-1.5,1.5,4*scale)['available']
    derivative=lambda s:np.array([1.,s])
    exact=(np.sqrt(2)+np.arcsinh(1))/2
    curved=arclength(x,derivative,0.,1.)
    assert abs(curved-exact)<2e-13
    target=behind_right_tip(x,derivative,0.,1.,exact/2)
    assert abs(arclength(x,derivative,target['reference_x'],1.)-exact/2)<2e-13
    paths=[Path(__file__),Path(__file__).with_name('crack_centerline.py')]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,threshold_records=records,disconnected_island_excluded=True,domain_truncation_retained=True,flat_threshold_ambiguity_retained=True,rigid_rotation_and_finite_stretch_passed=True,curved_arclength_absolute_error=abs(curved-exact),physical_propagation_accepted=False,item9='outstanding',bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(out)


if __name__=='__main__':main()
