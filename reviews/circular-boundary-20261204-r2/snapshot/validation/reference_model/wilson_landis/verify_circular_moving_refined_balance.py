"""Refined moving EG balance with an explicit independently bound omission witness.

Retain separate physical heating, signed numerical chemical work and measured
backward Euler material/exterior defects. The physical EOS chemical test is
not generally an EG polynomial; its projection error is reported explicitly.
"""
from pathlib import Path
import argparse
import hashlib
import json
from verify_circular_moving_eg import audit as phase_audit


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(case, aggregate_name, name, control_name):
    E = Path('validation/evidence/reference-model'); out = E/(name+'.json'); assert not out.exists()
    aggregate_path = E/(aggregate_name+'.json'); aggregate = json.loads(aggregate_path.read_text())
    assert aggregate['passed'] and aggregate['case'] == case
    assert all(sha(p) == h for p, h in aggregate['bindings'].items())
    control_path = E/(control_name+'.json'); control = json.loads(control_path.read_text())
    assert control['overall_audit_passed'] and control['negative_controls_required']
    assert all(sha(p) == h for p, h in control['bindings'].items())
    witness = control['negative_controls']
    assert witness['current_instead_of_frozen_viscosity_cell_residual'] > 3e-11
    assert witness['omitted_continuous_adjoint_residual'] > 3e-11
    assert witness['omitted_pressure_fraction_face_relative_work_defect'] > 2e-8
    assert witness['omitted_boundary_pressure_lift_relative_work_defect'] > 2e-8
    phase_name = name+'-phase'; phase_path = E/(phase_name+'.json')
    phase_audit(case, phase_name, require_negative_controls=False)
    phase = json.loads(phase_path.read_text()); assert phase['overall_audit_passed']
    assert all(sha(p) == h for p, h in phase['bindings'].items())
    records = []; scale_max = chemical_max = 0.
    assert len(aggregate['records']) == len(phase['records'])+1
    for i, source in enumerate(phase['records'], 1):
        a, old = aggregate['records'][i], aggregate['records'][i-1]
        assert abs(source['time']-a['time']) < 1e-12
        dt = a['time']-old['time']; heat = sum(p['heating'] for p in source['phases'].values())
        solid_power = a['solid_energetic_power']; reference_energy_rate = source['energy_rate']
        assert abs(reference_energy_rate-(a['energy']-old['energy'])/dt) < 2e-9
        exterior_energy_rate = (a['exterior_energy']-old['exterior_energy'])/dt
        material_BE_defect = solid_power+source['endpoint_mass_chemical_power']-reference_energy_rate
        exterior_BE_defect = a['exterior_power']-exterior_energy_rate
        applied_power = -a['applied_load_residual_power']
        numerical = source['numerical_pressure_work']+source['entropy_diffusion_chemical_work']
        balance = (applied_power-reference_energy_rate-exterior_energy_rate-heat-source['Darcy_drag_heating']
                   -numerical-material_BE_defect-exterior_BE_defect)
        scale = max(heat+source['Darcy_drag_heating'], abs(source['intrinsic_solid_cross_work']), 1e-20)
        chemical_relative = abs(source['discrete_chemical_power_defect'])/scale
        assert abs(balance) < 2e-8 and chemical_relative < 2e-8, (source['time'], balance, chemical_relative)
        # The preliminary phase-only diagnostic lacks energetic solid power.
        # Its unclosed subtotal is excluded from this combined energy ledger.
        record = {k: v for k, v in source.items() if k != 'backward_Euler_energy_defect_not_closed'}
        record.update(energetic_solid_power=solid_power, material_backward_Euler_defect=material_BE_defect,
            exterior_backward_Euler_defect=exterior_BE_defect, exterior_energy_rate=exterior_energy_rate,
            applied_mechanical_power=applied_power,combined_energy_balance_defect=balance,
            relative_physical_chemical_projection_defect=chemical_relative)
        records.append(record); scale_max = max(scale_max, abs(balance)); chemical_max = max(chemical_max, chemical_relative)
    source_paths = [Path(__file__), Path(__file__).with_name('verify_circular_moving_eg.py'), aggregate_path, phase_path, control_path]
    result = dict(scope=__doc__,case=case,passed=True,records=records,
        maximum_combined_energy_balance_defect=scale_max,maximum_relative_chemical_projection_defect=chemical_max,
        paired_negative_control_reference=str(control_path),paired_negative_control_witness=witness,
        refined_case_negative_controls_reported_without_requiring_resolution_independent_signal=True,
        phase_negative_controls=phase['negative_controls'],independent_entropy_sensor_maximum_scaled_error=phase['independent_entropy_sensor_maximum_scaled_error'],
        tolerances=dict(cell_and_CG_mass=3e-11,phase_weak_work_relative=2e-8,entropy_sensor=2e-7,
                        combined_energy_absolute=2e-8,physical_chemical_projection_relative=2e-8),
        interpretation='Finite-step defects and signed numerical work remain separate from intrinsic/Darcy heating. Chemical projection gate applies to these short coupled states; it is not an exact EOS entropy identity for every EG state.',
        excluded_intermediate_field='The phase-only backward_Euler_energy_defect_not_closed subtotal omits energetic solid power and is not a material energy defect.',
        limitations=['Two accepted advances, fixed damage and four modes only.','Mesh/time/radius/mode convergence and source-specific exterior loading remain open.','Initial tension/compression switch uses a generalized derivative; classical FD switch agreement is not claimed.','No fracture-figure adoption or final scientific acceptance.'],
        bindings={str(p):sha(p) for p in source_paths})
    out.write_text(json.dumps(result,indent=2)+'\n'); print(out,scale_max,chemical_max)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('case'); p.add_argument('--aggregate', required=True); p.add_argument('--name', required=True); p.add_argument('--control-reference', required=True)
    a = p.parse_args(); audit(a.case,a.aggregate,a.name,a.control_reference)
