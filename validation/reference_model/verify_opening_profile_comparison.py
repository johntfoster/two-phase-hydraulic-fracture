"""Analytical controls for comparisons across different profile meshes."""
from pathlib import Path
import argparse
import copy
import hashlib
import json

import numpy as np

from opening_profile_comparison import compare_profiles


def fixture(edges, velocity, *, fraction=(.25,), solid_velocity=0., width=1., order=8):
    z, w = np.polynomial.legendre.leggauss(order)
    phi = np.array(fraction)
    samples, traces = [], []
    integral = np.zeros(len(phi))
    for cell, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
        def point(x):
            relative = np.broadcast_to(velocity(x, cell), phi.shape)
            return dict(cell=cell, coordinate=float(x*width),
                        intrinsic_velocity=(relative+solid_velocity).tolist(),
                        relative_velocity=relative.tolist(),
                        relative_volume_flux=(phi*relative).tolist())
        traces.append(dict(cell=cell, lower=point(lo), upper=point(hi)))
        for coordinate, weight in zip((lo+hi)/2+(hi-lo)/2*z, (hi-lo)/2*w):
            row = point(coordinate); row['weight'] = float(weight*width)
            samples.append(row); integral += row['weight']*np.array(row['relative_volume_flux'])
    return dict(geometry=dict(opening_interval=[edges[0]*width, edges[-1]*width]),
                samples=samples, one_sided_traces=traces,
                integrated=dict(relative_volume_flux=integral.tolist()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', required=True); args = p.parse_args()
    out = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not out.exists()
    records = []
    parabola = lambda x, cell: 1-4*x*x
    for n in [8, 16, 32]:
        for fractions in [(1.,), (1e-6, .25)]:
            a = fixture(np.linspace(-.5,.5,n+1), parabola, fraction=fractions, solid_velocity=.3)
            b = fixture(np.linspace(-.5,.5,2*n+1), parabola, fraction=fractions, solid_velocity=.3)
            result = compare_profiles(a,b)
            maximum = max(v['relative_L2'] for rows in result['quantities'].values() for v in rows)
            assert maximum < 2e-12, maximum
            records.append(dict(control='same analytical moving-wall Poiseuille profile on different meshes',
                                coarse_cells=n, fine_cells=2*n, fractions=fractions, maximum_relative_L2=maximum))
    # Opposite signed profiles have equal individual norms and peak magnitudes.
    a = fixture(np.linspace(-.5,.5,9), lambda x,c: -parabola(x,c))
    b = fixture(np.linspace(-.5,.5,17), parabola)
    result = compare_profiles(a,b)
    for key in ['intrinsic_velocity','relative_velocity']:
        row = result['quantities'][key][0]
        assert abs(row['relative_L2']-2) < 2e-12
        assert row['relative_peak_magnitude_change'] < 2e-12
        assert abs(row['pointwise_relative_difference_peak']-2) < 2e-12
    assert abs(result['integrals']['relative_volume_flux'][0]['relative_difference']-2) < 2e-12
    records.append(dict(control='opposite sign and equal individual norms are detected', result=result))
    # Dilute gas receives the same velocity error test as a substantial phase.
    a = fixture(np.linspace(-.5,.5,9), lambda x,c: np.array([1.1, .9])*parabola(x,c), fraction=(1e-6,.25))
    b = fixture(np.linspace(-.5,.5,17), parabola, fraction=(1e-6,.25))
    result = compare_profiles(a,b)
    for row in result['quantities']['intrinsic_velocity']:
        assert abs(row['relative_L2']-.1)<2e-12
    records.append(dict(control='phase-specific unweighted ten-percent velocity errors',result=result))
    # Partition boundaries must be integrated separately, including a shifted jump.
    a = fixture(np.array([-.5, .125, .5]), lambda x,c: 1. if c==0 else 2.)
    b = fixture(np.array([-.5, 0., .5]), lambda x,c: 1. if c==0 else 2.)
    result = compare_profiles(a,b)
    row = result['quantities']['intrinsic_velocity'][0]
    assert abs(row['normalized_L2_absolute']-np.sqrt(.125))<2e-12
    assert abs(row['relative_L2']-np.sqrt(.125/2.5))<2e-12
    assert abs(row['pointwise_absolute_difference_peak']-1)<2e-12
    records.append(dict(control='shifted discontinuity with exact union-interval L2',result=result))
    a = fixture(np.linspace(-.5,.5,9), parabola, width=2.)
    b = fixture(np.linspace(-.5,.5,17), parabola, width=1.)
    result = compare_profiles(a,b)
    assert result['quantities']['intrinsic_velocity'][0]['relative_L2']<2e-12
    assert result['opening_or_interval_relative_difference']==1
    assert abs(result['integrals']['relative_volume_flux'][0]['relative_difference']-1)<2e-12
    records.append(dict(control='same normalized profile with distinct measured opening and flux',result=result))
    a = fixture(np.array([-.5,0.,.5]), lambda x,c: 0.)
    b = fixture(np.array([-.5,.5]), lambda x,c: 0.)
    result = compare_profiles(a,b)
    assert result['quantities']['intrinsic_velocity'][0]['relative_L2'] is None
    assert result['quantities']['intrinsic_velocity'][0]['normalized_L2_absolute']==0
    assert result['integrals']['relative_volume_flux'][0]['relative_difference'] is None
    records.append(dict(control='zero reference retains absolute errors without a denominator floor',result=result))
    rejections=[]
    good=fixture(np.array([-.5,0.,.5]),parabola)
    for label, mutate in [
        ('missing trace',lambda r:r['one_sided_traces'].pop()),
        ('nonfinite velocity',lambda r:r['samples'][0]['intrinsic_velocity'].__setitem__(0,float('nan'))),
        ('nonfinite flux integral',lambda r:r['integrated']['relative_volume_flux'].__setitem__(0,float('nan'))),
        ('phase count mismatch',lambda r:r['one_sided_traces'][0]['lower']['intrinsic_velocity'].append(1.))]:
        bad=copy.deepcopy(good);mutate(bad)
        try:compare_profiles(bad,good)
        except ValueError as error:rejections.append(dict(control=label,rejected=True,reason=str(error)))
        else:raise AssertionError('Invalid profile was accepted: '+label)
    paths=[Path(__file__),Path(__file__).with_name('opening_profile_comparison.py')]
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,relative_control_gate=2e-12,
        records=records,rejections=rejections,actual_mesh_refinement_verified=False,
        physical_viscosity_opening_range_established=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(out,flush=True)


if __name__=='__main__':main()
