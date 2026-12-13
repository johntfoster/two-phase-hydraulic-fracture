"""Compare source-minus-mean pressure at equal injected water volume.

Both pressures are independently reconstructed observables. Their difference
does not identify remote stress, crack-face pressure or a stress-intensity
factor, and supplies no fracture-onset or conductance acceptance criterion.
"""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    evidence = Path('validation/evidence/reference-model')
    source = evidence/'localwell-clamped-vs-moving-through0p1-r3.json'
    comparison = checked(source)
    assert comparison['comparison_completed'] and comparison['same_reference_water_volume_verified']
    rows = []
    for record in comparison['records']:
        rows.append(dict(boundary=record['boundary'], case=record['case'],
            time_s=record['time_s'], injected_reference_water_volume_m2=record['reference_water_volume_increase_m2'],
            source_weighted_pressure_Pa=record['source_weighted_pressure_Pa'],
            reference_volume_mean_pressure_Pa=record['mean_pressure_Pa'],
            source_minus_reference_volume_mean_pressure_Pa=record['source_weighted_pressure_Pa']-record['mean_pressure_Pa']))
    assert [row['boundary'] for row in rows] == ['Clamped', 'Moving wall']
    left, right = rows
    ratio = left['source_minus_reference_volume_mean_pressure_Pa']/right['source_minus_reference_volume_mean_pressure_Pa']
    result = dict(scope=__doc__, comparison_completed=True, records=rows,
        clamped_over_moving_source_pressure_ratio=comparison['source_pressure_ratio_clamped_over_moving'],
        clamped_over_moving_source_minus_mean_ratio=ratio,
        relative_source_minus_mean_difference_using_moving_reference=abs(ratio-1),
        reference_volume_mean_is_not_remote_total_stress=True,
        source_minus_mean_is_not_crack_driving_pressure=True,
        causal_explanation_of_arrest_verified=False,
        no_additional_coupled_simulation=True, physical_opening_resolution_verified=False,
        bindings={str(path): sha(path) for path in [Path(__file__), source]})
    output = evidence/'localwell-clamped-vs-moving-source-excess-r1.json'
    assert not output.exists()
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, ratio, flush=True)


if __name__ == '__main__':
    main()
