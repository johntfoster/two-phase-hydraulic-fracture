"""Summarize provisional opening fits and fluxes at matched current sections.

Keep measured element spacing, damage width and localization distinct from
candidate opening. Preserve signed fluxes and report missing physical gates.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    table = Path('build/reference-model')/(args.name+'.csv')
    assert not output.exists() and not table.exists()
    pipeline_path = E/'physical-water-aligned-candidate-window-flux-pipeline-r2.json'
    pipeline = json.loads(pipeline_path.read_text())
    assert pipeline['passed'] and len(pipeline['records']) == 8
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    paths = [Path(__file__), pipeline_path]
    rows = []
    for pair in pipeline['records']:
        sources = [Path(pair[k]) for k in ['opening', 'profiles', 'comparison']]
        opening, flow, comparison = [json.loads(p.read_text()) for p in sources]
        assert sha(sources[2]) == pair['comparison_sha256']
        for record in [opening, flow, comparison]:
            for p, h in record['bindings'].items():
                assert sha(p) == h, p
        assert opening['fit_alignment_at_fixed_current_cut']
        assert comparison['fixed_window_records_exactly_reproduced']
        assert flow['phases'] == ['w']
        run_path = E/(opening['case']+'.json')
        run = json.loads(run_path.read_text())
        units = run['parameters']['unit_scales_SI']
        L, T = units['length'], units['time']
        windows = {(r['time'], r['reference_station']): r for r in flow['records']
                   if r['interval_kind'] == 'sampling_window'}
        assert len(opening['records']) == len(comparison['records']) == len(windows) == 5
        for fitted, flux in zip(opening['records'], comparison['records']):
            window = windows[(fitted['time'], fitted['reference_station'])]
            assert flux['time_s'] == fitted['time']*T
            assert flux['reference_station_m'] == fitted['reference_station']*L
            assert flux['candidate_available'] and flux['phase'] == 'w'
            primary = fitted['primary_candidate']
            geometry = fitted['candidate_opening_current_geometry']
            diagnostic = window['phase_diagnostics'][0]
            def span(name):
                interval = diagnostic[name]['span_5_95']
                return (interval[1]-interval[0])*L if interval else None
            damage = {v['damage_threshold']:v['current_width'] for v in fitted['damage_band_widths']}
            row = dict(saved_state_index=pair['saved_state_index'], fit_window_scale=float(pair['fit_tag'])/10,
                time_s=flux['time_s'], distance_behind_own_tip_m=flux['distance_behind_own_tip_m'],
                reference_station_m=flux['reference_station_m'],
                aligned_reference_tangent_shift_m=primary['common_reference_tangent_shift']*L,
                candidate_opening_m=primary['opening']*L,
                candidate_current_spacing_minimum_m=geometry['current_spacing_minimum']*L,
                candidate_current_spacing_maximum_m=geometry['current_spacing_maximum']*L,
                candidate_effective_current_elements=geometry['effective_current_elements'],
                damage_half_level_width_m=damage[.5]*L if damage[.5] is not None else None,
                absolute_relative_flux_span_5_95_m=span('volume_flux_localization'),
                squared_velocity_gradient_span_5_95_m=span('velocity_gradient_localization'),
                heating_span_5_95_m=span('shear_heating_localization'),
                physical_opening_m=None, physical_opening_resolution_verified=False)
            for quantity, values in flux['fluxes'].items():
                for key, value in values.items():
                    row[quantity+'_'+key] = value
            rows.append(row)
        paths.extend(sources+[run_path])
    sensitivities = []
    for state in [170, 178, 184, 200]:
        selected = [r for r in rows if r['saved_state_index'] == state]
        distances = sorted({r['distance_behind_own_tip_m'] for r in selected})
        assert len(distances) == 5
        for distance in distances:
            pair = sorted([r for r in selected if r['distance_behind_own_tip_m'] == distance],
                          key=lambda r:r['fit_window_scale'])
            assert [r['fit_window_scale'] for r in pair] == [1.5, 2.]
            assert pair[0]['relative_volume_flux_fixed_window'] == pair[1]['relative_volume_flux_fixed_window']
            a, b = [r['candidate_opening_m'] for r in pair]
            sensitivities.append(dict(saved_state_index=state, distance_behind_own_tip_m=distance,
                signed_relative_opening_change=(b-a)/a))
    with table.open('x') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    paths.append(table)
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, records=rows,
        opening_fit_sensitivities=sensitivities, table=str(table),
        all_fixed_window_records_exactly_reproduced=True,
        candidate_opening_range_m=[min(r['candidate_opening_m'] for r in rows), max(r['candidate_opening_m'] for r in rows)],
        maximum_candidate_effective_current_elements=max(r['candidate_effective_current_elements'] for r in rows),
        verified_physical_opening_range_m=None, near_tip_physical_resolution_limit_m=None,
        porous_matrix_flow_outside_candidate_is_permitted=True,
        physical_sides_accepted=False, physical_opening_resolution_verified=False,
        slit_conductance_verified=False, full_physics_acceptance_verified=False,
        bindings={str(p):sha(p) for p in dict.fromkeys(paths)}), indent=2)+'\n')
    print(output, 'candidate sections', len(rows), flush=True)


if __name__ == '__main__':
    main()
