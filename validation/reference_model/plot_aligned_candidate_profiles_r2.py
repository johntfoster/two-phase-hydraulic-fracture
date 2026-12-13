"""Plot aligned fit sensitivity and signed flux shares without aperture acceptance."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('summary')
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    source = E/(args.summary+'.json')
    data = json.loads(source.read_text())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p, h in data['bindings'].items():
        assert sha(p) == h, p
    assert data['passed'] and data['all_fixed_window_records_exactly_reproduced']
    output = E/(args.name+'.json')
    pdf = Path('build/reference-model')/(args.name+'.pdf')
    png = pdf.with_suffix('.png')
    assert not any(p.exists() for p in [output, pdf, png])
    fig, axes = plt.subplots(4, 3, figsize=(11.5, 12.))
    states = sorted({r['saved_state_index'] for r in data['records']})
    assert len(states) == 4
    for index, state in enumerate(states):
        rows = [r for r in data['records'] if r['saved_state_index'] == state]
        time = rows[0]['time_s']
        for scale, style in [(1.5, 'o-'), (2., 's--')]:
            selected = sorted([r for r in rows if r['fit_window_scale'] == scale],
                              key=lambda r:r['distance_behind_own_tip_m'])
            x = np.array([r['distance_behind_own_tip_m'] for r in selected])*1e6
            aperture = np.array([r['candidate_opening_m'] for r in selected])*1e6
            count = [r['candidate_effective_current_elements'] for r in selected]
            ratios = [100*r['relative_volume_flux_fitted_candidate']/r['relative_volume_flux_fixed_window']
                      if r['relative_volume_flux_fixed_window'] != 0 else np.nan for r in selected]
            label = f'Fit window scale {scale:g}'
            axes[index, 0].plot(x, aperture, style, label=label)
            axes[index, 1].plot(x, count, style, label=label)
            axes[index, 2].plot(x, ratios, style, label=label)
        axes[index, 0].set_ylabel(f'{time*1000:.3f} ms\nOpening candidate (µm)')
        axes[index, 1].set_ylabel('Candidate opening /\nlargest current chord', fontsize=9)
        axes[index, 1].set_yscale('log')
        axes[index, 1].axhline(8., color='.3', linestyle=':', label='Resolution comparison target ≈8')
        axes[index, 2].set_ylabel('Signed candidate / window\nvolume flux (%)', fontsize=9)
        for column, axis in enumerate(axes[index]):
            axis.set_xscale('log')
            axis.set_xticks(x, [f'{v:g}' for v in x])
            axis.set_xlabel('Current distance behind own tip (µm)')
            axis.grid(alpha=.25)
            axis.set_title(f'({chr(97+3*index+column)})', loc='left', fontsize=10)
            if index == 0:
                axis.legend(fontsize=7)
    fig.suptitle('Growing water crack: aligned provisional fits at fixed current cuts', fontsize=13)
    fig.text(.5, .025, 'Physical walls and resolved opening range remain unverified. Signed flux ratios are not bounded fractions.\n'
             'Flow outside a candidate opening includes permitted porous-matrix flow; slit assumptions remain unverified.',
             ha='center', fontsize=9)
    fig.tight_layout(rect=(0, .065, 1, .965))
    fig.savefig(pdf); fig.savefig(png, dpi=150); plt.close(fig)
    paths = [Path(__file__), source, pdf, png]
    output.write_text(json.dumps(dict(scope=__doc__, pdf=str(pdf), png=str(png),
        physical_opening_resolution_verified=False, full_physics_acceptance_verified=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, pdf, flush=True)


if __name__ == '__main__':
    main()
