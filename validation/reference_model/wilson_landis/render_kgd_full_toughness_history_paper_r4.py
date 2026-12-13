"""Render full coarse toughness history and the qualified fine prefix against Figure6.

Keep the extracted published stroke as a footprint, not resolved point data.
Pressure history coverage does not establish agreement or mesh convergence.
"""
from pathlib import Path
import argparse
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fine-qualification', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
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
    fine_owner = read(args.fine_qualification)
    assert fine_owner['passed']
    fine_case = fine_owner['qualified_case']
    fine = read(fine_owner['qualified_pressure_history'])
    fine_profiles = read(fine_owner['qualified_profiles'])
    fine_observables = read(fine_owner['qualified_observations'])
    assert fine['passed'] and fine['physical_qualification_inherited_from_each_source']
    assert fine_profiles['case'] == fine_observables['case'] == fine_case
    fine_pressure_records = fine['joined_accepted_records']
    fine_native_states = fine_owner['qualified_saved_states']
    assert fine_pressure_records == len(fine['comparison_injected_volume'])
    assert fine_native_states == len(fine_observables['comparison_injected_volume'])
    assert fine_owner['native_checkpoint_counter'] == f'{fine_native_states - 1:04d}'
    assert abs(fine['accepted_volume_interval'][-1] - fine_owner['normalized_endpoint']) < 1e-12
    for key in ['G','K','K_s','Gc','ell_s','reference_solid_fraction','beta_s','water_bulk','opening_scale','time_scale']:
        assert fine_observables['parameters'][key] == p[key], key
    from kgd_single_water_input_reduction import reduction
    reductions = []
    for case_name in [case, fine_case]:
        row, extra = reduction(case_name)
        reductions.append(row)
        paths += extra
    paths.append(Path(__file__).with_name('kgd_single_water_input_reduction.py'))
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
                 color='C0', linewidth=1.5, label='Coarse finite model')
    axes[0].fill_between(pressure['volume'], pressure['value'] - pressure['half_stroke_width'],
                         pressure['value'] + pressure['half_stroke_width'],
                         color='.6', alpha=.4, label='Published phase-field stroke')
    axes[0].plot(volume, reference['pressure_over_sigma0'], 'k--', linewidth=1,
                 label='Sharp-crack inviscid reference')
    axes[0].plot(fine['comparison_injected_volume'], fine['inlet_pressure_over_sigma0'], '-.',
                 color='#984ea3', linewidth=1.7, label='Fine finite model (available range)')
    axes[0].set(title='(a) Inlet pressure', xlabel='Normalized injected volume',
                ylabel=r'$p/\sigma_0$')
    for threshold, values in profiles['reference_coordinate_tip_threshold_histories'].items():
        axes[1].plot(volume, np.asarray(values) / p['ell0'], linewidth=1.2,
                     label=rf'Coarse $d={threshold}$ crossing')
    axes[1].fill_between(length['volume'], length['value'] - length['half_stroke_width'],
                         length['value'] + length['half_stroke_width'],
                         color='.6', alpha=.4, label='Published phase-field stroke')
    axes[1].plot(volume, np.asarray(reference['half_length']) / p['ell0'],
                 'k--', linewidth=1, label='Sharp-crack inviscid reference')
    axes[1].plot(fine_observables['comparison_injected_volume'],
                 np.asarray(fine_profiles['reference_coordinate_tip_threshold_histories']['0.5']) / p['ell0'], '-.',
                 color='#984ea3', linewidth=1.7, label=r'Fine $d=0.5$ (available prefix)')
    axes[1].set(title='(b) Damage-contour growth', xlabel='Normalized injected volume',
                ylabel=r'Reference half-length / $\ell_0$')
    for axis in axes:
        axis.grid(alpha=.2)
        axis.legend(fontsize=9)
    base = Path('build/reference-model/wilson-landis') / args.name
    output = E / (args.name + '.json')
    assert not output.exists() and not base.with_suffix('.pdf').exists()
    for suffix in ['.pdf', '.png']:
        fig.savefig(base.with_suffix(suffix), dpi=180)
        paths.append(base.with_suffix(suffix))
    plt.close(fig)
    output.write_text(json.dumps(dict(scope=__doc__, render_completed=True, case=case,
        artifacts=[str(base.with_suffix(s)) for s in ['.pdf', '.png']],
        fine_case=fine_case, fine_pressure_records=fine_pressure_records,
        fine_native_loaded_states=fine_native_states, fine_qualification=args.fine_qualification,
        fine_pressure_interval=fine['accepted_volume_interval'],fine_length_interval=fine_observables['accepted_volume_interval'],
        fine_complete_published_pressure_volume_range_covered=False,
        single_water_input_reductions=reductions,
        original_six_audits_and_fresh_native_readback_passed=True,
        published_stroke_footprints_without_midpoint_curve=True,
        physical_crack_surfaces_identified=False,
        full_KGD_agreement_verified=False, mesh_or_time_convergence_verified=False,
        bindings={str(path): sha(path) for path in paths}), indent=2) + '\n')
    print(output)


if __name__ == '__main__':
    main()
