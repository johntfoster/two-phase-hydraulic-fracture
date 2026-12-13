"""Plot independently measured initial geometry without flow acceptance claims."""
from pathlib import Path
import argparse
import csv
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = Path('build/reference-model')
    source = evidence / (args.source + '.json')
    receipt = evidence / (args.name + '.json')
    paths = [output / (args.name + suffix) for suffix in ['.pdf', '.png', '.csv']]
    assert not any(path.exists() for path in [receipt, *paths])
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    data = json.loads(source.read_text())
    for path, digest in data['bindings'].items():
        assert sha(path) == digest, path
    assert not data['propagating_stage'] and not data['physical_opening_resolution_verified']
    row = data['record']
    length = data['unit_scales_SI']['length']
    nm = length * 1e9
    primary = row['primary_candidate']['opening']
    mesh = row['candidate_opening_current_geometry']
    loc = row['excess_normal_strain_localization']
    fits = [fit for fit in row['fit_candidates'] if 'opening' in fit]
    with paths[2].open('w') as stream:
        writer = csv.writer(stream)
        writer.writerow(['degree', 'damage_threshold', 'window_low_ND', 'window_high_ND', 'candidate_opening_m'])
        for fit in fits:
            writer.writerow([fit['degree'], fit['damage_threshold'], *fit['normal_window'], fit['opening'] * length])
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4), layout='constrained')
    ax = axes[0]
    for degree, marker in [(1, 'o'), (2, 's')]:
        selected = [(i, fit) for i, fit in enumerate(fits) if fit['degree'] == degree]
        ax.plot([i + 1 for i, fit in selected], [fit['opening'] * nm for i, fit in selected],
                marker=marker, linestyle='none', label=f'Polynomial degree {degree}')
    ax.axhline(primary * nm, color='black', linewidth=.8, label='Primary candidate')
    ax.set(xlabel='Fit candidate (see CSV)', ylabel='Candidate opening [nm]', title='(a) Side-fit sensitivity')
    ax.legend(fontsize=8)
    ax = axes[1]
    for chord in mesh['chords']:
        low, high = chord['full_interval']
        ax.plot([-.2, .2], [low * nm, low * nm], color='0.5', linewidth=.8)
        ax.plot([-.2, .2], [high * nm, high * nm], color='0.5', linewidth=.8)
    ax.axhspan(-primary * nm / 2, primary * nm / 2, color='tab:blue', alpha=.15)
    for side in [-1, 1]:
        ax.axhline(side * primary * nm / 2, color='tab:blue', linestyle='--')
    ax.set(xlim=(-.4, .4), ylim=(-primary * nm * .65, primary * nm * .65), xticks=[],
           ylabel='Current normal coordinate [nm]', title='(b) Current element chords')
    ax.text(.5, .02, f"8 intersecting cells; $N_{{eff}}$ = {mesh['effective_current_elements']:.2f}",
            transform=ax.transAxes, ha='center', fontsize=8)
    ax = axes[2]
    quantities = [('Candidate opening', primary),
                  ('Excess-strain 5–95% span', np.diff(loc['span_5_95'])[0])]
    quantities.extend((f"Damage width at d={width['damage_threshold']:g}", width['current_width'])
                      for width in row['damage_band_widths'] if width['current_width'] is not None)
    ax.barh([name for name, value in quantities], [value * nm for name, value in quantities])
    ax.set(xscale='log', xlabel='Current width [nm]', title='(c) Separate localization measures')
    ax.invert_yaxis()
    fig.suptitle('Initial source-free water crack: geometry diagnostic\n'
                 'No propagation, physical-side or flow-resolution acceptance', fontsize=11)
    fig.savefig(paths[0]); fig.savefig(paths[1], dpi=160); plt.close(fig)
    low, high = row['candidate_opening_range']
    result = dict(source=str(source), case=data['case'], source_time_ND=data['time'],
                  primary_candidate_opening_m=primary * length,
                  candidate_opening_range_m=[low * length, high * length],
                  relative_fit_range=(high-low)/primary,
                  effective_current_elements=mesh['effective_current_elements'],
                  positive_excess_strain_5_95_span_m=float(np.diff(loc['span_5_95'])[0] * length),
                  largest_contribution_cells_for_90_percent=len(loc['cells_carrying_90_percent']),
                  physical_side_identification_accepted=False, flow_resolution_accepted=False,
                  propagating_stage=False, item9_complete=False,
                  bindings={str(path): sha(path) for path in [Path(__file__), source, *paths]})
    receipt.write_text(json.dumps(result, indent=2) + '\n')
    print(receipt)


if __name__ == '__main__':
    main()
