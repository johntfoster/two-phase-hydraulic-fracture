"""Measure reference-source allocation around the starter centerline.

Read the actual separable quartic water-source function and phase-field length
from each input. Geometric reference strips are not damage-band widths or
physical openings. Source allocation alone does not explain crack growth.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

import numpy as np


def subblock(text, name):
    blocks = re.findall(r'^  \['+re.escape(name)+r'\]\n(.*?)^  \[\]\n', text, re.M | re.S)
    if len(blocks) != 1:
        raise ValueError('Require one flat source subblock: '+name)
    return {line.split('=',1)[0].strip():line.split('=',1)[1].strip().strip("'\"")
            for line in blocks[0].splitlines() if '=' in line}


def allocation(deck):
    text = deck.read_text()
    function = subblock(text, 'water_source')
    material = subblock(text, 'active')
    assert function['type'] == 'ParsedFunction' and material['type'] == 'ADReferenceDamageEnergy'
    number = r'([0-9.eE+-]+)'
    pattern = (r'if\(t>'+number+','+number+r'\*\(if\(abs\(x-3\)<'+number+
        r' & abs\(y-3\)<'+number+','+number+r'\*\(1-\(\(x-3\)/'+number+
        r'\)\^2\)\^2\*\(1-\(\(y-3\)/'+number+r'\)\^2\)\^2,0\)\),0\)')
    match = re.fullmatch(pattern, function['expression'])
    if not match:
        raise ValueError('Source is not the declared centered separable quartic.')
    start, rate, rx, ry, coefficient, dx, dy = map(float, match.groups())
    assert rx == ry == dx == dy and rx > 0 and coefficient > 0 and rate > 0
    radius = rx; ell = float(material['length']); assert ell > 0
    z, w = np.polynomial.legendre.leggauss(12)
    tangential_integral = radius*(w@((1-z*z)**2))
    total = coefficient*tangential_integral**2
    assert abs(total-1) < 2e-14
    rows=[]
    for multiple in [1,2,3]:
        half_width = multiple*ell
        ratio = min(half_width/radius, 1.)
        exact = 15/8*(ratio-2*ratio**3/3+ratio**5/5)
        bound = min(half_width, radius)
        normal_integral = bound*(w@((1-(bound*z/radius)**2)**2))
        numerical = coefficient*tangential_integral*normal_integral
        assert abs(numerical-exact) < 2e-14
        rows.append(dict(reference_normal_strip_half_width_over_ell=multiple,
            reference_normal_strip_half_width_nd=half_width,
            source_fraction_inside_strip=exact,source_fraction_outside_strip=1-exact,
            independent_Gauss12_integral=float(numerical)))
    return dict(source_start_nd=start,water_mass_source_rate_nd=rate,
        well_half_width_nd=radius,phase_field_length_nd=ell,
        well_half_width_over_ell=radius/ell,source_integral=float(total),
        analytic_fraction='(15/8)*(b/r-(2/3)*(b/r)^3+(1/5)*(b/r)^5), b=min(strip_half_width,r)',
        allocation=rows,strip_is_measured_physical_opening=False)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cases',nargs='+',required=True);p.add_argument('--name',required=True)
    a=p.parse_args();out=Path('validation/evidence/reference-model')/(a.name+'.json')
    assert not out.exists();records=[];paths=[Path(__file__)]
    for case in a.cases:
        deck=Path('.agent-runtime/reference-model')/case/'flow.i'
        records.append(dict(case=case,**allocation(deck)));paths.append(deck)
    out.write_text(json.dumps(dict(passed=True,scope=__doc__,records=records,
        analytic_vs_Gauss12_absolute_gate=2e-14,propagation_cause_established=False,
        physical_opening_range_verified=None,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2)+'\n')
    print(out,flush=True)


if __name__=='__main__':main()
