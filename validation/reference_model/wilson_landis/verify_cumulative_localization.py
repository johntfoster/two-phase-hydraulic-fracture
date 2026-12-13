"""Independent analytic controls of cellwise cumulative localization integrals."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from section_profiles import cumulative_localization
from opening_geometry import MeasurementError


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--name',required=True);a=p.parse_args()
    output=Path('validation/evidence/reference-model')/(a.name+'.json');assert not output.exists()
    chords=[dict(cell=7,clipped_interval=[-1.,0.]),dict(cell=8,clipped_interval=[0.,1.])]
    cases=[]
    for tolerance in [1e-7,1e-10]:
        uniform=cumulative_localization(chords,lambda cell,s:1.,tolerance)
        assert max(abs(np.array(uniform['span_5_95'])-[-.9,.9]))<1e-10
        signed=cumulative_localization(chords,lambda cell,s:s,tolerance)
        assert abs(signed['positive_integral']-.5)<1e-13 and abs(signed['negative_integral']+.5)<1e-13
        assert max(abs(np.array(signed['span_5_95'])-np.sqrt([.05,.95])))<1e-10
        # Squared normal Poiseuille gradient: density 4s^2, CDF=(s^3+1)/2.
        parabolic=cumulative_localization(chords,lambda cell,s:4*s*s,tolerance)
        assert abs(parabolic['positive_integral']-8/3)<1e-12
        assert max(abs(np.array(parabolic['span_5_95'])-np.cbrt([-.9,.9])))<1e-10
        # A cell-interface jump must be integrated using its own trace.
        jump=cumulative_localization(chords,lambda cell,s:1. if cell==7 else 9.,tolerance)
        assert max(abs(np.array(jump['span_5_95'])-[-.5,8.5/9]))<1e-10
        assert [r['cell'] for r in jump['cells_carrying_90_percent']]==[8]
        zero=cumulative_localization(chords,lambda cell,s:0.,tolerance);assert zero['span_5_95'] is None
        # Three disjoint chords, first and last belong to the same cell.
        repeated=[dict(cell=2,clipped_interval=[-1.,-.5]),dict(cell=3,clipped_interval=[-.5,.5]),dict(cell=2,clipped_interval=[.5,1.])]
        combined=cumulative_localization(repeated,lambda cell,s:10. if cell==2 else 1.,tolerance)
        assert [r['cell'] for r in combined['cells_carrying_90_percent']]==[2]
        cases.append(dict(tolerance=tolerance,uniform=uniform,signed=signed,parabolic_gradient=parabolic,discontinuous=jump,repeated_cell=combined))
    try:
        cumulative_localization([dict(cell=1,clipped_interval=[0.,1.]),dict(cell=2,clipped_interval=[.9,2.])],lambda c,s:1.)
    except MeasurementError:pass
    else:raise AssertionError('Overlapping intervals accepted')
    paths=[Path(__file__),Path(__file__).with_name('section_profiles.py'),Path(__file__).with_name('opening_geometry.py')]
    output.write_text(json.dumps(dict(passed=True,scope=__doc__,cases=cases,overlap_rejected=True,
        opening_resolution_item9='outstanding',bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n');print(output)


if __name__=='__main__':main()
