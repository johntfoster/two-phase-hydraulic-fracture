"""Bind the audited moving-water segments through 1 s without inventing a run.

Retain original execution statuses and each transfer gate. Measure tip motion
against the original initial state and actual reference element width. This
composed history is not evidence of resolved fracture propagation or opening.
"""
from pathlib import Path
import json
import sys

import numpy as np
from netCDF4 import Dataset

sys.path.insert(0, str(Path(__file__).resolve().parent/'wilson_landis'))
from verify_kgd_bracket_prefix import checked, sha


def main():
    evidence = Path('validation/evidence/reference-model')
    prefix = 'localwell-n48-moving-boundary-water-through0p3-r1'
    overlap = 'localwell-n48-moving-native-overlap0p25-0p30-r1'
    continuation = 'localwell-n48-moving-water-native-to1-r1'
    paths = [Path(__file__)]
    reports = {}
    for case, suffix in [(prefix, '-audits-r1'), (overlap, '-native-qualified-r1'),
                         (continuation, '-native-qualified-r1')]:
        path = evidence/(case+suffix+'.json')
        reports[case] = checked(path)
        assert reports[case]['passed']
        paths.append(path)
    old_field_path = evidence/(overlap+'-field-gate-r1.json')
    new_field_path = evidence/(continuation+'-initial-field-gate-r1.json')
    old_field, new_field = checked(old_field_path), checked(new_field_path)
    assert old_field['passed'] and old_field['absolute_gate'] == 5e-11
    assert new_field['passed'] and new_field['maximum_absolute_field_difference'] == 0
    paths += [old_field_path, new_field_path]
    times, runs = {}, {}
    reference = None
    for case in [prefix, overlap, continuation]:
        path = evidence/(case+'.json')
        run = checked(path)
        runs[case] = run
        field = Path('build/reference-model')/(case+'.e')
        with Dataset(field) as data:
            times[case] = np.asarray(data['time_whole'][:])
            geometry = {name: np.asarray(data[name][:]) for name in ['coordx', 'coordy', 'connect1']}
            if reference is None:
                reference = geometry
            else:
                for name in reference:
                    np.testing.assert_array_equal(reference[name], geometry[name])
        paths += [path, field]
    assert runs[prefix]['exit_code'] is None and runs[prefix]['source_application_exit_code'] == 124
    assert runs[overlap]['exit_code'] == runs[continuation]['exit_code'] == 0
    assert runs[prefix]['parameters']['material'] == runs[continuation]['parameters']['material']
    assert runs[prefix]['library_sha256'] == runs[overlap]['library_sha256'] == runs[continuation]['library_sha256']
    assert len(times[prefix]) == 7 and len(times[overlap]) == 2 and len(times[continuation]) == 15
    np.testing.assert_allclose(times[prefix][-2:], times[overlap], rtol=0, atol=1e-14)
    assert times[overlap][-1] == times[continuation][0] == .3
    covered = np.r_[times[prefix][:-1], times[overlap][-1:], times[continuation][1:]]
    np.testing.assert_allclose(covered, np.arange(21)*.05, rtol=0, atol=1e-14)
    tips = []
    for case in [prefix, continuation]:
        path = evidence/(case+'-tips-r1.json')
        tips.append(checked(path))
        paths.append(path)
    initial = next(row for row in tips[0]['history'][0]['thresholds'] if row['threshold'] == .5)
    final = next(row for row in tips[1]['history'][-1]['thresholds'] if row['threshold'] == .5)
    units = runs[continuation]['parameters']['unit_scales_SI']
    length = units['length']
    growth = np.array([initial['reference_interval'][0]-final['reference_interval'][0],
                       final['reference_interval'][1]-initial['reference_interval'][1]])*length
    points = np.column_stack([reference['coordx'], reference['coordy']])
    vertices = points[reference['connect1'][:, :4]-1]
    lower, upper = vertices.min(axis=1), vertices.max(axis=1)
    tip = final['reference_interval'][1]
    cells = (lower[:, 0] <= tip) & (upper[:, 0] >= tip) & (lower[:, 1] <= 3.) & (upper[:, 1] >= 3.)
    widths = (upper[cells, 0]-lower[cells, 0])*length
    assert len(widths) and np.max(widths)-np.min(widths) < 1e-14
    physical_reports = []
    for suffix in ['-domain-r1', '-mass-r1', '-damage-ledger-r1', '-mechanical-r1',
                   '-fluid-work-r1', '-fluid-constraint-work-r1']:
        path = evidence/(continuation+suffix+'.json')
        report = checked(path)
        assert report.get('passed') or report.get('normal_cone_ledger_passed')
        if suffix in ['-damage-ledger-r1', '-mechanical-r1', '-fluid-work-r1', '-fluid-constraint-work-r1']:
            assert len(report['records']) == 14
        paths.append(path)
        physical_reports.append(str(path))
    output = evidence/'localwell-moving-water-through1s-qualified-chain-r1.json'
    assert not output.exists()
    result = dict(scope=__doc__, passed=True, segments=[
        dict(case=prefix, interval=[0., .3], execution_status=None, source_exit_code=124),
        dict(case=overlap, interval=[.25, .3], execution_status=0),
        dict(case=continuation, interval=[.3, 1.], execution_status=0)],
        covered_unique_saved_stages=21, covered_time_interval=[0., 1.],
        segment_physical_ledgers_passed=True, continuation_physical_reports=physical_reports,
        first_transfer_maximum_field_difference=old_field['maximum_absolute_field_difference'],
        final_transfer_maximum_field_difference=0., transfer_absolute_gate=5e-11,
        original_timed_out_execution_reclassified=False, artificial_concatenated_execution_receipt_created=False,
        original_requested_application_completed=False,
        reference_tip_growth_m=growth.tolist(), reference_along_crack_cell_width_m=float(widths[0]),
        reference_tip_growth_over_cell_width=(growth/widths[0]).tolist(),
        current_tip_separation_increase_m=(final['current_tip_separation']-initial['current_tip_separation'])*length,
        current_tip_motion_includes_material_advection=True,
        resolved_propagation_verified=False, physical_opening_range_verified=False,
        item9_complete=False, bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, 'reference tip growth m', growth.tolist(), flush=True)


if __name__ == '__main__':
    main()
