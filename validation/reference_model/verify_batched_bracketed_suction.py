"""Check the increasing suction branch and rejection beyond its turning point."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from scipy.optimize import brentq
from batched_bracketed_compliant_reference import mineral_volume


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    phi = .8
    records = []
    for coefficient in [-.001, -.04, -.8, -8.]:
        turning_z = np.log(-phi/coefficient)
        maximum = phi*turning_z-phi
        targets = maximum-np.array([1e-6, 1e-3, 1., 100.])
        roots = mineral_volume(phi, coefficient, targets)
        for target, root in zip(targets, roots):
            f = lambda z: phi*z+coefficient*np.exp(z)-target
            reference = np.exp(brentq(f, min(-1000., target/phi-10), turning_z,
                                     xtol=5e-15, rtol=4*np.finfo(float).eps))
            relative = abs(root-reference)/reference
            assert relative < 2e-12
            assert phi+coefficient*root > 0
            records.append(dict(coefficient=coefficient, target=float(target),
                turning_point_target=float(maximum), root=float(root),
                scalar_brent_relative_difference=float(relative),
                branch_tangent=float(phi+coefficient*root)))
        for impossible in [maximum+1e-6, maximum+1.]:
            try:
                mineral_volume(phi, coefficient, impossible)
            except AssertionError:
                pass
            else:
                raise AssertionError('Target beyond suction turning point accepted.')
    b = np.array([0., .04, -.04])
    exact = np.array([.9, .8, .7])
    targets = phi*np.log(exact)+b*exact
    mixed = mineral_volume(phi, b, targets)
    mixed_error = float(np.max(abs(mixed-exact)))
    assert mixed_error < 1e-13
    paths = [Path(__file__), Path(__file__).with_name('batched_bracketed_compliant_reference.py')]
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, records=records,
        mixed_batch_absolute_error=mixed_error, relative_gate=2e-12,
        beyond_turning_point_targets_rejected=True,
        coupled_history_qualification=False, physical_pore_admissibility_established=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(output, 'passed', flush=True)


if __name__ == '__main__':
    main()
