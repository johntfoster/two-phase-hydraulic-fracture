"""Bind the completed physical-water ledgers and current-section diagnostics.

Separate fitted opening candidates, current normal chords and localization.
Neither a successful loading solve nor these coarse sections establish a
resolved propagating crack or an applicable slit-conductance comparison.
"""
from pathlib import Path
import hashlib
import json


def main():
    E = Path('validation/evidence/reference-model')
    case = 'pressure-work-stiff-water-low-permeability-n24-t2-r1'
    output = E/(case+'-loading-and-current-sections-summary-r1.json')
    assert not output.exists()
    paths = [Path(__file__)]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

    def read(stem):
        p = E/(stem+'.json')
        r = json.loads(p.read_text())
        for q, h in r.get('bindings', {}).items():
            assert sha(q) == h, q
        paths.append(p)
        return r

    source = read(case)
    assert source['exit_code'] == 0 and source['all_ranks_library_verified'] and source['library_unchanged']
    assert source['parameters']['grain_compliance_choice'] == 'physical'
    units = source['parameters']['unit_scales_SI']
    assert units['length'] == .001 and units['time'] == .01
    gates = read(case+'-audits-r1-execution')
    assert gates['passed'] and len(gates['stages']) == 8
    for row in gates['stages']:
        assert row['exit_code'] == 0
        r = read(Path(row['receipt']).stem)
        assert r.get('passed', r.get('normal_cone_ledger_passed', False))
    mass = read(case+'-mass-r1')
    mechanical = read(case+'-constrained-work-r1')
    chemical = read(case+'-fluid-work-r1')
    cone = read(case+'-fluid-constraint-work-r1')
    sections = read(case+'-current-sections-r1-execution')
    assert sections['passed'] and len(sections['sampled_states']) == 3
    tip = read(case+'-centerline-r1')
    stages = []
    for state in sections['sampled_states']:
        k = state['state']
        summary = read(case+'-state'+str(k)+'-current-section-SI-summary-r1')
        assert summary['passed'] and not summary['physical_sides_accepted']
        assert summary['physical_opening_range_verified'] is None
        records = summary['records']
        assert all(abs(r['time_s']-state['physical_time_s']) < 1e-14 for r in records)
        available = [r for r in records if r['available']]
        metric = lambda f: None if not available else [min(f(r) for r in available), max(f(r) for r in available)]
        stages.append(dict(physical_time_s=state['physical_time_s'], state=k,
            measured_sections=len(records), available_candidate_sections=len(available),
            unavailable_sections=[r for r in records if not r['available']],
            candidate_opening_range_um=metric(lambda r: 1e6*r['candidate_opening_m']),
            median_current_normal_chord_range_um=metric(lambda r: 1e6*r['full_current_normal_spacing_m']['median']),
            effective_elements_across_candidate_range=metric(lambda r: r['effective_current_elements']),
            outside_relative_flux_magnitude_fraction_range=metric(
                lambda r: r['phase_diagnostics'][0]['fraction_of_window_relative_flux_magnitude_outside_candidate']),
            sections_SI=records))
    result = dict(passed=True, scope=__doc__, case=case,
        classification='Accepted closed-body physical-water loading; unresolved damage-contour movement and current-opening candidates.',
        final_physical_time_s=source['parameters']['end']*units['time'],
        all_eight_original_loading_gates_passed=True,
        global_phase_mass_defects_nd=mass['global_phase_mass_defects'],
        maximum_relative_mechanical_work_defect=max(r['relative_weak_work_defect'] for r in mechanical['records']),
        maximum_relative_chemical_mass_work_defect=max(r['relative_chemical_mass_residual'] for r in chemical['records']),
        maximum_relative_constraint_reconstruction_defect=max(r['relative_constraint_accounted_reconstruction_defect'] for r in cone['records']),
        physical_beta_s_per_Pa=source['parameters']['physical_beta_s_per_Pa'],
        source_physical_viscosities_Pa_s={v: source['parameters']['material'][v+'_viscosity']*units['pressure']*units['time'] for v in ['gas', 'water']},
        stages=stages,
        endpoint_tip_diagnostics=[dict(threshold=r['threshold'],
            reference_advance_um=1e6*units['length']*r['right_reference_advance_from_initial'],
            advance_over_local_cell=r['right_reference_advance_over_local_cell']) for r in tip['records'][-1]['thresholds']],
        physical_sides_accepted=False, resolved_propagation_verified=False,
        approximately_eight_against_finer_verified=False,
        physical_viscosity_verified_opening_range_um=None,
        near_tip_resolution_limit_um=None, slit_conductance_comparison_accepted=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(output)
    for row in stages:
        print({k:v for k,v in row.items() if k not in ['sections_SI', 'unavailable_sections']})


if __name__ == '__main__':
    main()
