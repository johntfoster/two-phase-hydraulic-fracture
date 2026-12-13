"""Check the endpoint-work sign and its separation from physical heating."""
from pathlib import Path
import argparse
import hashlib
import json
from audit_fluid_damage_constraint_work import account


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    # An endpoint upper reaction does work 4; the raw mechanical row is -4.
    # The independent endpoint energy equation has remainder 0.6.
    original = dict(mechanical_weak_residual=-4., physical_dissipation=7.,
        combined_temporal_chain_remainder=.1, chemical_EG_projection_work=.2,
        pressure_transport_discrepancy=.3, chemical_mass_weak_residual=0.,
        source_projection_work=0., energy_balance_before_remainders=-3.4)
    measured = account(original, 4.)
    assert measured['mechanical_residual_with_constraint'] == 0.
    assert abs(measured['energy_balance_with_endpoint_constraint_work']-.6) < 1e-14
    assert abs(measured['constraint_accounted_reconstruction_defect']) < 1e-14
    assert measured['physical_dissipation'] == 7.
    rejected = []
    for label, value in [('omit_endpoint_work', 0.), ('reverse_endpoint_work', -4.)]:
        result = account(original, value)
        assert abs(result['mechanical_residual_with_constraint']) > 1.
        rejected.append(label)
    settled = dict(original, mechanical_weak_residual=0., energy_balance_before_remainders=.6)
    result = account(settled, 0.)
    assert result['mechanical_residual_with_constraint'] == 0.
    assert abs(result['constraint_accounted_reconstruction_defect']) < 1e-14
    paths = [Path(__file__), Path(__file__).with_name('audit_fluid_damage_constraint_work.py')]
    sha = lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    output.write_text(json.dumps(dict(scope=__doc__, passed=True,
        first_hit_endpoint_work=4., physical_heating=7.,
        rejected_against_independent_mechanical_row=rejected,
        algebraic_identity_alone_is_insufficient=True,
        physical_history_or_time_step_convergence_verified=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, 'passed', flush=True)


if __name__ == '__main__':
    main()
