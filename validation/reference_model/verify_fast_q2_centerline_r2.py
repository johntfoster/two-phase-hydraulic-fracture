"""Compare cached Q2 path lengths and stations with original quadrature."""
from pathlib import Path
import argparse
import hashlib
import json
import types
import numpy as np
import crack_centerline as original
import fast_q2_centerline_r2 as fast


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    output = Path('validation/evidence/reference-model')/(args.name+'.json')
    assert not output.exists()
    edges = np.array([0., .07, .2, .7, 1.])
    fast_station = types.FunctionType(original.behind_right_tip.__code__,
        dict(original.behind_right_tip.__globals__, arclength=fast.arclength),
        argdefs=original.behind_right_tip.__defaults__)
    cases = [
        ('affine', lambda x: np.array([1.3, .4])),
        ('curved', lambda x: np.array([1.+.2*x, .4*x-.1])),
        ('strongly_curved', lambda x: np.array([1e-4, 2*x-.4])),
        ('piecewise', lambda x: np.array([1.+.1*x, .2*(int(np.searchsorted(edges, x, side='right'))%2)+.1*x])),
    ]
    records = []
    for name, tangent in cases:
        length_error = station_error = 0.
        for left, right in [(0., 1.), (.013, .95), (.199, .201), (.65, .65001), (.2, .7)]:
            for order in [8, 16]:
                a, b = original.arclength(edges, tangent, left, right, order), fast.arclength(edges, tangent, left, right, order)
                length_error = max(length_error, abs(a-b))
        total = original.arclength(edges, tangent, .013, .95)
        for distance in [0., .025, .2, total*.9, total+1.]:
            a, b = [function(edges, tangent, .013, .95, distance) for function in [original.behind_right_tip, fast_station]]
            assert a['available'] == b['available']
            if a['available']:
                station_error = max(station_error, abs(a['reference_x']-b['reference_x']),
                    abs(a['measured_current_distance']-b['measured_current_distance']))
                np.testing.assert_allclose(a['current_tangent'], b['current_tangent'], atol=2e-12, rtol=0)
        assert length_error < 2e-12 and station_error < 2e-12
        records.append(dict(case=name, maximum_length_difference=length_error, maximum_station_difference=station_error))
    affine = np.sqrt(1.3**2+.4**2)
    assert abs(fast.arclength(edges, cases[0][1], 0., 1.)-affine) < 2e-15
    try:
        fast.arclength(edges, lambda x: np.array([1., x*x]), 0., 1.)
    except AssertionError:
        pass
    else:
        raise AssertionError('Nonlinear edge tangent accepted.')
    paths = [Path(__file__), Path(original.__file__), Path(fast.__file__), Path(__file__).with_name('fast_q2_centerline.py')]
    output.write_text(json.dumps(dict(passed=True, scope=__doc__, records=records,
        comparison_gate=2e-12, exact_affine_check_passed=True, nonlinear_tangent_rejected=True,
        saved_history_equivalence_pending=True, physical_opening_resolution_verified=False,
        bindings={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}), indent=2)+'\n')
    print(output, records, flush=True)


if __name__ == '__main__':
    main()
