"""Check fixed-current-cut alignment with rotation, background and varying opening."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from align_side_fit_current_cut import align
from opening_side_patch import fit_patches, background
from opening_geometry import MeasurementError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    angle = .35
    R = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    t, n = R[:, 0], R[:, 1]
    width, displacement_shift, stretch = .05, .001, 1.02
    records = []
    for degree in [1, 2]:
        quadratic = .01 if degree == 2 else 0.
        for aperture in [0., .001]:
            slope = .0005 if aperture else 0.
            points = np.array([(x, y) for x in np.linspace(-width, width, 9)
                               for y in np.linspace(-.55, .55, 401)])
            common = (points*np.array([stretch, 1.]))@R.T-points
            common += quadratic*points[:, :1]**2*t
            jump = aperture+slope*points[:, 0]
            values = common+np.sign(points[:, 1])[:, None]*jump[:, None]/2*n
            damage = np.exp(-abs(points[:, 1])/.1)
            fit = fit_patches(points, values, damage, [0., 0.], [0., 1.], n,
                              [.35, .45], width, degree, .05)
            target = displacement_shift*t
            corrected = align(fit, target)
            reference_shift = (2*displacement_shift/(stretch+np.sqrt(stretch*stretch+4*quadratic*displacement_shift))
                               if quadratic else displacement_shift/stretch)
            expected = aperture+slope*reference_shift
            error = abs(corrected['opening']-expected)
            assert error < 5e-12
            maximum_map_error = 0.
            for point in [[-.02, -.4], [.01, .41], [0., 0.]]:
                for side in ['plus', 'minus']:
                    a, A = background(fit, point, side)
                    b, B = background(corrected, point, side)
                    maximum_map_error = max(maximum_map_error, float(np.max(abs(a-b))), float(np.max(abs(A-B))))
            assert maximum_map_error < 2e-12
            records.append(dict(degree=degree, prescribed_opening=aperture,
                expected_aligned_opening=expected, opening_error=error,
                original_tangent_misregistration=corrected['original_tangent_misregistration'],
                corrected_tangent_misregistration=corrected['alignment_tangent_residual'],
                maximum_rebased_map_and_gradient_error=maximum_map_error))
            try:
                align(fit, 10*t)
            except MeasurementError:
                pass
            else:
                raise AssertionError('Unreachable target accepted.')
    paths = [Path(__file__), Path(__file__).with_name('align_side_fit_current_cut.py'),
             Path(__file__).parent/'wilson_landis/opening_side_patch.py',
             Path(__file__).parent/'wilson_landis/opening_geometry.py']
    output.write_text(json.dumps(dict(passed=True, records=records, scope=__doc__,
        opening_gate=5e-12, rebase_gate=2e-12, unreachable_targets_rejected=True,
        common_reference_point_for_both_sides=True, physical_opening_resolution_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(output, records, flush=True)


if __name__ == '__main__':
    main()
