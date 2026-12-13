"""Report measured current sections without implying physical acceptance.

Keep candidate displacement opening, full current cell chords, damage widths
and deformation/flow localization separate. Immutable accepted snapshots are
eligible data; their source run and original mass/work checks may remain open.
"""
from pathlib import Path
import argparse
import hashlib
import json
from accepted_history_snapshot import require_closed_history_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case'); parser.add_argument('--opening', required=True)
    parser.add_argument('--flow', required=True); parser.add_argument('--domain', required=True)
    parser.add_argument('--name', required=True); args = parser.parse_args()
    E = Path('validation/evidence/reference-model'); output = E/(args.name+'.json'); assert not output.exists()
    paths = [Path(__file__)]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    def read(name):
        p = E/(name+'.json'); j = json.loads(p.read_text())
        for q, h in j.get('bindings', {}).items(): assert sha(q) == h, q
        paths.append(p); return j
    run, opening, flow, domain = [read(v) for v in [args.case, args.opening, args.flow, args.domain]]
    assert require_closed_history_data(run) and run['all_ranks_library_verified']
    assert domain['passed'] and domain['case'] == opening['case'] == flow['case'] == args.case
    assert not run['parameters']['matched'] and run['parameters']['grain_compliance_choice'] == 'physical'
    units = run['parameters']['unit_scales_SI']; L, T = units['length'], units['time']
    assert L > 0 and T > 0
    phases = flow['phases']; records = []
    for row in opening['records']:
        s = row['reference_station']; time = row['time']
        base = dict(time_s=time*T,
            distance_behind_own_tip_m=row['own_tip_distance']['measured_current_distance']*L,
            reference_station_nd=s, current_normal=row['current_normal'],
            side_fit_candidate_range_m=[L*v for v in row.get('candidate_opening_range', [])],
            physical_sides_accepted=False, fully_developed_slit_assumptions_verified=False)
        geometry = row.get('candidate_opening_current_geometry')
        if geometry is None:
            base.update(available=False, reason='No positive candidate current opening geometry.');records.append(base);continue
        matching = [v for v in flow['records'] if v['reference_station'] == s and v['time'] == time]
        windows = [v for v in matching if v.get('interval_kind') == 'sampling_window']
        candidates = [v for v in matching if v.get('interval_kind') == 'candidate_opening']
        assert len(windows) == len(candidates) == 1
        window, candidate = windows[0], candidates[0]
        strain = row['excess_normal_strain_localization']
        base.update(available=True, candidate_opening_m=L*geometry['opening'],
            full_current_normal_spacing_m={key:L*geometry['current_spacing_'+key] for key in ['minimum','median','maximum']},
            intersecting_cells=geometry['intersecting_cells'], effective_current_elements=geometry['effective_current_elements'],
            damage_band_width_m=[dict(threshold=v['damage_threshold'],width=None if v['current_width'] is None else L*v['current_width']) for v in row['damage_band_widths']],
            positive_excess_normal_strain_90percent_span_m=L*(strain['span_5_95'][1]-strain['span_5_95'][0]),
            excess_normal_strain_cells_carrying_90percent=len(strain['cells_carrying_90_percent']),
            phase_diagnostics=[])
        for index, phase in enumerate(phases):
            a = window['phase_diagnostics'][index]; b = candidate['phase_diagnostics'][index]
            assert a['phase'] == b['phase'] == phase and not a['slit_assumptions_verified'] and not b['slit_assumptions_verified']
            total = a['volume_flux_localization']['positive_integral']; inside = b['volume_flux_localization']['positive_integral']
            fraction = inside/total if total != 0 else None
            if fraction is not None: assert -1e-10 <= fraction <= 1+1e-10
            gradient = a['velocity_gradient_localization']['span_5_95']
            flux = a['volume_flux_localization']['span_5_95']
            base['phase_diagnostics'].append(dict(phase=phase,
                window_signed_relative_volume_flux_m2_s=L*L/T*window['profile']['integrated']['relative_volume_flux'][index],
                candidate_signed_relative_volume_flux_m2_s=L*L/T*candidate['profile']['integrated']['relative_volume_flux'][index],
                fraction_of_window_relative_flux_magnitude_inside_candidate=fraction,
                fraction_of_window_relative_flux_magnitude_outside_candidate=None if fraction is None else 1-fraction,
                window_flux_magnitude_90percent_span_m=L*(flux[1]-flux[0]),
                window_intrinsic_velocity_gradient_squared_90percent_span_m=L*(gradient[1]-gradient[0]),
                window_shear_heating_localization_nd=a['shear_heating_localization'],
                candidate_conditional_slit_flux_m2_s=L*L/T*b['conditional_uniform_full_open_slit_flux'],
                slit_assumptions_verified=False,
                sampling_estimate=window['profile_quadrature8_to16_comparison']['quantities']['intrinsic_velocity'][index]))
        records.append(base)
    result = dict(passed=True, scope=__doc__, case=args.case, records=records,
        source_accepted_snapshot=bool(run.get('accepted_history_snapshot')),
        source_execution_complete=run['exit_code'] == 0,
        full_mass_work_acceptance_established=False, unit_scales_SI=units,
        physical_sides_accepted=False, resolved_propagation_verified=False,
        approximate_eight_against_finer_verified=False, physical_opening_range_verified=None,
        capillary_matrix_and_fracture_followup='Retain positive capillarity through full damage.',
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result,indent=2)+'\n'); print(output)


if __name__ == '__main__': main()
