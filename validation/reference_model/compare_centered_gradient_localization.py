"""Compare static localization using the same qualified reader on both meshes.

Whole-cell inclusion brackets use the recorded nonnegative cell integrals;
they are bookkeeping bounds, not rigorous quadrature error certificates.
They describe excess strain, not phase flow or physical crack-wall locations.
"""
from pathlib import Path
import hashlib
import json


def main():
    root = Path('validation/evidence/reference-model')
    digest = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
    data, checks, hashes = [], [], {}
    for target in [8, 16]:
        stem = f'physical-water-normal{target}'
        measurement = root / (stem + '-static-opening-centered-gradient-r1.json')
        gate = root / (stem + '-localization-centered-gradient-check-r1.json')
        check = json.loads(gate.read_text()); assert check['passed']
        for path, expected in check['bindings'].items():
            assert digest(path) == expected, path
        row = json.loads(measurement.read_text())
        for path, expected in row['bindings'].items():
            assert digest(path) == expected, path
        data.append(row); checks.append(check)
        hashes.update({str(path): digest(path) for path in [measurement, gate]})
    records = []
    for coarse, fine in zip(data[0]['records'], data[1]['records']):
        assert coarse['reference_station'] == fine['reference_station']
        summaries = []
        for row in [coarse, fine]:
            result = row['excess_normal_strain_localization']
            opening = row['primary_candidate']['opening']
            lower, upper = -opening / 2, opening / 2
            contained, intersects = 0., 0.
            for cell in result['cell_intervals']:
                lo, hi = cell['interval']; amount = cell['positive_integral']
                assert amount >= 0
                if lo >= lower and hi <= upper:
                    contained += amount
                if hi > lower and lo < upper:
                    intersects += amount
            total = result['positive_integral']
            summaries.append(dict(
                opening_nm=opening * 1e6,
                effective_current_elements=row['candidate_opening_current_geometry']['effective_current_elements'],
                strain_localization_width_nm=(result['span_5_95'][1] - result['span_5_95'][0]) * 1e6,
                positive_integral=total, negative_integral=result['negative_integral'],
                cells_carrying_90_percent=len(result['cells_carrying_90_percent']),
                whole_cell_inclusion_bracket_positive_strain_fraction_inside_candidate=[contained / total, intersects / total]))
        first, second = summaries
        changes = {key: abs(first[key] - second[key]) / abs(second[key])
                   for key in ['opening_nm', 'strain_localization_width_nm',
                               'positive_integral', 'negative_integral']}
        records.append(dict(reference_station=coarse['reference_station'],
                            coarse=first, fine=second,
                            relative_refinement_changes=changes))
    output = root / 'physical-water-normal8-16-localization-comparison-r1.json'
    assert not output.exists()
    result = dict(scope=__doc__, records=records, bindings=hashes,
                  driver_sha256=digest(__file__), measurement_inputs_verified=True,
                  physical_sides_accepted=False, phase_flow_verified=False,
                  propagation_verified=False, physical_viscosity_range_established=False)
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
