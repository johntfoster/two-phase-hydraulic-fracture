"""Compare qualified mesh endpoints with the matching published pressure stroke.

Interpolate only the digitized reference. Use accepted simulation endpoints
without field interpolation. Early stroke overlap establishes no late-time
agreement or convergence rate.
"""
from pathlib import Path
import argparse
import json
import numpy as np

from verify_kgd_bracket_prefix import checked, sha
from compare_completed_kgd_observables import differences


def main():
    E = Path('validation/evidence/reference-model')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparisons', nargs='+', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = E / (args.name + '.json')
    assert not output.exists()
    paths = [Path(__file__), Path('validation/reference_model/wilson_landis/compare_completed_kgd_observables.py')]
    records = []
    for name in args.comparisons:
        path = E / (name + '.json')
        comparison = checked(path)
        assert comparison['passed'] and comparison['same_loaded_library']
        assert comparison['all_inherited_normalized_time_schedules_match']
        paths.append(path)
        stage = []
        for row in comparison['records']:
            p = row['parameters']
            assert p['darcy_exponent'] == 8 and p['opening_scale'] == .01
            assert p['printed_trace'] and p['apparent_viscosity_geometry'] == 'source_Q1_vertex_reconstruction'
            reference = Path('references/data/wilson-landis-published-curves') / (
                'fig6-toughness-pressure-' + str(p['darcy_exponent']) + '.csv')
            data = np.genfromtxt(reference, delimiter=',', names=True)
            assert np.all(np.diff(data['volume']) > 0)
            paths.append(reference)
            result = differences([row['matched_volume']], [row['inlet_pressure_over_sigma0']],
                data['volume'], data['value'], data['half_stroke_width'])
            assert result['available'] and result['compared_saved_states'] == 1
            actual = result['actual'][0]
            center = result['source_center'][0]
            width = result['source_half_stroke'][0]
            delta = actual - center
            stage.append(dict(case=row['case'], normalized_volume=row['matched_volume'],
                spacing_over_ell0=p['spacing'], normalized_pressure=actual,
                published_stroke_midpoint=center, published_half_stroke_width=width,
                signed_relative_midpoint_difference=delta / center,
                inside_extracted_stroke=abs(delta) <= width,
                reference_only_interpolated=True, saved_fields_interpolated=False))
        assert stage[0]['published_stroke_midpoint'] == stage[1]['published_stroke_midpoint']
        records.append(dict(normalized_volume=comparison['matched_normalized_volume'],
            meshes=stage, refinement_moves_closer_to_midpoint=abs(stage[1]['signed_relative_midpoint_difference'])
                < abs(stage[0]['signed_relative_midpoint_difference'])))
    paths = list(dict.fromkeys(paths))
    output.write_text(json.dumps(dict(scope=__doc__, evaluation_completed=True,
        source_qualification_passed=True, records=records,
        all_endpoints_inside_extracted_stroke=all(r['inside_extracted_stroke'] for s in records for r in s['meshes']),
        refinement_improves_midpoint_difference_at_all_stages=all(s['refinement_moves_closer_to_midpoint'] for s in records),
        late_pressure_gap_cause_proven=False, mesh_convergence_rate_verified=False,
        full_KGD_agreement_verified=False,
        bindings={str(p): sha(p) for p in paths}), indent=2) + '\n')
    print(output)
    for stage in records:
        print(stage)


if __name__ == '__main__':
    main()
