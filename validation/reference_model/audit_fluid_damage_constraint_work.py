"""Retain finite-step damage-constraint work in the fluid-energy ledger.

Trace ct-irreversibility, ct-damage-weak and ct-total-energy-integral.
The endpoint cone work is an algorithmic remainder, separate from heat.
This postprocessor requires independently accepted nodal and mechanical work.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math


def account(record, constraint_work):
    assert math.isfinite(constraint_work)
    corrected_mechanical = record['mechanical_weak_residual']+constraint_work
    reconstructed = (record['combined_temporal_chain_remainder']
        +record['chemical_EG_projection_work']+record['pressure_transport_discrepancy']
        +corrected_mechanical+record['chemical_mass_weak_residual']
        -record['source_projection_work'])
    accounted_balance = record['energy_balance_before_remainders']+constraint_work
    return dict(record, damage_constraint_endpoint_work=constraint_work,
        mechanical_residual_with_constraint=corrected_mechanical,
        energy_balance_with_endpoint_constraint_work=accounted_balance,
        reconstructed_balance_with_endpoint_constraint_work=reconstructed,
        constraint_accounted_reconstruction_defect=accounted_balance-reconstructed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--fluid', required=True)
    parser.add_argument('--mechanical', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json'); assert not output.exists()
    paths = [E/(n+'.json') for n in [args.case, args.fluid, args.mechanical]]
    run, fluid, mechanical = [json.loads(p.read_text()) for p in paths]
    sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for result in [run, fluid, mechanical]:
        for p, digest in result['bindings'].items(): assert sha(p) == digest, p
    assert fluid['case'] == mechanical['case'] == args.case
    assert fluid['passed'] and mechanical['passed']
    assert mechanical['damage_normal_cone_work_accounted']
    assert mechanical['constraint_work_is_not_physical_heating']
    assert fluid['relative_chemical_mass_gate'] == mechanical['relative_work_gate'] == 2e-6
    assert len(fluid['records']) == len(mechanical['records']) > 0
    records = []
    for original, work in zip(fluid['records'], mechanical['records']):
        assert original['time'] == work['time']
        assert work['damage_constraint_ledger']['passed']
        constraint = work['damage_normal_cone_work']
        result = account(original, constraint)
        scale = max(abs(original['energy_rate']), abs(original['physical_dissipation']),
                    abs(original['chemical_source_power']),
                    abs(original['mechanical_weak_residual']), abs(constraint), 1e-20)
        # Compare with the independently assembled constrained mechanical row.
        row_error = abs(result['mechanical_residual_with_constraint']-work['absolute_weak_work_defect'])
        reconstruction_error = abs(result['constraint_accounted_reconstruction_defect'])
        result.update(relative_constraint_accounted_reconstruction_defect=reconstruction_error/scale,
                      relative_independent_mechanical_row_difference=row_error/scale,
                      passed=bool(original['passed'] and work['passed']
                                  and reconstruction_error/scale < 1e-11 and row_error/scale < 1e-11))
        assert result['physical_dissipation'] == original['physical_dissipation']
        records.append(result)
    paths += [Path(__file__), Path(__file__).with_name('damage_bound_ledger.py')]
    receipt = dict(scope=__doc__, case=args.case, passed=all(r['passed'] for r in records),
        records=records, constraint_work_is_not_physical_heating=True,
        original_chemical_mass_gate=2e-6, original_mechanical_work_gate=2e-6,
        reconstruction_comparison_gate=1e-11,
        nonzero_constraint_intervals=sum(r['damage_constraint_endpoint_work'] != 0 for r in records),
        newly_upper_damage_nodes=sum(r['damage_constraint_ledger']['newly_upper_unique_nodes']
                                    for r in mechanical['records']),
        time_step_convergence_verified=False, physical_opening_resolution_verified=False,
        bindings={str(p):sha(p) for p in paths})
    output.write_text(json.dumps(receipt, indent=2)+'\n')
    print(output, receipt['passed'], flush=True)
    assert receipt['passed'], 'Preserve failed endpoint-work accounting.'


if __name__ == '__main__':
    main()
