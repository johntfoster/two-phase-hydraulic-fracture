"""Render the qualified full toughness history against Wilson--Landis Figure6.

Keep the extracted published stroke as a footprint, not resolved point data.
Pressure history coverage does not establish agreement or mesh convergence.
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from verify_kgd_bracket_prefix import checked, sha


def main():
    E = Path('validation/evidence/reference-model')
    case = 'KGD-toughness-continued-profile-t3p51002-r1'
    paths = [Path(__file__)]

    def read(name):
        path = E / (name + '.json')
        value = checked(path)
        paths.append(path)
        return value

    summary = read('KGD-full-toughness-range-qualified-r1')
    assert summary['original_six_physical_audits_and_fresh_native_readback_passed']
    assert summary['complete_published_pressure_volume_range_covered']
    report = read(case + '-qualified-observables-r1')
    profiles = read(case + '-qualified-profiles-r1')
    assert summary['case'] == report['case'] == profiles['case'] == case
    p = report['parameters']
    assert p['beta_s'] == 0 and p['darcy_exponent'] == 8
    curves = Path('references/data/wilson-landis-published-curves')
    pressure_path = curves / 'fig6-toughness-pressure-8.csv'
    length_path = curves / 'fig6-toughness-length-8.csv'
    paths.extend([pressure_path, length_path])
    pressure, length = [np.genfromtxt(path, delimiter=',', names=True)
                        for path in [pressure_path, length_path]]
    volume = np.asarray(report['comparison_injected_volume'])
    reference = report['analytical_same_volume_reference']
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.6), layout='constrained')
    axes[0].plot(volume, report['inlet_pressure_over_sigma0'],
                 color='C0', linewidth=1.5, label='Finite model, accepted states')
    axes[0].fill_between(pressure['volume'], pressure['value'] - pressure['half_stroke_width'],
                         pressure['value'] + pressure['half_stroke_width'],
                         color='.6', alpha=.4, label='Published phase-field stroke')
    axes[0].plot(volume, reference['pressure_over_sigma0'], 'k--', linewidth=1,
                 label='Sharp-crack inviscid reference')
    axes[0].set(title='(a) Inlet pressure', xlabel='Normalized injected volume',
                ylabel=r'$p/\sigma_0$')
    for threshold, values in profiles['reference_coordinate_tip_threshold_histories'].items():
        axes[1].plot(volume, np.asarray(values) / p['ell0'], linewidth=1.2,
                     label=rf'Computed $d={threshold}$ crossing')
    axes[1].fill_between(length['volume'], length['value'] - length['half_stroke_width'],
                         length['value'] + length['half_stroke_width'],
                         color='.6', alpha=.4, label='Published phase-field stroke')
    axes[1].plot(volume, np.asarray(reference['half_length']) / p['ell0'],
                 'k--', linewidth=1, label='Sharp-crack inviscid reference')
    axes[1].set(title='(b) Damage-contour growth', xlabel='Normalized injected volume',
                ylabel=r'Reference half-length / $\ell_0$')
    for axis in axes:
        axis.grid(alpha=.2)
        axis.legend(fontsize=9)
    base = Path('build/reference-model/wilson-landis/KGD-full-toughness-history-paper-r2')
    output = E / 'KGD-full-toughness-history-paper-r2.json'
    assert not output.exists() and not base.with_suffix('.pdf').exists()
    for suffix in ['.pdf', '.png']:
        fig.savefig(base.with_suffix(suffix), dpi=180)
        paths.append(base.with_suffix(suffix))
    plt.close(fig)
    output.write_text(json.dumps(dict(scope=__doc__, render_completed=True, case=case,
        artifacts=[str(base.with_suffix(s)) for s in ['.pdf', '.png']],
        original_six_audits_and_fresh_native_readback_passed=True,
        published_stroke_footprints_without_midpoint_curve=True,
        physical_crack_surfaces_identified=False,
        full_KGD_agreement_verified=False, mesh_or_time_convergence_verified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output)


if __name__ == '__main__':
    main()
