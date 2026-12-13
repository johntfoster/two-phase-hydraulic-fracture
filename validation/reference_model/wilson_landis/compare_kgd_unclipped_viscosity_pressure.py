"""Compare accepted viscosity-regime pressures outside the clipped startup.

The digitized filled stroke describes the published plot, not a statistical
interval or exact point measurements. Record midpoint differences and excess
above the stroke separately. No acceptance threshold is changed.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked(path):
    result = json.loads(path.read_text())
    for source, digest in result.get('bindings', {}).items():
        assert sha(source) == digest, source
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    report_path = evidence/(args.report+'.json')
    report = checked(report_path)
    assert report['report_completed'] and report['all_six_physical_checks_passed']
    assert report['parameters']['regime'] == 'viscosity'
    clipping_path = evidence/'WL-figure6-viscosity-startup-clipping-r1.json'
    clipping = checked(clipping_path)
    ceiling = clipping['source_pressure_axis'][1]
    raw_path = Path('references/data/wilson-landis-published-curves/fig6-viscosity-pressure-8.csv')
    raw = np.genfromtxt(raw_path, delimiter=',', names=True)
    upper = raw['value']+raw['half_stroke_width']
    margin = .001  # Plot-clipping classification, not a model-acceptance tolerance.
    assert margin > clipping['maximum_initial_upper_edge_distance_from_axis_ceiling']
    rows, excluded = [], []
    source = report['source_pressure']
    for volume, pressure in zip(source['abscissa'], source['actual']):
        j = int(np.searchsorted(raw['volume'], volume))
        if j == 0 or j == len(raw):
            excluded.append(dict(volume=volume, reason='Outside digitized interpolation range'))
            continue
        if max(upper[j-1:j+1]) >= ceiling-margin:
            excluded.append(dict(volume=volume, reason='A bracketing source stroke reaches the clipping margin'))
            continue
        midpoint = float(np.interp(volume, raw['volume'], raw['value']))
        half = float(np.interp(volume, raw['volume'], raw['half_stroke_width']))
        rows.append(dict(volume=volume, computed_pressure_over_sigma0=pressure,
            source_midpoint=midpoint, source_lower=midpoint-half, source_upper=midpoint+half,
            relative_midpoint_difference=(pressure-midpoint)/midpoint,
            signed_excess_above_upper_stroke=pressure-(midpoint+half),
            relative_excess_above_upper_stroke=(pressure-(midpoint+half))/(midpoint+half),
            bracketing_raw_volumes=raw['volume'][j-1:j+1].tolist()))
    assert len(rows) >= 2 and excluded
    x = np.array([r['volume'] for r in rows])
    y = np.array([r['computed_pressure_over_sigma0'] for r in rows])
    base = Path('build/reference-model/wilson-landis')/args.name
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    selected = (raw['volume'] >= min(r['bracketing_raw_volumes'][0] for r in rows)) & (raw['volume'] <= max(r['bracketing_raw_volumes'][1] for r in rows))
    axes[0].fill_between(raw['volume'][selected], (raw['value']-raw['half_stroke_width'])[selected], upper[selected], color='.8', label='Published filled stroke')
    axes[0].plot(raw['volume'][selected], raw['value'][selected], 'k--', label='Published stroke midpoint')
    axes[0].plot(x, y, 'o-', label='Computed accepted states')
    axes[0].set(title='(a) Unclipped pressure comparison', xlabel='Normalized injected volume', ylabel=r'$p/\sigma_0$')
    axes[0].legend(fontsize=8)
    axes[1].plot(x, [100*r['relative_midpoint_difference'] for r in rows], 'o-', label='Difference from midpoint')
    axes[1].plot(x, [100*r['relative_excess_above_upper_stroke'] for r in rows], 's-', label='Excess above upper stroke')
    axes[1].axhline(0, color='.5', linewidth=.8)
    axes[1].set(title='(b) Plotted discrepancies', xlabel='Normalized injected volume', ylabel='Relative difference (%)')
    axes[1].legend(fontsize=8)
    for ax in axes:
        ax.grid(alpha=.25)
    fig.suptitle('Viscosity-regime KGD: source Figure 6(d), exponent eight\nCoarse mesh; time and mesh convergence unverified', fontsize=11)
    artifacts = [base.with_suffix('.pdf'), base.with_suffix('.png')]
    for path in artifacts:
        fig.savefig(path, dpi=160)
    plt.close(fig)
    result = dict(scope=__doc__, comparison_completed=True, case=report['case'],
        unclipped_saved_states=rows, excluded_saved_states=excluded,
        source_pressure_ceiling=ceiling, source_clipping_margin=margin,
        source_curve_interpolated=True, saved_solution_states_interpolated=False,
        all_six_physical_checks_passed=True, raw_digitization_unchanged=True,
        figure_footprint_is_not_a_confidence_interval=True,
        numerical_gates_unchanged=True, full_KGD_agreement_verified=False,
        spatial_and_temporal_convergence_verified=False,
        artifacts=[str(p) for p in artifacts],
        bindings={str(p): sha(p) for p in [Path(__file__), report_path, clipping_path, raw_path, *artifacts]})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, rows[-1])


if __name__ == '__main__':
    main()
