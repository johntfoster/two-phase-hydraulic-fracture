"""Compare preferred and alternative side fits without accepting an aperture."""
from pathlib import Path
import argparse
import csv
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--openings', nargs='+', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    paths = [E/(name+'.json') for name in args.openings]
    data = [json.loads(path.read_text()) for path in paths]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for record in data:
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    case = data[0]['case']
    assert all(r['case'] == case for r in data)
    plans = [r['sampling_plan'] for r in data]
    assert len({p['regularization_length'] for p in plans}) == 1
    assert len({p['tangent_half_width'] for p in plans}) == 1
    scales = [r.get('normal_window_scale', 1.) for r in data]
    assert len(set(scales)) == len(scales)
    keys = [(r['time'], r['reference_station']) for r in data[0]['records']]
    for record in data:
        assert keys == [(r['time'], r['reference_station']) for r in record['records']]
    run_path = E/(case+'.json')
    run = json.loads(run_path.read_text())
    L, T = [run['parameters']['unit_scales_SI'][k] for k in ['length', 'time']]
    rows, table_rows = [], []
    for index, (time, station) in enumerate(keys):
        records = [r['records'][index] for r in data]
        assert all(r['own_tip_distance'] == records[0]['own_tip_distance'] for r in records)
        families, values, all_candidates = [], [], []
        for scale, record in zip(scales, records):
            primary = record.get('primary_candidate')
            geometry = record.get('candidate_opening_current_geometry')
            value = primary['opening']*L if primary else None
            candidates = [r['opening']*L for r in record['fit_candidates'] if 'opening' in r]
            all_candidates.extend(candidates)
            if value is not None:
                values.append(value)
            families.append(dict(normal_window_scale=scale, preferred_fit_available=primary is not None,
                signed_opening_candidate_m=value,
                candidate_effective_current_elements=geometry['effective_current_elements'] if geometry else None,
                successful_alternative_fits=len(candidates),
                failed_alternative_fits=sum('error' in r for r in record['fit_candidates'])))
        relative = max(abs(value-values[0]) for value in values)/abs(values[0]) if values and values[0] != 0 else None
        row = dict(time_s=time*T, reference_station_m=station*L,
            distance_behind_own_tip_m=records[0]['own_tip_distance']['measured_current_distance']*L,
            families=families, maximum_relative_preferred_fit_change_from_first_available=relative,
            all_fit_signed_range_m=[min(all_candidates), max(all_candidates)] if all_candidates else None,
            physical_opening_accepted=False)
        rows.append(row)
        table_row = {k:row[k] for k in ['time_s', 'reference_station_m', 'distance_behind_own_tip_m']}
        for family in families:
            tag = str(family['normal_window_scale']).replace('.', 'p')
            table_row['candidate_scale'+tag+'_m'] = family['signed_opening_candidate_m']
            table_row['candidate_scale'+tag+'_effective_elements'] = family['candidate_effective_current_elements']
        table_row['maximum_relative_preferred_fit_change'] = relative
        table_rows.append(table_row)
    output = E/(args.name+'.json')
    table = Path('build/reference-model')/(args.name+'.csv')
    assert not output.exists() and not table.exists()
    with table.open('x') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(table_rows[0]))
        writer.writeheader(); writer.writerows(table_rows)
    paths.extend([Path(__file__), run_path, table])
    output.write_text(json.dumps(dict(scope=__doc__, case=case, records=rows, table=str(table),
        same_saved_fields_and_tip_stations=True, fracture_regularization_unchanged=True,
        tangent_width_unchanged=True, original_missing_fits_retained=True,
        sampling_domains_may_differ=True, phase_fluxes_not_compared_across_different_windows=True,
        physical_opening_resolution_verified=False, full_physics_acceptance_verified=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, [(r['distance_behind_own_tip_m'], r['maximum_relative_preferred_fit_change_from_first_available']) for r in rows], flush=True)


if __name__ == '__main__':
    main()
