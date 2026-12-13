"""Test normal-cone signs, complementarity, bounds and finite-step work."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from damage_bound_ledger import measure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    old = np.array([.2, .8, .3, 1.])
    d = np.array([.4, 1., .3, 1.])
    fixed = np.array([False, False, False, True])
    R = np.array([0., -2., 3., 5.])
    valid = measure(R, np.zeros(4), d, old, fixed, .1)
    assert valid['passed']
    assert abs(valid['upper_endpoint_constraint_work']-4.) < 1e-14
    assert valid['lower_endpoint_constraint_work'] == 0.
    assert abs(valid['damage_row_power_plus_constraint_work']) < 1e-14
    settled = measure(R, np.zeros(4), d, d, fixed, .1)
    assert settled['passed'] and settled['endpoint_normal_cone_work'] == 0.
    records = []
    for kind in ['wrong_upper_sign', 'wrong_lower_sign', 'nonzero_free_force', 'healing', 'above_upper']:
        force, value = R.copy(), d.copy()
        if kind == 'wrong_upper_sign': force[1] = 2.
        if kind == 'wrong_lower_sign': force[2] = -3.
        if kind == 'nonzero_free_force': force[0] = 1.
        if kind == 'healing': value[0] = old[0]-.01
        if kind == 'above_upper': value[1] = 1.01
        result = measure(force, np.zeros(4), value, old, fixed, .1)
        assert not result['passed'], kind
        result.pop('vectors')
        records.append(dict(defect=kind, result=result))
    # Equal and opposite energetic/viscous free-node rows must cancel, while
    # their nonzero magnitudes still define the relative force scale.
    split = measure(R+np.array([7., 0., 0., 0.]), np.array([-7., 0., 0., 0.]), d, old, fixed, .1)
    assert split['passed'] and split['endpoint_normal_cone_work'] == valid['endpoint_normal_cone_work']
    paths = [Path(__file__), Path(__file__).with_name('damage_bound_ledger.py')]
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, negative_controls=records,
        first_hit_work=valid['endpoint_normal_cone_work'], settled_upper_work=settled['endpoint_normal_cone_work'],
        prescribed_nodes_excluded=True, force_gate=2e-6, primal_tolerance=1e-12,
        physical_propagation_acceptance_established=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(output, 'passed', flush=True)


if __name__ == '__main__':
    main()
