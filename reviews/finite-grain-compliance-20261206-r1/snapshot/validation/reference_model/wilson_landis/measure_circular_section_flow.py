"""Measure current transverse single-water profiles in a completed circular case.

This adapter uses the named Wilson--Landis corrected-viscosity comparison.
Its prescribed section extent is not a physical opening measurement and cannot
close GOAL item 9. It exercises current-map sampling on actual coupled fields.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from circular_kgd_fields import Fields
from section_profiles import phase_section


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case'); p.add_argument('--name', required=True)
    p.add_argument('--stations', nargs='+', type=float, required=True)
    p.add_argument('--half-width', type=float, required=True)
    p.add_argument('--state', type=int, default=-1)
    p.add_argument('--order', type=int, default=8)
    p.add_argument('--quarter-reflection', action='store_true', required=True)
    a = p.parse_args()
    output = Path('validation/evidence/reference-model')/(a.name+'.json')
    if output.exists():
        raise FileExistsError('Use a fresh measurement name.')
    if a.half_width <= 0:
        raise ValueError('Require a positive sampling extent; this is not measured aperture.')
    f = Fields(a.case); k = a.state if a.state >= 0 else len(f.times)+a.state
    if not 0 < k < len(f.times):
        raise ValueError('Require an accepted noninitial state for solid velocity.')
    count = len(f.X); current = f.X+f.u[k]
    permutation = [3, 2, 1, 0, 6, 5, 4, 7, 8]
    cells = np.concatenate([current, current[:, permutation]*[1., -1.]])
    dt = f.times[k]-f.times[k-1]
    def evaluate(cell, local, point):
        reflected = cell >= count; e = cell % count
        xi, eta = local; eta = -eta if reflected else eta
        state = f.state(k, [e], xi, eta, material=True)
        vs = state['N'][0]@((f.u[k, e]-f.u[k-1, e])/dt)
        q = state['q'][0, :2].copy()
        if reflected:
            q[1] *= -1; vs[1] *= -1
        return dict(phi=[state['pore_fraction'][0]], q=[q], vs=vs, rho=[1.])
    sections = []
    for station in a.stations:
        result = phase_section(cells, [station, 0.], [0., 1.],
            [-a.half_width, a.half_width], evaluate, order=a.order)
        result['current_x'] = station
        result['sampling_extent_is_measured_opening'] = False
        sections.append(result)
    paths = [Path(__file__), Path(__file__).with_name('section_profiles.py'),
             Path(__file__).with_name('circular_kgd_fields.py'),
             Path(__file__).with_name('batched_pressure_potential.py'),
             Path(__file__).with_name('opening_geometry.py'),f.exodus,f.receipt_path]
    output.write_text(json.dumps(dict(scope=__doc__, case=a.case,
        time=float(f.times[k]), state=k, sections=sections,
        closure='named_legacy_printed_trace_with_published_corner_apparent_viscosity',
        quarter_reflection_explicit=True, physical_opening_identified=False,
        physical_viscosity_propagation_verified=False, opening_resolution_item9='outstanding',
        bindings={str(v):hashlib.sha256(v.read_bytes()).hexdigest() for v in paths}),indent=2)+'\n')
    print(output)
    for row in sections:
        print(row['current_x'], row['integrated'])


if __name__=='__main__':
    main()
