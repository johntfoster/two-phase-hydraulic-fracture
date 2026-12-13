"""Compare physical-unit phase profiles in a documented sampling window.

The window is independent of physical wall fits. This plot supplies neither
an aperture-normalized profile nor a slit-conductance comparison.
"""
from pathlib import Path
import argparse
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profiles', nargs='+', required=True)
    parser.add_argument('--distance', type=float, default=.2)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    paths = [E/(name+'.json') for name in args.profiles]
    data = [json.loads(p.read_text()) for p in paths]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for record in data:
        assert record['sampling_window_is_not_aperture'] and not record['slit_conductance_verified']
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    assert len({r['case'] for r in data}) == 1 and all(r['phases'] == ['w'] for r in data)
    run_path = E/(data[0]['case']+'.json')
    run = json.loads(run_path.read_text())
    units = run['parameters']['unit_scales_SI']
    L, T, P = [units[k] for k in ['length', 'time', 'pressure']]
    scales = [L/T*1000, L/T*1000, P/T]
    keys = ['intrinsic_velocity', 'relative_volume_flux', 'physical_shear_heating']
    labels = ['Water velocity (mm/s)', 'Solid-relative volume flux (mm/s)', 'Viscous heating (W/m³)']
    pdf = Path('build/reference-model')/(args.name+'.pdf')
    png = pdf.with_suffix('.png')
    output = E/(args.name+'.json')
    assert not pdf.exists() and not png.exists() and not output.exists()
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
    selected = []
    for step, record in enumerate(data):
        rows = [r for r in record['records'] if r.get('interval_kind') == 'sampling_window'
                and abs(r['own_tip_distance']['requested_current_distance']-args.distance) < 1e-10]
        assert len(rows) == 1
        row = rows[0]
        profile = row['profile']
        color = plt.get_cmap('viridis')(step/max(1, len(data)-1))
        time_ms = row['time']*T*1000
        for piece, trace in enumerate(profile['one_sided_traces']):
            samples = [trace['lower']]+[v for v in profile['samples'] if v['cell'] == trace['cell']]+[trace['upper']]
            samples.sort(key=lambda v: v['coordinate'])
            for axis, key, scale in zip(axes, keys, scales):
                axis.plot([v['coordinate']*L*1e6 for v in samples],
                          [v[key][0]*scale for v in samples], color=color,
                          label=f'{time_ms:.3f} ms' if piece == 0 else None)
        selected.append(dict(time_s=time_ms/1000, reference_station_m=row['reference_station']*L,
            distance_behind_own_tip_m=row['own_tip_distance']['measured_current_distance']*L,
            full_window_relative_volume_flux_m2_per_s=profile['integrated']['relative_volume_flux'][0]*L*L/T))
    for axis, label, panel in zip(axes, labels, ['(a)', '(b)', '(c)']):
        axis.set_xlabel('Current normal coordinate (µm)')
        axis.set_ylabel(label)
        axis.set_title(panel, loc='left')
        axis.grid(alpha=.2)
    axes[0].legend(fontsize=8)
    axes[2].ticklabel_format(axis='y', style='sci', scilimits=(0, 0))
    fig.suptitle(f'Water profiles {args.distance*L*1000:g} mm behind each stage’s own tip', fontsize=12)
    fig.text(.5, .025, 'Sampling-window diagnostics; physical aperture and resolved flow range remain unverified.', ha='center', fontsize=9)
    fig.tight_layout(rect=(0, .055, 1, .94))
    fig.savefig(pdf); fig.savefig(png, dpi=160); plt.close(fig)
    paths.extend([Path(__file__), run_path, pdf, png])
    output.write_text(json.dumps(dict(scope=__doc__, case=data[0]['case'], selected=selected,
        pdf=str(pdf), png=str(png), sampling_window_is_not_aperture=True,
        physical_opening_resolution_verified=False, full_physics_acceptance_verified=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, pdf, flush=True)


if __name__ == '__main__':
    main()
