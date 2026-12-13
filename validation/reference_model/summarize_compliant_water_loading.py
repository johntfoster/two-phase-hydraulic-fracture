"""Collect qualified loading evidence without treating a diffuse band as a slit."""
from pathlib import Path
import hashlib
import json


def main():
    evidence = Path('validation/evidence/reference-model')
    case = 'pressure-work-compliant-skeleton-low-permeability-n24-t1-r1'
    files = []
    hashes = {}

    def digest(path):
        path = Path(path)
        if str(path) not in hashes:
            h = hashlib.sha256()
            with path.open('rb') as stream:
                for block in iter(lambda: stream.read(8*1024**2), b''):
                    h.update(block)
            hashes[str(path)] = h.hexdigest()
        return hashes[str(path)]

    def read(name):
        path = evidence/(name+'.json')
        value = json.loads(path.read_text())
        for source, expected in value.get('bindings', {}).items():
            assert digest(source) == expected, source
        files.append(path)
        return value

    run = read(case)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    assert len(run['history']) == 21 and float(run['history'][-1]['time']) == 1.
    gates = read(case+'-audits-r1-execution')
    assert gates['passed'] and not gates['physical_opening_resolution_verified']
    assert len(gates['stages']) == 8
    assert all(r['exit_code'] == 0 for r in gates['stages'] if r['label'] != 'mechanical')
    mass = read(case+'-mass-r1')
    mechanical = read(case+'-constrained-work-r1')
    chemical = read(case+'-fluid-work-r1')
    constraint = read(case+'-fluid-constraint-work-r1')
    assert all(j['passed'] for j in [mass, mechanical, chemical, constraint])
    tip = read(case+'-centerline-r1')
    advance = {str(row['threshold']): row['right_reference_advance_from_initial']
               for row in tip['records'][-1]['thresholds']}
    assert all(v == 0. for v in advance.values())
    stages = []
    for state in [5, 10, 20]:
        opening = read(case+'-state'+str(state)+'-deformed-normal-opening-r1')
        flow = read(case+'-state'+str(state)+'-deformed-normal-flow-sampling-r1')
        # The geometry readers deliberately make no full-physics claim.
        # Loading acceptance comes from the separate mass and work auditors.
        assert not opening['full_physics_acceptance_verified']
        assert not flow['full_physics_acceptance_verified']
        assert not opening['physical_sides_accepted']
        stations = []
        for row in opening['records']:
            station = row['reference_station']
            matched = [v for v in flow['records'] if v['reference_station'] == station]
            window = next(v for v in matched if v['interval_kind'] == 'sampling_window')
            candidate = next(v for v in matched if v['interval_kind'] == 'candidate_opening')
            a = window['phase_diagnostics'][0]
            b = candidate['phase_diagnostics'][0]
            assert a['phase'] == b['phase'] == 'w'
            assert not a['slit_assumptions_verified'] and not b['slit_assumptions_verified']
            geometry = row['candidate_opening_current_geometry']
            strain = row['excess_normal_strain_localization']
            fraction = (b['volume_flux_localization']['positive_integral'] /
                        a['volume_flux_localization']['positive_integral'])
            assert 0 <= fraction <= 1
            gradient_span = a['velocity_gradient_localization']['span_5_95']
            flux_span = a['volume_flux_localization']['span_5_95']
            # L*=1 mm, T*=1 s: convert all current lengths separately.
            stations.append(dict(
                distance_behind_own_tip_um=1000*row['own_tip_distance']['measured_current_distance'],
                candidate_opening_um=1000*geometry['opening'],
                side_fit_candidate_range_um=[1000*v for v in row['candidate_opening_range']],
                current_normal_spacing_um={k: 1000*geometry['current_spacing_'+k]
                                           for k in ['minimum', 'median', 'maximum']},
                effective_elements_across_candidate=geometry['effective_current_elements'],
                damage_band_width_um={str(v['damage_threshold']): None if v['current_width'] is None
                                      else 1000*v['current_width'] for v in row['damage_band_widths']},
                excess_normal_strain_90percent_span_um=1000*(strain['span_5_95'][1]-strain['span_5_95'][0]),
                excess_normal_strain_cells_carrying_90percent=len(strain['cells_carrying_90_percent']),
                relative_volume_flux_magnitude_90percent_span_um=1000*(flux_span[1]-flux_span[0]),
                intrinsic_velocity_normal_gradient_squared_90percent_span_um=1000*(gradient_span[1]-gradient_span[0]),
                fraction_of_window_relative_flux_magnitude_inside_candidate=fraction,
                fraction_of_window_relative_flux_magnitude_outside_candidate=1-fraction,
                window_relative_volume_flux_m2_per_s=1e-6*window['profile']['integrated']['relative_volume_flux'][0],
                candidate_relative_volume_flux_m2_per_s=1e-6*candidate['profile']['integrated']['relative_volume_flux'][0],
                physical_sides_accepted=False, fully_developed_slit_assumptions_verified=False))
        stages.append(dict(time_s=opening['records'][0]['time'], stations=stations))
    physical = Path('validation/reference_model/cases/physical-compliant-skeleton-water-low-permeability-r1.json')
    result = dict(
        passed=True, scope=__doc__, case=case,
        classification='Coupled closed-body water pressure-loading and ledger verification; no propagating crack.',
        all_eight_loading_checks_executed=True,
        loading_audit_execution=gates['stages'],
        actual_operator_mass_domain_and_constraint_accounted_work_checks_passed=True,
        raw_mechanical_diagnostic_exit_code=next(r['exit_code'] for r in gates['stages'] if r['label'] == 'mechanical'),
        raw_mechanical_diagnostic_disposition='Preserved. Acceptance uses the independently assembled active pressure-gradient and damage-normal-cone work, with the original work tolerance.',
        physical_data=json.loads(physical.read_text()),
        global_phase_mass_defects_nd=mass['global_phase_mass_defects'],
        maximum_element_phase_mass_rate_defects_nd=mass['maximum_element_phase_mass_rate_defects'],
        maximum_relative_mechanical_work_defect=max(r['relative_weak_work_defect'] for r in mechanical['records']),
        maximum_relative_chemical_mass_work_defect=max(r['relative_chemical_mass_residual'] for r in chemical['records']),
        maximum_relative_constraint_accounted_reconstruction_defect=max(r['relative_constraint_accounted_reconstruction_defect'] for r in constraint['records']),
        maximum_numerical_pressure_work_nd=mass['maximum_numerical_pressure_work'],
        final_reference_tip_advance_by_damage_threshold_nd=advance,
        current_normal_sections=stages,
        physical_sides_identified=False, propagation_verified=False,
        approximate_eight_elements_against_finer_verified=False,
        physical_viscosity_verified_opening_range_um=None,
        near_tip_physical_viscosity_resolution_limit_um=None,
        matrix_and_fracture_capillary_propagation_verified=False,
        slit_conductance_comparison_accepted=False,
        first_outstanding='Obtain coupled propagation with localized physical injection, then compare actual current-normal openings and each phase profile at approximately eight elements and finer; repeat with nonzero matrix/fracture capillarity.',
        bindings={str(p): digest(p) for p in [Path(__file__), physical, *files]})
    out = evidence/(case+'-loading-and-current-sections-summary-r1.json')
    assert not out.exists()
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out)


if __name__ == '__main__':
    main()
