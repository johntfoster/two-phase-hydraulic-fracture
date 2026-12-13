"""Tabulate four-stage opening-fit sensitivity and retained resolution limits."""
from pathlib import Path
import argparse
import csv
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparisons', nargs='+', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    paths = [E/(name+'.json') for name in args.comparisons]
    data = [json.loads(path.read_text()) for path in paths]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for record in data:
        for p, h in record['bindings'].items():
            assert sha(p) == h, p
    assert len({r['case'] for r in data}) == 1
    assert len({r['records'][0]['time_s'] for r in data}) == len(data)
    rows = [r for case in data for r in case['records']]
    by_distance = []
    for index, first in enumerate(data[0]['records']):
        selected = [r['records'][index] for r in data]
        distance = first['distance_behind_own_tip_m']
        assert all(abs(r['distance_behind_own_tip_m']-distance) < 1e-12 for r in selected)
        changes = [r['maximum_relative_preferred_fit_change_from_first_available'] for r in selected]
        assert all(value is not None for value in changes)
        by_distance.append(dict(distance_behind_own_tip_m=distance,
            minimum_relative_preferred_fit_change=min(changes),
            maximum_relative_preferred_fit_change=max(changes)))
    counts, positive, apertures, effective = {}, {}, [], []
    table_rows = []
    for row in rows:
        for family in row['families']:
            scale = str(family['normal_window_scale'])
            counts[scale] = counts.get(scale, 0)+int(family['preferred_fit_available'])
            value = family['signed_opening_candidate_m']
            positive[scale] = positive.get(scale, 0)+int(value is not None and value > 0)
            if value is not None:
                apertures.append(value)
            if family['candidate_effective_current_elements'] is not None:
                effective.append(family['candidate_effective_current_elements'])
            table_rows.append(dict(time_s=row['time_s'],
                distance_behind_own_tip_m=row['distance_behind_own_tip_m'],
                normal_window_scale=family['normal_window_scale'],
                preferred_fit_available=family['preferred_fit_available'],
                signed_opening_candidate_m=value,
                candidate_effective_current_elements=family['candidate_effective_current_elements'],
                maximum_relative_preferred_fit_change=row['maximum_relative_preferred_fit_change_from_first_available'],
                physical_opening_accepted=False))
    output = E/(args.name+'.json')
    table = Path('build/reference-model')/(args.name+'.csv')
    assert not output.exists() and not table.exists()
    with table.open('x') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(table_rows[0]))
        writer.writeheader(); writer.writerows(table_rows)
    paths.extend([Path(__file__), table])
    result = dict(scope=__doc__, case=data[0]['case'], stages=len(data), sections=len(rows),
        preferred_fit_counts_by_scale=counts, positive_preferred_fit_counts_by_scale=positive,
        signed_preferred_candidate_range_m=[min(apertures), max(apertures)] if apertures else None,
        maximum_candidate_effective_current_elements=max(effective) if effective else None,
        sensitivity_by_distance=by_distance, table=str(table), records=rows,
        verified_physical_opening_range_m=None, near_tip_resolution_limit_m=None,
        physical_opening_resolution_verified=False, full_physics_acceptance_verified=False,
        original_missing_fits_retained=True, wider_window_fluxes_not_substituted_for_aperture_fluxes=True,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, 'counts', counts, 'maximum candidate elements', result['maximum_candidate_effective_current_elements'], flush=True)


if __name__ == '__main__':
    main()
