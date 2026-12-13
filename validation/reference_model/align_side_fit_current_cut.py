"""Evaluate both wall maps at one reference point aligned to a fixed current cut.

The already fitted polynomial maps are rebased without refitting. Restrict
the construction to a unique increasing tangential map and an opening jump
normal to the cut. Preserve signed openings and reject ambiguous alignment.
"""
from pathlib import Path
import copy
import sys
import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent/'wilson_landis'))
from opening_side_patch import background
from opening_geometry import MeasurementError, unit


def align(fit, current_target, tolerance=2e-12):
    center = np.asarray(fit['center'], float)
    target = np.asarray(current_target, float)
    N, n = unit(fit['reference_normal']), unit(fit['current_normal'])
    T, t = np.array([N[1], -N[0]]), np.array([n[1], -n[0]])
    width = fit['tangent_half_width']

    def maps(offset):
        point = center+offset*T
        up, Bp = background(fit, point, 'plus')
        um, Bm = background(fit, point, 'minus')
        return point, up, um, (Bp+Bm)/2

    def residual(offset):
        point, up, um, _ = maps(offset)
        return float(t@(point+(up+um)/2-target))

    for offset in [-width, width]:
        derivative = float(t@(T+maps(offset)[3]@T))
        if derivative <= 0:
            raise MeasurementError('Fitted tangential map is not increasing over its patch.')
    before = residual(0.)
    if before == 0:
        shift = 0.
    else:
        if not residual(-width) <= 0 <= residual(width):
            raise MeasurementError('Fixed current cut lies outside the fitted tangential patch.')
        shift = brentq(residual, -width, width, xtol=1e-13)
    point, up, um, _ = maps(shift)
    midpoint = point+(up+um)/2
    tangent_error = float(t@(midpoint-target))
    normal_error = float(n@(midpoint-target))
    tangent_jump = float(t@(up-um))
    if max(abs(tangent_error), abs(normal_error), abs(tangent_jump)) > tolerance:
        raise MeasurementError('Wall maps do not identify one normal cut within the alignment tolerance.')
    result = copy.deepcopy(fit)
    s = shift/width
    for side in ['plus', 'minus']:
        old = np.asarray(fit['sides'][side]['coefficients'])
        new = old.copy()
        new[0] = old[0]+s*old[1]
        if fit['degree'] == 2:
            new[0] += s*s*old[3]
            new[1] = old[1]+2*s*old[3]
            new[2] = old[2]+s*old[4]
        result['sides'][side]['coefficients'] = new.tolist()
        result['sides'][side]['trace'] = new[0].tolist()
    result['center'] = point.tolist()
    opening = float(n@(np.asarray(result['sides']['plus']['trace'])-result['sides']['minus']['trace']))
    result.update(opening=opening, status='positive_candidate' if opening > 0 else 'closed_or_negative',
        original_fit_sampling_center=center.tolist(), aligned_current_target=target.tolist(),
        common_reference_tangent_shift=float(shift), original_tangent_misregistration=before,
        alignment_tangent_residual=tangent_error, alignment_normal_residual=normal_error,
        tangential_jump=tangent_jump, alignment_tolerance=tolerance,
        polynomial_rebased_without_refitting=True, physical_side_identification_accepted=False)
    return result
