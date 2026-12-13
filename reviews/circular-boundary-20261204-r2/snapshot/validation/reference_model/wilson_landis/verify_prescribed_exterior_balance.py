"""Moving EG energy ledger with nonzero time-dependent exterior fields.

Retain separate physical heating, signed numerical chemical work and measured
backward Euler material/exterior defects. The physical EOS chemical test is
not generally an EG polynomial; its projection error is reported explicitly.
"""
from pathlib import Path
import argparse
import csv
import numpy as np
from verify_exterior_loaded_reference import stiffness
import hashlib
import json
from verify_circular_moving_eg import audit as phase_audit


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(case, aggregate_name, name):
    E = Path('validation/evidence/reference-model'); out = E/(name+'.json'); assert not out.exists()
    aggregate_path = E/(aggregate_name+'.json'); aggregate = json.loads(aggregate_path.read_text())
    assert aggregate['passed'] and aggregate['case'] == case
    assert all(sha(p) == h for p, h in aggregate['bindings'].items())
    phase_name = name+'-phase'; phase_path = E/(phase_name+'.json')
    phase_audit(case, phase_name, require_negative_controls=True)
    phase = json.loads(phase_path.read_text()); assert phase['overall_audit_passed']
    assert all(sha(p) == h for p, h in phase['bindings'].items())
    run_path=E/(case+'.json');run=json.loads(run_path.read_text());coeff=run['parameters']['exterior_coefficients']
    D,L=stiffness(coeff['G'],coeff['K'],16.,4)
    csv_path=Path('build/reference-model/wilson-landis')/(case+'.csv')
    with csv_path.open() as f: rows=list(csv.DictReader(f))
    amplitudes=np.array([[float(r['modal_'+str(j)]) for j in range(9)] for r in rows])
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
        exterior_BE_defect = (a['homogeneous_exterior_field_power']-a['prescribed_far_motion_power']-exterior_energy_rate)
        dc=amplitudes[i]-amplitudes[i-1];quadratic_BE=.5*dc@(L*(D@dc))/dt
        power_scale=max(abs(a['homogeneous_exterior_field_power']),abs(a['prescribed_far_motion_power']),abs(a['prescribed_remote_total_stress_power']),1e-20)
        exterior_identity=abs(exterior_BE_defect-quadratic_BE)/power_scale
        assert quadratic_BE>=0 and exterior_identity<2e-8,(quadratic_BE,exterior_identity)
        applied_power = a['prescribed_exterior_applied_power']
        numerical = source['numerical_pressure_work']+source['entropy_diffusion_chemical_work']
        balance = (applied_power-reference_energy_rate-exterior_energy_rate-heat-source['Darcy_drag_heating']
                   -numerical-material_BE_defect-exterior_BE_defect)
        scale = max(heat+source['Darcy_drag_heating'], abs(source['intrinsic_solid_cross_work']), 1e-20)
        chemical_relative = abs(source['discrete_chemical_power_defect'])/scale
        assert abs(balance) < 2e-8 and chemical_relative < 2e-8, (source['time'], balance, chemical_relative)
        # The preliminary phase-only diagnostic lacks energetic solid power.
        # Its unclosed subtotal is excluded from this combined energy ledger.
        record = {k: v for k, v in source.items() if k != 'backward_Euler_energy_defect_not_closed'}
        omitted_far=abs(balance+a['prescribed_far_motion_power'])
        omitted_stress=abs(balance-a['prescribed_remote_total_stress_power'])
        assert omitted_far>2e-8 and omitted_stress>2e-8,(omitted_far,omitted_stress)
        record.update(prescribed_far_motion_power=a['prescribed_far_motion_power'],
            prescribed_remote_total_stress_power=a['prescribed_remote_total_stress_power'],
            quadratic_exterior_backward_Euler_defect=float(quadratic_BE),exterior_power_identity_relative_defect=exterior_identity,
            omitted_far_motion_energy_defect=omitted_far,omitted_remote_stress_energy_defect=omitted_stress,
            energetic_solid_power=solid_power, material_backward_Euler_defect=material_BE_defect,
            exterior_backward_Euler_defect=exterior_BE_defect, exterior_energy_rate=exterior_energy_rate,
            applied_mechanical_power=applied_power,combined_energy_balance_defect=balance,
            relative_physical_chemical_projection_defect=chemical_relative)
        records.append(record); scale_max = max(scale_max, abs(balance)); chemical_max = max(chemical_max, chemical_relative)
    source_paths = [Path(__file__), Path(__file__).with_name('verify_circular_moving_eg.py'), aggregate_path, phase_path,run_path,csv_path,Path(__file__).with_name('verify_exterior_loaded_reference.py')]
    result = dict(scope=__doc__,case=case,passed=True,records=records,
        maximum_combined_energy_balance_defect=scale_max,maximum_relative_chemical_projection_defect=chemical_max,
        phase_negative_controls=phase['negative_controls'],independent_entropy_sensor_maximum_scaled_error=phase['independent_entropy_sensor_maximum_scaled_error'],
        tolerances=dict(cell_and_CG_mass=3e-11,phase_weak_work_relative=2e-8,entropy_sensor=2e-7,
                        combined_energy_absolute=2e-8,physical_chemical_projection_relative=2e-8,exterior_power_identity_relative=2e-8),
        interpretation='Finite-step defects and signed numerical work remain separate from intrinsic/Darcy heating. Chemical projection gate applies to these short coupled states; it is not an exact EOS entropy identity for every EG state.',
        excluded_intermediate_field='The phase-only backward_Euler_energy_defect_not_closed subtotal omits energetic solid power and is not a material energy defect.',
        limitations=[f'{len(records)} accepted advances, fixed damage and four modes only.','Mesh/time/radius/mode convergence and source-specific exterior loading remain open.','Initial tension/compression switch uses a generalized derivative; classical FD switch agreement is not claimed.','No fracture-figure adoption or final scientific acceptance.'],
        bindings={str(p):sha(p) for p in source_paths})
    out.write_text(json.dumps(result,indent=2)+'\n'); print(out,scale_max,chemical_max)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('case'); p.add_argument('--aggregate', required=True); p.add_argument('--name', required=True)
    a = p.parse_args(); audit(a.case,a.aggregate,a.name)
