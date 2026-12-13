"""Vary intact-side normal fit windows without changing the regularization.

Keep damage thresholds, fit degrees, tangent width and current geometry
methods. Record the scale explicitly; a successful fit remains a candidate.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import numpy as np

import measure_accepted_history_sections as sections


def scaled_plan(original, scale, length, sample_extent=None, tangent_half_width=None):
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError('Require a positive finite normal-window scale.')
    plan = original(length, None, tangent_half_width)
    windows = [tuple(scale*np.asarray(window)) for window in plan['normal_windows']]
    primary = tuple(scale*np.asarray(plan['primary_window']))
    extent = windows[-1][1] if sample_extent is None else sample_extent
    if not np.isfinite(extent) or extent < windows[-1][1]:
        raise ValueError('Sampling extent does not cover the selected intact-side windows.')
    return dict(plan, normal_windows=windows, primary_window=primary,
                sample_extent=float(extent), normal_window_scale=float(scale))


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--normal-window-scale', required=True, type=float)
    args, remaining = parser.parse_known_args()
    assert '--mode' in remaining and remaining[remaining.index('--mode')+1] == 'opening'
    name = remaining[remaining.index('--name')+1]
    original_load = sections.load

    def load(name):
        module, manifest = original_load(name)
        original = module.sampling_plan
        module.sampling_plan = lambda length, sample_extent=None, tangent_half_width=None: scaled_plan(
            original, args.normal_window_scale, length, sample_extent, tangent_half_width)
        return module, manifest

    sections.load = load
    sys.argv = [sys.argv[0], *remaining]
    sections.main()
    output = Path('validation/evidence/reference-model')/(name+'.json')
    result = json.loads(output.read_text())
    result.update(normal_window_sensitivity_scope=__doc__,
                  normal_window_scale=args.normal_window_scale,
                  fracture_regularization_changed=False, damage_thresholds_changed=False,
                  tangent_sampling_width_changed=False, physical_sides_accepted=False)
    result['bindings'][str(Path(__file__))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    output.write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
