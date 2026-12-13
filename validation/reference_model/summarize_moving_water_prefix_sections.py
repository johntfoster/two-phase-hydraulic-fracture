"""Report measured moving-water sections without certifying an aperture.

Keep signed relative and absolute phase fluxes distinct. The fraction of the
absolute relative-flux integral outside a fit candidate is a localization
diagnostic, not a leakage or conductance error.
"""
from pathlib import Path
import csv
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    evidence = Path('validation/evidence/reference-model')
    case = 'localwell-n48-moving-boundary-water-through0p3-r1'
    opening_path = evidence / (case + '-current-normal-opening-r1.json')
    flow_path = evidence / (case + '-current-normal-flow-r1.json')
    source_path = evidence / (case + '.json')
    audit_path = evidence / (case + '-audits-r1.json')
    opening, flow, source, audits = [checked(path) for path in
                                   [opening_path, flow_path, source_path, audit_path]]
    assert audits['passed'] and flow['case'] == opening['case'] == case
    assert flow['phases'] == ['w'] and flow['grain_compliance_choice'] == 'physical'
    assert flow['phase_profiles_at_both_quadratures_retained']
    units = source['parameters']['unit_scales_SI']
    length, time = units['length'], units['time']
    flux_scale = length * length / time
    groups = {}
    for row in flow['records']:
        groups.setdefault((row['time'], row['reference_station']), {})[row['interval_kind']] = row
    rows = []

    def span(localization):
        interval = localization.get('span_5_95') if localization else None
        return (interval[1] - interval[0]) * length if interval else None

    for section in opening['records']:
        group = groups[(section['time'], section['reference_station'])]
        full, candidate = group['sampling_window'], group['candidate_opening']
        assert full['own_tip_distance'] == candidate['own_tip_distance'] == section['own_tip_distance']
        geometry = section['candidate_opening_current_geometry']
        diagnostic, inner = full['phase_diagnostics'][0], candidate['phase_diagnostics'][0]
        absolute_integral = diagnostic['volume_flux_localization']['positive_integral'] * flux_scale
        inner_absolute = inner['volume_flux_localization']['positive_integral'] * flux_scale
        sampling = {}
        for kind, record in group.items():
            sampling[kind] = max(value['relative_L2'] or 0.
                                 for values in record['profile_quadrature8_to16_comparison']['quantities'].values()
                                 for value in values)
        widths = [value['current_width'] for value in section['damage_band_widths']
                  if value['damage_threshold'] == .5]
        assert len(widths) == 1
        rows.append(dict(time_s=section['time'] * time,
            reference_tip_distance_m=section['own_tip_distance']['reference_distance'] * length,
            current_tip_tangent_projection_m=section['own_tip_distance']['current_tip_to_section_tangent_projection'] * length,
            fit_candidate_opening_m=geometry['opening'] * length,
            maximum_current_normal_chord_m=geometry['current_spacing_maximum'] * length,
            effective_current_elements=geometry['effective_current_elements'],
            damage_half_level_width_m=widths[0] * length if widths[0] is not None else None,
            normal_strain_90percent_span_m=span(section.get('excess_normal_strain_localization')),
            relative_volume_flux_90percent_span_m=span(diagnostic['volume_flux_localization']),
            intrinsic_velocity_gradient_90percent_span_m=span(diagnostic['velocity_gradient_localization']),
            shear_heating_90percent_span_m=span(diagnostic['shear_heating_localization']),
            window_signed_relative_volume_flux_m2_per_s=full['profile']['integrated']['relative_volume_flux'][0] * flux_scale,
            candidate_signed_relative_volume_flux_m2_per_s=candidate['profile']['integrated']['relative_volume_flux'][0] * flux_scale,
            window_signed_absolute_volume_flux_m2_per_s=full['profile']['integrated']['absolute_volume_flux'][0] * flux_scale,
            absolute_relative_flux_fraction_outside_candidate=(absolute_integral-inner_absolute)/absolute_integral if absolute_integral else None,
            candidate_conditional_slit_flux_m2_per_s=inner['conditional_uniform_full_open_slit_flux'] * flux_scale,
            maximum_profile_sampling_relative_L2=max(sampling.values()),
            physical_sides_identified=False, slit_conductance_verified=False))
    assert len(rows) == 6
    output = evidence / (case + '-current-normal-sections-r1.json')
    table = Path('build/reference-model') / (case + '-current-normal-sections-r1.csv')
    assert not output.exists() and not table.exists()
    with table.open('x') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    paths = [Path(__file__), opening_path, flow_path, source_path, audit_path, table]
    result = dict(scope=__doc__, measured_sections=rows, CSV=str(table),
                  accepted_prefix_physical_audits_passed=True,
                  current_normal_chords_measured=True, damage_band_width_separate=True,
                  conditional_slit_assumptions_satisfied=False,
                  physical_sides_identified=False, resolved_propagation_verified=False,
                  eight_elements_against_finer_verified=False,
                  verified_physical_viscosity_opening_range=None,
                  item9_complete=False, bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(output)
    for row in rows:
        print(row['time_s'], row['reference_tip_distance_m'], row['effective_current_elements'],
              row['absolute_relative_flux_fraction_outside_candidate'], flush=True)


if __name__ == '__main__':
    main()
