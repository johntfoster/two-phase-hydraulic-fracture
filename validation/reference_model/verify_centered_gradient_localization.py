"""Check completed localization against unchanged fits and signed primitives."""
from pathlib import Path
import argparse
import hashlib
import json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=int, choices=[8, 16], default=16)
    args = parser.parse_args()
    root = Path('validation/evidence/reference-model')
    prefix = f'physical-water-normal{args.target}'
    current = root / (prefix + '-static-opening-centered-gradient-r1.json')
    previous = root / (prefix + ('-static-opening-r1.json' if args.target == 8
                                else '-static-opening-r2.json'))
    primitive = root / 'physical-water-normal8-16-signed-primitive-r1.json'
    data, old, check = [json.loads(path.read_text()) for path in
                        [current, previous, primitive]]
    sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    for document in [data, old, check]:
        for path, digest in document['bindings'].items():
            assert sha(path) == digest, path
    assert data['case'] == old['case']
    assert data['static_preparation_measurement']
    references = {row['reference_station']: row for row in check['records']
                  if row['case'] == data['case']}
    assert len(data['records']) == len(old['records']) == len(references)
    records = []
    for row, prior in zip(data['records'], old['records']):
        for key in ['reference_station', 'time', 'fit_candidates',
                    'primary_candidate', 'candidate_opening_current_geometry',
                    'damage_band_widths']:
            assert row[key] == prior[key], key
        assert 'excess_normal_strain_localization_error' not in row
        result = row['excess_normal_strain_localization']
        assert result['relative_tolerance'] == 1e-9
        assert result['positive_integral'] > 0 and result['negative_integral'] <= 0
        reference = references[row['reference_station']]['signed_integral']
        error = abs(result['signed_integral'] - reference)
        assert error < 1e-9 * abs(row['primary_candidate']['opening'])
        width = result['span_5_95'][1] - result['span_5_95'][0]
        records.append(dict(reference_station=row['reference_station'],
                            positive_integral=result['positive_integral'],
                            negative_integral=result['negative_integral'],
                            signed_primitive_difference=error,
                            strain_localization_width_nm=width * 1e6,
                            opening_candidate_nm=row['primary_candidate']['opening'] * 1e6,
                            cells_carrying_90_percent=len(result['cells_carrying_90_percent']),
                            physical_sides_accepted=False))
    paths = [Path(__file__), current, previous, primitive]
    output = root / (prefix + '-localization-centered-gradient-check-r1.json')
    assert not output.exists()
    output.write_text(json.dumps(dict(scope=__doc__, records=records,
                      bindings={str(path): sha(path) for path in paths}, passed=True,
                      flow_localization_verified=False, propagation_verified=False),
                      indent=2) + '\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
