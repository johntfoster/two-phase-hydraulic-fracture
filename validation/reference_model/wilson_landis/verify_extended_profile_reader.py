"""Check full-range profile-reader compatibility on unchanged qualified fields."""
from pathlib import Path
import hashlib
import json


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    evidence = Path('validation/evidence/reference-model')
    old_path = evidence/'KGD-constraint-profile-range-mpi4-t0p51002-r2-constraint-qualified-profiles-r1.json'
    new_path = evidence/'KGD-extended-lookup-qualified-profile-control-r1.json'
    control_path = evidence/'quad9-extended-reference-lookup-controls-r1.json'
    rows = []
    for path in [old_path, new_path, control_path]:
        row = json.loads(path.read_text())
        for source, digest in row['bindings'].items():
            assert sha(source) == digest, source
        rows.append(row)
    old, new, control = rows
    assert control['passed'] and old['case'] == new['case']
    keys = ['qualified_by', 'reference_coordinate_tip_threshold_histories', 'actual_core_x_edges',
        'actual_core_y_edges', 'target_profiles', 'all_target_lengths_available',
        'full_source_x_extent_covered', 'lookup_vs_Q2_node_maximum_error',
        'lookup_Q2_node_checks', 'endpoint_diagnostic']
    for key in keys:
        assert old[key] == new[key], key
    assert new['full_source_x_extent_covered']
    assert all(row['queries_outside_Cartesian_core'] > 0 for row in control['generated_geometry_controls'])
    output = evidence/'extended-profile-reader-compatibility-r1.json'
    assert not output.exists()
    result = dict(scope=__doc__, passed=True, source_case=old['case'],
        exact_equal_profile_sections=keys, complete_x_extent=[0., 100.],
        generated_short_core_geometry_tests_passed=True,
        generic_lookup_saved_displacement_normalized_difference=control['source_displacement_trace_normalized_maximum_difference'],
        original_profile_records_unchanged=True, original_figure_artifacts_rebuilt=False,
        candidate_hydraulic_accuracy_verified=False,
        bindings={str(path):sha(path) for path in [Path(__file__), old_path, new_path, control_path]})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)


if __name__ == '__main__':
    main()
