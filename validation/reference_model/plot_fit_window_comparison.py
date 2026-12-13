"""Label fit sensitivity and candidate-to-spacing ratios without wall acceptance."""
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
    parser.add_argument('comparison')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(args.comparison+'.json')
    data = json.loads(source.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p, h in data['bindings'].items():
        assert sha(p) == h, p
    rows = data['records']
    assert len({r['time_s'] for r in rows}) == 1
    x = np.array([r['distance_behind_own_tip_m'] for r in rows])*1e6
    pdf = Path('build/reference-model')/(args.name+'.pdf')
    png = pdf.with_suffix('.png'); output = E/(args.name+'.json')
    assert not pdf.exists() and not png.exists() and not output.exists()
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.6))
    low = [r['all_fit_signed_range_m'][0]*1e6 if r['all_fit_signed_range_m'] else np.nan for r in rows]
    high = [r['all_fit_signed_range_m'][1]*1e6 if r['all_fit_signed_range_m'] else np.nan for r in rows]
    axes[0].fill_between(x, low, high, color='.85', label='Range of all declared fit variants')
    for family in rows[0]['families']:
        scale = family['normal_window_scale']
        values = [next(v for v in r['families'] if v['normal_window_scale'] == scale) for r in rows]
        if not any(v['preferred_fit_available'] for v in values):
            continue
        opening = [v['signed_opening_candidate_m']*1e6 if v['signed_opening_candidate_m'] is not None else np.nan for v in values]
        count = [v['candidate_effective_current_elements'] if v['candidate_effective_current_elements'] is not None else np.nan for v in values]
        axes[0].plot(x, opening, 'o-', label=f'Preferred fit; window scale {scale:g}')
        axes[1].plot(x, count, 'o-', label=f'Window scale {scale:g}')
    axes[1].axhline(8., color='.3', linestyle='--', label='Required comparison target ≈8')
    axes[0].set_ylabel('Signed opening candidate (µm)')
    axes[1].set_ylabel('Candidate opening / largest current chord')
    axes[1].set_yscale('log')
    for axis, title in zip(axes, ['(a) Intact-side fit sensitivity', '(b) Candidate size and mesh spacing']):
        axis.set_xscale('log')
        axis.set_xticks(x, [f'{v:g}' for v in x])
        axis.set_xlabel('Current distance behind own tip (µm)')
        axis.set_title(title, loc='left')
        axis.grid(alpha=.25)
        axis.legend(fontsize=8)
    fig.suptitle(f'Coarse water crack at {rows[0]["time_s"]*1000:.3f} ms: provisional opening fits', fontsize=12)
    fig.text(.5, .025, 'Original preferred fits unavailable; variant ranges are sensitivities, not accepted physical apertures.', ha='center', fontsize=9)
    fig.tight_layout(rect=(0, .055, 1, .94))
    fig.savefig(pdf); fig.savefig(png, dpi=160); plt.close(fig)
    paths = [Path(__file__), source, pdf, png]
    output.write_text(json.dumps(dict(scope=__doc__, pdf=str(pdf), png=str(png),
        physical_opening_resolution_verified=False, full_physics_acceptance_verified=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, pdf, flush=True)


if __name__ == '__main__':
    main()
