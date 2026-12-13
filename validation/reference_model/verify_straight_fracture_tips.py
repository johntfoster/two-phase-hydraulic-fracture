"""Analytic straight-ridge crossings, disconnected segments and plateau controls."""
from pathlib import Path
import argparse,hashlib,json
from straight_fracture_tips import connected_interval


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    out=Path('validation/evidence/reference-model')/(a.name+'.json');assert not out.exists()
    x=[0.,1.,2.,3.,4.,5.,6.];d=[0.,1.,0.,1.,1.,0.,0.]
    first=connected_interval(x,d,.5,3.5);assert first['reference_interval']==[2.5,4.5] and len(first['all_reference_intervals'])==2
    second=connected_interval(x,[.5,.5,0.,1.,1.,0.,0.],.5,3.5);assert second['threshold_plateaus']==[[0.,1.]]
    shifted=connected_interval([2*v+10 for v in x],d,.5,17.);assert shifted['reference_interval']==[15.,19.]
    try:connected_interval(x,d,.5,5.5)
    except ValueError:pass
    else:raise AssertionError('Unconnected seed accepted')
    paths=[Path(__file__),Path(__file__).with_name('straight_fracture_tips.py')]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,interval=first,plateau=second,affine_coordinates=shifted,
        unconnected_seed_rejected=True,bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(out)


if __name__=='__main__':main()
