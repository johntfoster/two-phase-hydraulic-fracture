"""Reject wall fits with tangential slip, displaced midpoint or reversed map."""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import numpy as np
from align_side_fit_current_cut import align
from opening_geometry import MeasurementError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    E = Path('validation/evidence/reference-model')
    output = E/(args.name+'.json')
    assert not output.exists()
    source = E/'physical-water-n24-growth-stage170-fit-window15-r1.json'
    window = E/'physical-water-n24-growth-fast-stage170-opening-r1.json'
    a, b = [json.loads(p.read_text()) for p in [source, window]]
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for data in [a, b]:
        for p, h in data['bindings'].items():
            assert sha(p) == h, p
    fit = a['records'][0]['primary_candidate']
    target = b['records'][0]['current_section_origin']
    accepted = align(fit, target)
    assert accepted['opening'] > 0
    rejected = []
    for kind in ['tangential_slip', 'normal_midpoint_offset', 'reversed_tangential_map']:
        test = copy.deepcopy(fit)
        for side in ['plus', 'minus']:
            c = np.array(test['sides'][side]['coefficients'])
            if kind == 'tangential_slip' and side == 'plus':
                c[0, 0] += 1e-5
            if kind == 'normal_midpoint_offset':
                c[0, 1] += 1e-5
            if kind == 'reversed_tangential_map':
                c[1, 0] = -2*test['tangent_half_width']
                c[3, 0] = 0.
            test['sides'][side]['coefficients'] = c.tolist()
            test['sides'][side]['trace'] = c[0].tolist()
        try:
            align(test, target)
        except MeasurementError as error:
            rejected.append(dict(defect=kind, rejection=str(error)))
        else:
            raise AssertionError('Incompatible wall maps accepted: '+kind)
    paths = [Path(__file__), Path(__file__).with_name('align_side_fit_current_cut.py'), source, window]
    output.write_text(json.dumps(dict(scope=__doc__, passed=True, rejected=rejected,
        unchanged_growing_fit_accepted=True, physical_walls_accepted=False,
        bindings={str(p):sha(p) for p in paths}), indent=2)+'\n')
    print(output, 'passed', flush=True)


if __name__ == '__main__':
    main()
