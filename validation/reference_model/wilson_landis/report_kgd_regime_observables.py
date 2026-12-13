"""Report audited KGD observables against the selected published fluid regime.

Keep the published stroke footprint, computed damage contours and offset
displacement profiles distinct. This report supplies no uniform-pressure
analytical reference for viscosity-dominated growth and no physical surface
opening comparison. Convergence remains a separate requirement.
"""
from pathlib import Path
import argparse
import json
import math
import numpy as np
from circular_kgd_fields import Fields
from compare_completed_kgd_observables import checked, differences, sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--audit-summary', required=True)
    p.add_argument('--profiles', required=True)
    p.add_argument('--name', required=True)
    a = p.parse_args()
    E = Path('validation/evidence/reference-model')
    out = E/(a.name+'.json')
    assert not out.exists()
    audit_path = E/(a.audit_summary+'.json')
    audit = checked(audit_path)
    assert audit['passed']
    assert audit.get('original_physical_gates_unchanged') or (
        audit.get('damage_constraint_work_accounted') and audit.get('physical_tolerances_unchanged'))
    rows = {r['label']:r for r in audit['stages']}
    assert set(rows) == {'common-damage','damage-history','mass','admissibility','work','matrix-storage'}
    paths = [Path(__file__), audit_path]
    for key, row in rows.items():
        gate = checked(row['receipt'])
        assert row['exit_code'] == 0 and gate['passed'] and gate['case'] == audit['case']
        if key == 'common-damage':
            assert gate['gates']['common_scaled_inactive_damage_l2'] == 1e-12
        if key == 'damage-history':
            assert gate['all_noninitial_saved_states_selected'] and gate['all_requested_states_audited']
        if key == 'mass':
            assert gate['scalar_precision_qualification']['passed'] and gate['original_mass_audit_bytecode_unchanged']
        if key == 'admissibility':
            assert gate['raw_fields_used_without_clipping']
        if key == 'work':
            assert gate['relative_work_gate'] == 2e-6
        paths.append(Path(row['receipt']))
    f = Fields(audit['case'])
    run = checked(f.receipt_path)
    assert run['exit_code'] == 0 and run['all_ranks_library_verified']
    q = f.p
    assert q['regime'] in ['toughness','viscosity'] and q['beta_s'] == 0
    assert math.isclose(q['viscosity_rate_group']/q['opening_scale']**3,
        {'toughness':8e-16,'viscosity':8e-9}[q['regime']], rel_tol=1e-12)
    profile_path = E/(a.profiles+'.json')
    profile = checked(profile_path)
    assert profile['case'] == audit['case'] and profile['bindings'][str(f.exodus)] == sha(f.exodus)
    volume = f.times*q['Q_full_per_unit_height']/(q['opening_scale']*q['ell0']**2)
    pressure = (f.global_values['pressure_continuous']+f.global_values['pressure_enrichment'])/q['sigma0']
    sources = {}
    for quantity in ['pressure','length','opening']:
        path = Path('references/data/wilson-landis-published-curves')/(
            'fig6-'+q['regime']+'-'+quantity+'-'+str(q['darcy_exponent'])+'.csv')
        assert path.exists(), 'Require the selected regime and Darcy exponent.'
        data = np.genfromtxt(path, delimiter=',', names=True)
        assert np.isfinite(data['volume']).all() and np.isfinite(data['value']).all()
        assert np.all(np.diff(data['volume']) > 0) and np.all(data['half_stroke_width'] >= 0)
        sources[quantity] = data
        paths.append(path)
    data = sources['pressure']
    pressure_difference = differences(volume, pressure, data['volume'], data['value'], data['half_stroke_width'])
    lengths = {}
    data = sources['length']
    for threshold, values in profile['reference_coordinate_tip_threshold_histories'].items():
        assert len(values) == len(f.times)
        actual = np.asarray([np.nan if v is None else v/q['ell0'] for v in values])
        lengths[threshold] = differences(volume, actual, data['volume'], data['value'], data['half_stroke_width'])
    paths += [f.receipt_path, f.exodus, profile_path,
        Path(__file__).with_name('compare_completed_kgd_observables.py'),
        Path(__file__).with_name('circular_kgd_fields.py')]
    result = dict(scope=__doc__, report_completed=True, case=audit['case'], parameters=q,
        comparison_injected_volume=volume.tolist(), inlet_pressure_over_sigma0=pressure.tolist(),
        source_pressure=pressure_difference, source_half_length_by_damage_threshold=lengths,
        source_opening_curve=dict(volume=sources['opening']['volume'].tolist(),
            center=sources['opening']['value'].tolist(), half_stroke=sources['opening']['half_stroke_width'].tolist()),
        source_stroke_interpretation='Printed stroke footprint, not confidence limits or resolved point data near startup.',
        damage_tip_interpretation='Seed-connected damage threshold crossing, not an independently identified physical crack surface.',
        source_opening_comparison=dict(available=False,
            reason='Offset displacement profiles do not identify the physical crack surfaces.'),
        all_target_profiles_available=profile['all_target_lengths_available'],
        complete_published_pressure_volume_range_covered=bool(volume[-1] >= sources['pressure']['volume'][-1]),
        analytical_uniform_pressure_reference_applied=False, all_six_physical_checks_passed=True,
        finite_strain_mesh_time_and_boundary_convergence_verified=False,
        KGD_agreement_verified=False, physical_opening_resolution_verified=False,
        bindings={str(path):sha(path) for path in paths})
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(out, flush=True)


if __name__ == '__main__':
    main()
