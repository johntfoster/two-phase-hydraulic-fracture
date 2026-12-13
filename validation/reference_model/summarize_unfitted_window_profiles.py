"""Keep unresolved wall fits separate from current spacing and flow localization."""
from pathlib import Path
import argparse
import csv
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profiles', nargs='+', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    output = E/(args.name+'.json')
    table = Path('build/reference-model')/(args.name+'.csv')
    assert not output.exists() and not table.exists()
    paths, rows, case = [Path(__file__)], [], None
    for name in args.profiles:
        path = E/(name+'.json')
        flow = json.loads(path.read_text())
        assert flow['phases'] == ['w'] and flow['sampling_window_is_not_aperture']
        case = case or flow['case']
        assert flow['case'] == case
        run_path = E/(case+'.json'); run = json.loads(run_path.read_text())
        units = run['parameters']['unit_scales_SI']
        L, T = units['length'], units['time']
        opening_paths = [Path(p) for p in flow['bindings'] if p.endswith('-opening-r1.json')]
        assert len(opening_paths) == 1
        opening = json.loads(opening_paths[0].read_text())
        for record in [flow, opening]:
            for p, h in record['bindings'].items():
                assert sha(p) == h, p
        lookup = {(r['time'], r['reference_station']): r for r in opening['records']}
        for record in flow['records']:
            assert record['interval_kind'] == 'sampling_window'
            fitted = lookup[(record['time'], record['reference_station'])]
            assert 'primary_candidate' not in fitted
            geometry = fitted['sampling_section_geometry']
            diagnostic = record['phase_diagnostics'][0]
            def span(name):
                interval = diagnostic[name]['span_5_95']
                return (interval[1]-interval[0])*L if interval else None
            def cells(name):
                return len(diagnostic[name]['cells_carrying_90_percent'])
            speeds = [p['intrinsic_velocity'][0]*L/T for p in record['profile']['samples']]
            damage = {r['damage_threshold']: r['current_width'] for r in fitted['damage_band_widths']}
            values = fitted['candidate_opening_range']
            rows.append(dict(time_s=record['time']*T,
                distance_behind_own_tip_m=record['own_tip_distance']['measured_current_distance']*L,
                reference_station_m=record['reference_station']*L,
                physical_opening_m=None, physical_opening_effective_elements=None,
                preferred_side_fit_available=False,
                alternate_fit_minimum_m=values[0]*L if values else None,
                alternate_fit_maximum_m=values[1]*L if values else None,
                window_current_spacing_minimum_m=geometry['current_spacing_minimum']*L,
                window_current_spacing_maximum_m=geometry['current_spacing_maximum']*L,
                damage_half_level_width_m=damage[.5]*L if damage[.5] is not None else None,
                velocity_gradient_span_5_95_m=span('velocity_gradient_localization'),
                velocity_gradient_cells_carrying_90_percent=cells('velocity_gradient_localization'),
                heating_span_5_95_m=span('shear_heating_localization'),
                heating_cells_carrying_90_percent=cells('shear_heating_localization'),
                minimum_sampled_intrinsic_water_velocity_m_per_s=min(speeds),
                maximum_sampled_intrinsic_water_velocity_m_per_s=max(speeds),
                wider_window_relative_volume_flux_m2_per_s=record['profile']['integrated']['relative_volume_flux'][0]*L*L/T))
        paths.extend([path, opening_paths[0], run_path])
    with table.open('x') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    paths.append(table)
    output.write_text(json.dumps(dict(scope=__doc__, case=case, records=rows, table=str(table),
        preferred_side_fits_unavailable=len(rows), verified_physical_opening_range_m=None,
        near_tip_physical_resolution_limit_m=None, sampling_window_is_not_aperture=True,
        physical_opening_resolution_verified=False, full_physics_acceptance_verified=False,
        bindings={str(p):sha(p) for p in dict.fromkeys(paths)}), indent=2)+'\n')
    print(output, table, 'unresolved sections:', len(rows), flush=True)


if __name__ == '__main__':
    main()
