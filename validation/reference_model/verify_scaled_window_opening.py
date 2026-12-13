"""Check scaled fit windows on a rotated localized displacement jump."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np

from measure_intrinsic_opening import sampling_plan
from measure_scaled_window_opening import scaled_plan
from opening_side_patch import fit_patches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    length, opening = .1, .001
    angle = .35
    rotation = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    normal = rotation@np.array([0., 1.])
    base = sampling_plan(length)
    unit = scaled_plan(sampling_plan, 1., length)
    for key in base:
        assert base[key] == unit[key], key
    records = []
    for scale in [1., 1.5, 2.]:
        plan = scaled_plan(sampling_plan, scale, length)
        assert plan['regularization_length'] == length and plan['tangent_half_width'] == base['tangent_half_width']
        x = np.linspace(-plan['tangent_half_width'], plan['tangent_half_width'], 9)
        y = np.linspace(-plan['sample_extent'], plan['sample_extent'], 401)
        points = np.array([(a, b) for a in x for b in y])
        damage = np.exp(-abs(points[:, 1])/length)
        displacement = points@(rotation-np.eye(2)).T
        displacement += .02*points+np.column_stack([.01*points[:, 0]*points[:, 1], -.015*points[:, 1]**2])
        displacement += opening/2*np.sign(points[:, 1])[:, None]*normal
        fit = fit_patches(points, displacement, damage, [0., 0.], [0., 1.], normal,
                          plan['primary_window'], plan['tangent_half_width'], 2, .05)
        error = abs(fit['opening']-opening)
        assert error < 5e-12
        records.append(dict(scale=scale, primary_window=plan['primary_window'], absolute_opening_error=error))
    for scale, extent in [(0., None), (float('nan'), None), (2., .55)]:
        try:
            scaled_plan(sampling_plan, scale, length, extent)
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid sampling controls accepted.')
    import opening_side_patch
    paths = [Path(__file__), Path(__file__).with_name('measure_scaled_window_opening.py'),
             Path(__file__).with_name('measure_intrinsic_opening.py'), Path(opening_side_patch.__file__)]
    output.write_text(json.dumps(dict(passed=True, scope=__doc__, records=records,
        absolute_opening_gate=5e-12, unit_scale_plan_identical=True,
        invalid_controls_rejected=True, physical_opening_resolution_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(output, records, flush=True)


if __name__ == '__main__':
    main()
