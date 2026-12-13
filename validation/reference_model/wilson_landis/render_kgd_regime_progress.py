"""Render audited KGD pressure and damage growth for either published regime.

Published stroke footprints and computed offset displacement profiles retain
separate meanings. The figure is a progress comparison; time, mesh and
physical opening verification require separate evidence.
"""
from pathlib import Path
import argparse
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from compare_completed_kgd_observables import checked, sha


def footprint(ax, row):
    if not row['available']:
        return
    x, y, h = [np.asarray(row[k]) for k in ['abscissa','source_center','source_half_stroke']]
    label = 'Published printed stroke'
    if len(x) == 1:
        ax.vlines(x, y-h, y+h, color='.6', alpha=.5, linewidth=4, label=label)
    else:
        ax.fill_between(x, y-h, y+h, color='.65', alpha=.3, label=label)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report', required=True)
    p.add_argument('--profiles', required=True)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    paths = [E/(a.report+'.json'), E/(a.profiles+'.json')]
    report, profile = [checked(q) for q in paths]
    assert report['report_completed'] and report['all_six_physical_checks_passed']
    assert report['case'] == profile['case']
    assert report['bindings'][str(paths[1])] == sha(paths[1])
    volume = np.asarray(report['comparison_injected_volume'])
    q = report['parameters']
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.2), layout='constrained')
    axes[0].plot(volume, report['inlet_pressure_over_sigma0'], 'o-', label='Finite model')
    footprint(axes[0], report['source_pressure'])
    axes[0].set(xlabel='Normalized injected volume', ylabel=r'Inlet pressure / $\sigma_0$',
        title='(a) Inlet pressure')
    histories = profile['reference_coordinate_tip_threshold_histories']
    for threshold, values in histories.items():
        axes[1].plot(volume, [np.nan if v is None else v/q['ell0'] for v in values],
            'o-', label=rf'$d={float(threshold):g}$ crossing')
    source_key = next(k for k in report['source_half_length_by_damage_threshold'] if float(k) == .5)
    footprint(axes[1], report['source_half_length_by_damage_threshold'][source_key])
    axes[1].set(xlabel='Normalized injected volume', ylabel='Reference half-length',
        title='(b) Damage-contour growth')
    traces = profile['endpoint_diagnostic']['traces']
    selected = [min(traces, key=lambda r:abs(r['reference_y']-height))
        for height in [min(r['reference_y'] for r in traces), 1., 2.]]
    seen = set()
    tips = histories[source_key]
    last_tip = next((v for v in reversed(tips) if v is not None), 5.)
    for row in selected:
        height = row['reference_y']
        if height in seen:
            continue
        seen.add(height)
        x = np.asarray(row['reference_x'])
        keep = x <= max(12., 1.5*last_tip)
        axes[2].plot(x[keep], np.asarray(row['comparison_uy_increment'])[keep],
            label=rf'$Y={height:g}$')
    axes[2].set(xlabel='Reference along-crack coordinate', ylabel=r'Displacement increment / $\eta$',
        title='(c) Offset upper-displacement profiles')
    for ax in axes:
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    reached = [r['target_half_length'] for r in profile['target_profiles'] if r['available']]
    targets = ', '.join(f'{v:g}' for v in reached) if reached else 'none'
    fig.suptitle(q['regime'].capitalize()+'-regime KGD progress; target lengths reached: '+targets+
        '\nPrinted strokes are not confidence limits. Offset profiles do not identify physical crack surfaces.',
        fontsize=10)
    base = Path('build/reference-model/wilson-landis')/a.name
    out = E/(a.name+'.json')
    assert not out.exists() and not base.with_suffix('.pdf').exists()
    fig.savefig(base.with_suffix('.pdf'))
    fig.savefig(base.with_suffix('.png'), dpi=150)
    plt.close(fig)
    paths += [Path(__file__), Path(__file__).with_name('compare_completed_kgd_observables.py'),
        base.with_suffix('.pdf'), base.with_suffix('.png')]
    out.write_text(json.dumps(dict(scope=__doc__, render_completed=True, case=report['case'],
        regime=q['regime'], panel_labels=['(a) Inlet pressure','(b) Damage-contour growth',
            '(c) Offset upper-displacement profiles'], attained_target_lengths=reached,
        artifacts=[str(base.with_suffix(s)) for s in ['.pdf','.png']],
        analytical_uniform_pressure_reference_applied=False, full_KGD_agreement_verified=False,
        physical_opening_resolution_verified=False,
        bindings={str(q):sha(q) for q in paths}), indent=2)+'\n')
    print(out)


if __name__ == '__main__':
    main()
