"""Summarize three audited timestep pairs and their qualified MPI bridges.

The observed slopes concern differences of time-integrated flux fields on
this short fixed-mesh window. They do not establish an asymptotic error bound,
endpoint-flux accuracy, later propagation accuracy or full KGD agreement.
"""
from pathlib import Path
import hashlib
import json
import math


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    evidence = Path('validation/evidence/reference-model')
    output = evidence/'KGD-onset-four-step-refinement-summary-r1.json'
    assert not output.exists()
    paths = [Path(__file__)]

    def checked(name):
        path = evidence/(name+'.json')
        record = json.loads(path.read_text())
        for source, digest in record['bindings'].items():
            assert sha(source) == digest, source
        paths.append(path)
        return record

    groups = [
        ('KGD-onset-closed-time-comparison-r1', 'KGD-onset-matched-interval-flux-r1',
         'KGD-onset-flux-time-error-localization-r1'),
        ('KGD-onset-mpi4-refined-time-comparison-r1', 'KGD-onset-mpi4-refined-matched-interval-flux-r1',
         'KGD-onset-refined-flux-time-error-localization-r1'),
        ('KGD-onset-serial-next-time-comparison-r1', 'KGD-onset-serial-next-matched-interval-flux-r1',
         'KGD-onset-serial-next-flux-localization-r1')]
    records = []
    for comparison_name, integral_name, localization_name in groups:
        comparison, integral, localization = map(checked, [comparison_name, integral_name, localization_name])
        assert comparison['comparison_end'] == .05002
        checks = comparison['working_target_checks']
        assert not comparison['passed'] and not checks['relative_volume_flux']
        assert all(value for key, value in checks.items() if key != 'relative_volume_flux')
        assert integral['diagnostic_completed'] and integral['original_endpoint_flux_gate_unchanged']
        assert localization['diagnostic_completed'] and localization['original_flux_gate_unchanged']
        assert [integral[k] for k in ['coarse_case', 'fine_case']] == [comparison[k] for k in ['coarse_case', 'fine_case']]
        fraction = sum(row['fraction_of_squared_flux_error']
            for row in localization['partition_by_final_maximum_vertex_damage']
            if row['maximum_vertex_damage_range'][0] >= .5)
        assert fraction > .998
        records.append(dict(comparison=str(evidence/(comparison_name+'.json')),
            comparison_steps=comparison['comparison_steps'], metrics=comparison['metrics'],
            scalars=comparison['scalars'], working_target_checks=checks,
            integrated_flux=integral['full_window_integrated_relative_volume_flux'],
            squared_flux_difference_fraction_in_damaged_cells=fraction,
            reference_core_cuts_are_not_physical_crack_surfaces=True))
    assert [r['comparison_steps'] for r in records] == [[.02, .01], [.01, .005], [.005, .0025]]
    bridges = []
    for step, name in [(.01, 'KGD-growing-serial-MPI4-parity-r1'),
                       (.005, 'KGD-onset-dt0p005-serial-MPI4-parity-r1')]:
        bridge = checked(name)
        assert bridge['passed'] and bridge['node_and_element_mapping_exact']
        assert not bridge['solution_values_interpolated'] and bridge['original_physical_audits_passed_on_both']
        primary = bridge['primary_relative_field_checks']
        assert all(row['passed'] for row in primary.values())
        bridges.append(dict(step=step, receipt=str(evidence/(name+'.json')), primary_relative_field_checks=primary))
    absolute = [r['integrated_flux']['absolute_reference_volume_L2_difference'] for r in records]
    assert all(value > 0 for value in absolute)
    slopes = [math.log(left/right)/math.log(2) for left, right in zip(absolute, absolute[1:])]
    result = dict(scope=__doc__, summary_completed=True, comparison_endpoint=.05002,
        normalized_timesteps=[.02, .01, .005, .0025], records=records,
        qualified_rank_bridges=bridges,
        integrated_flux_observed_successive_difference_slopes=slopes,
        slope_definition='log2 of successive absolute reference-volume L2 differences of the integrated flux field',
        integrated_flux_is_not_an_injected_volume_ledger_error=True,
        all_pairs_have_only_endpoint_flux_accuracy_target_failing=True,
        original_acceptance_gates_unchanged=True,
        endpoint_flux_accuracy_verified=False, later_growth_time_accuracy_verified=False,
        asymptotic_error_bound_established=False, full_KGD_agreement_verified=False,
        bindings={str(path):sha(path) for path in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output, slopes)


if __name__ == '__main__':
    main()
