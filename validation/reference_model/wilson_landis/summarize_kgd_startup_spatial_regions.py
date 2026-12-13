"""Partition the saved startup mesh discrepancy over nested reference cores.

The inputs compare the same two independently prepared finite-model histories
at the same saved times. This summary changes neither fields nor tolerances.
It is a regional diagnostic, not an asymptotic error estimate.
"""
from pathlib import Path
import argparse
import json
import math
from compare_joint_startup_scales import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    evidence = Path('validation/evidence/reference-model')
    output = evidence/(args.name+'.json')
    assert not output.exists()
    paths = [evidence/(s+'.json') for s in
        ['KGD-startup-h0p5-vs0p2-common-core40-r1',
         'KGD-prescribed-seed-startup-h0p5-vs0p2-core-r2']]
    inner, whole = [checked(p) for p in paths]
    for key in ['coarse_case', 'fine_case', 'spacings', 'matched_physical_parameters']:
        # The new reader records core widths separately from matched physics.
        if key == 'matched_physical_parameters':
            assert set(inner[key]) == set(whole[key]) - {'core_half_width'}
        else:
            assert inner[key] == whole[key]
    assert inner['integration_domain']['reference_x'] == [0, 40.]
    assert whole['integration_domain']['reference_x'] == [0, 120.]
    assert inner['integration_domain']['reference_y'] == whole['integration_domain']['reference_y']
    assert len(inner['records']) == len(whole['records'])
    records = []
    for left, right in zip(inner['records'], whole['records']):
        for key in ['indices', 'actual_normalized_times', 'requested_normalized_time']:
            assert left[key] == right[key]
        metrics = {}
        for key, l in left['metrics'].items():
            r = right['metrics'][key]
            error_l = l['absolute_reference_core_L2_difference']**2
            error_r = r['absolute_reference_core_L2_difference']**2
            assert error_l <= error_r*(1+1e-12)
            metrics[key] = dict(
                inner_relative_L2_difference=l['relative_L2_difference'],
                full_core_relative_L2_difference=r['relative_L2_difference'],
                squared_error_fraction_in_inner_region=None if error_r == 0 else error_l/error_r,
                outer_absolute_L2_difference=math.sqrt(max(0., error_r-error_l)),
                outer_difference_obtained_by_nested_integral_subtraction=True)
        records.append(dict(normalized_time=left['requested_normalized_time'], metrics=metrics))
    result = dict(scope=__doc__, diagnostic_completed=True,
        cases=[inner['coarse_case'], inner['fine_case']], spacings=inner['spacings'],
        inner_region=inner['integration_domain'], full_core=whole['integration_domain'],
        records=records, preserved_own_preparation_and_all_six_audit_gates=True,
        fields_or_times_interpolated=False, asymptotic_rate_established=False,
        smaller_core_mesh_solved=False, outer_mesh_accuracy_verified=False,
        physical_opening_resolution_verified=False,
        bindings={str(p): sha(p) for p in [Path(__file__), *paths,
            Path(__file__).with_name('compare_joint_startup_scales.py')]})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, flush=True)


if __name__ == '__main__':
    main()
