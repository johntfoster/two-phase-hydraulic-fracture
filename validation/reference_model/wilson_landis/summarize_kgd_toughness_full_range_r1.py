"""Summarize a fully audited toughness history spanning the published range.

Range coverage and numerical agreement are separate conclusions. Preserve the
original target selection, extracted source-stroke uncertainty and all gates.
"""
from pathlib import Path
import argparse
import json

from verify_kgd_bracket_prefix import checked, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', required=True)
    parser.add_argument('--previous', required=True)
    parser.add_argument('--owner', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    folder = Path('validation/evidence/reference-model')
    output = folder / (args.name + '.json')
    assert not output.exists()
    paths = [Path(__file__)]

    def read(name):
        path = folder / (name + '.json')
        record = checked(path)
        paths.append(path)
        return record

    owner = read(args.owner)
    assert owner['passed'] and not owner.get('error')
    run = read(args.case)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert run['resource_guard'] is None
    parameters = run['parameters']
    assert parameters['beta_s'] == 0 and parameters['regime'] == 'toughness'
    assert parameters['printed_trace']
    assert parameters['apparent_viscosity_geometry'] == 'source_Q1_vertex_reconstruction'
    audits = read(args.case + '-constraint-audits-r3-execution')
    assert audits['passed'] and audits['physical_tolerances_unchanged']
    assert len(audits['stages']) == 6
    native = read(args.case + '-end-native-readback-r1')
    assert native['exact_native_replay_verified']
    profiles = read(args.case + '-qualified-profiles-r1')
    previous = read(args.previous + '-qualified-profiles-r1')
    observations = read(args.case + '-qualified-observables-r1')
    figure = read(args.case + '-qualified-labeled-progress-r1')
    assert observations['complete_published_pressure_volume_range_covered']
    assert profiles['all_target_lengths_available']
    assert profiles['target_profiles'] == previous['target_profiles']
    assert observations['case'] == profiles['case'] == args.case
    pressure = observations['source_pressure']
    assert pressure['available']
    index = -1
    value = pressure['actual'][index]
    center = pressure['source_center'][index]
    half_width = pressure['source_half_stroke'][index]
    delta = pressure['signed_differences'][index]
    assert center != 0
    record = dict(scope=__doc__, evidence_completed=True, case=args.case,
        qualified_saved_states=len(run['history']),
        normalized_volume_endpoint=observations['comparison_injected_volume'][-1],
        normalized_inlet_pressure_endpoint=observations['inlet_pressure_over_sigma0'][-1],
        complete_published_pressure_volume_range_covered=True,
        last_saved_state_within_extracted_source_range=dict(
            normalized_volume=pressure['abscissa'][index],
            normalized_inlet_pressure=value, published_stroke_midpoint=center,
            published_stroke_half_width=half_width,
            relative_pressure_midpoint_difference=delta / center,
            outside_extracted_stroke=abs(delta) > half_width),
        all_three_target_records_unchanged_from=args.previous,
        zero_damaged_grain_compliance=True,
        published_apparent_viscosity_correction_retained=True,
        original_six_physical_audits_and_fresh_native_readback_passed=True,
        source_comparison_uses_accepted_states_without_field_interpolation=True,
        rendered_diagnostic_inspected=False,
        canonical_manuscript_replaced=False,
        full_KGD_agreement_verified=False,
        mesh_or_time_convergence_verified=False,
        late_pressure_gap_explained=False,
        physical_opening_gate9_qualified=False,
        bindings={str(path): sha(path) for path in paths})
    output.write_text(json.dumps(record, indent=2) + '\n')
    print(output)
    print(json.dumps(record['last_saved_state_within_extracted_source_range']))


if __name__ == '__main__':
    main()
