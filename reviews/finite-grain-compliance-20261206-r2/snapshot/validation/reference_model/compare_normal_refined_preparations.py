"""Compare static opening candidates without certifying propagating flow.

The side-fit sensitivity and unresolved localization remain separate from
the change under normal mesh refinement. All lengths use the recorded
millimetre reference scale.
"""
from pathlib import Path
import hashlib
import json


def main():
    root = Path('validation/evidence/reference-model')
    names = ['physical-water-normal8-static-opening-r1',
             'physical-water-normal16-static-opening-r2']
    hashes, observations = {}, []
    for name in names:
        path = root / (name + '.json')
        data = json.loads(path.read_text())
        assert data['static_preparation_measurement']
        assert not data['physical_viscosity_opening_range_established']
        for source, digest in data['bindings'].items():
            assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == digest, source
        hashes[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
        rows = {}
        for row in data['records']:
            assert not row['physical_side_identification_accepted']
            assert not row['advancing_tip_matched']
            candidate = row['primary_candidate']
            geometry = row['candidate_opening_current_geometry']
            assert candidate['opening'] == geometry['opening']
            rows[row['reference_station']] = dict(
                opening_nm=candidate['opening'] * 1e6,
                side_fit_range_nm=[value * 1e6 for value in row['candidate_opening_range']],
                effective_current_elements=geometry['effective_current_elements'],
                current_spacing_nm=[geometry[key] * 1e6 for key in
                                    ('current_spacing_minimum', 'current_spacing_maximum')],
                localization_error=row.get('excess_normal_strain_localization_error'),
                damage_half_level_width_nm=next(
                    entry['current_width'] * 1e6 for entry in row['damage_band_widths']
                    if entry['damage_threshold'] == .5))
        observations.append(rows)
    assert observations[0].keys() == observations[1].keys()
    records = []
    for station, coarse in observations[0].items():
        fine = observations[1][station]
        delta = abs(fine['opening_nm'] - coarse['opening_nm'])
        records.append(dict(reference_station=station, coarse=coarse, fine=fine,
                            absolute_opening_change_nm=delta,
                            relative_opening_change=delta / abs(fine['opening_nm']),
                            coarse_side_fit_range_over_refinement_change=(
                                max(coarse['side_fit_range_nm']) - min(coarse['side_fit_range_nm'])) / delta))
    output = root / 'physical-water-normal8-16-static-comparison-r1.json'
    assert not output.exists()
    result = dict(scope=__doc__, records=records, source_sha256=hashes,
                  reader_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  physical_side_identification_accepted=False,
                  propagation_verified=False, flow_convergence_verified=False,
                  physical_viscosity_opening_range_established=False)
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
