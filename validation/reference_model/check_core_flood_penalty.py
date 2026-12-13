"""Check a mixed-flux core-flood penalty study against the saved FE fields and exact solution."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from buckley_leverett import CoreFlood, fraction_derivative
from core_flood import INLET_SATURATION, TOTAL_FLUX, PERMEABILITY_FLOOR, fractional_flow
from verify_core_flood import read, sensor_audit


def pulse_initial(x):
    if .2 < x < .8:
        return .9 - .15 * np.sin(np.pi * (x - .2) / .6) ** 4
    return .9


def characteristic(x, time):
    return x + time * fraction_derivative(pulse_initial(x))


def pulse_exact(x, time):
    foot = brentq(lambda s: characteristic(s, time) - x, -1, 2, xtol=1e-14)
    return pulse_initial(foot)


def check(base, case, penalty, densities=(1., 1.)):
    if not np.isfinite(penalty) or penalty <= 0:
        raise ValueError("Use a finite positive saturation penalty.")
    time, edges, state, rows = read(base)
    h = edges[:, 1] - edges[:, 0]
    s, p = state["S"], state["P"]
    bounds = [float(s.min()), float(s.max())]
    assert bounds[0] >= -1e-10 and bounds[1] <= 1 + 1e-10, bounds
    reference = CoreFlood()
    if case == "pulse":
        end = target = 1 / 16
        exact = pulse_exact
        transitions = [characteristic(x, target) for x in (.2, .8)]
    else:
        end, target = 1., .5
        exact = reference.saturation
        transitions = [speed * target for speed in (reference.fan_start_speed, reference.shock_speed)]
    np.testing.assert_allclose(time[-1], end, rtol=0, atol=1e-12)
    k, = np.flatnonzero(np.isclose(time, target, rtol=0, atol=1e-12))
    norms = np.zeros(2)
    for (left, right), (first, last) in zip(edges, s[k][:, [0, -1]]):
        def error(x):
            return first + (last - first) * (x - left) / (right - left) - exact(x, target)
        points = [x for x in transitions if left < x < right]
        norms[0] += quad(lambda x: abs(error(x)), left, right, points=points, epsabs=1e-12)[0]
        norms[1] += quad(lambda x: error(x)**2, left, right, points=points, epsabs=1e-15)[0]
    jumps = abs(s[k, :-1, -1] - s[k, 1:, 0])
    result = dict(cells=len(h), entropy_penalty=penalty, time=target, bounds=bounds,
                  L1=float(norms[0]), L2=float(np.sqrt(norms[1])), max_jump=float(max(jumps)),
                  sensor=sensor_audit(time, edges, state, rows))

    # Each phase uses the same viscosity prepared before the step.
    nu = state["nu"][:-1]
    slopes = (s[1:, :, -1] - s[1:, :, 0]) / h
    hface = np.minimum(h[:-1], h[1:])
    entropy_flux = -.5 * (nu[:, :-1]*slopes[:, :-1] + nu[:, 1:]*slopes[:, 1:])
    entropy_flux += (penalty / hface * .5 * (nu[:, :-1] + nu[:, 1:])
                     * (s[1:, :-1, -1] - s[1:, 1:, 0]))
    if "trace_potential" in state:
        if tuple(densities) != (1., 1.):
            raise ValueError("The core trace constraint is verified for unit phase densities.")
        potential = state["trace_potential"][1:]
        correction = (potential[:, :-1] - potential[:, 1:]) / hface
        raw_jumps = s[:, :-1, -1] - s[:, 1:, 0]
        result["all_steps_max_trace_jump"] = float(np.max(abs(raw_jumps)))
        water_jumps = (1 - s[:, :-1, -1]) - (1 - s[:, 1:, 0])
        result["all_steps_max_water_trace_jump"] = float(np.max(abs(water_jumps)))
        result["peak_trace_flux_correction"] = float(np.max(abs(correction)))
        assert max(result["all_steps_max_trace_jump"], result["all_steps_max_water_trace_jump"]) < 1e-13
        assert result["peak_trace_flux_correction"] > 1e-10
        # Both terms are corrections to the gas volume flux. The water row
        # carries their negative in this unit-density benchmark.
        entropy_flux = entropy_flux + correction
    inlet_fraction = fractional_flow(INLET_SATURATION)
    for phase, saturation, fraction, density in (("g", s[1:], inlet_fraction, densities[0]),
                                                 ("w", 1-s[1:], 1-inlet_fraction, densities[1])):
        q = state["q"+phase][1:]
        kr = saturation**2 + PERMEABILITY_FLOOR
        flux = .5 * (q[:, :-1, -1] + q[:, 1:, 0])
        flux += (4 / hface * .5 * (kr[:, :-1, -1] + kr[:, 1:, 0])
                 * (p[1:, :-1, -1] - p[1:, 1:, 0]))
        if phase == "g":
            flux += entropy_flux
        elif "nu_w" in state:
            flux -= entropy_flux
        outlet = q[:, -1, -1] + 4 / h[-1] * kr[:, -1, -1] * p[1:, -1, -1]
        flux *= density
        outlet *= density
        np.testing.assert_allclose(outlet, rows["outlet_"+phase][1:], atol=1e-11, rtol=0)
        inlet = TOTAL_FLUX * fraction * density
        faces = np.column_stack((np.full(len(outlet), inlet), flux, outlet))
        mass = state["m"+phase] * h
        local = np.diff(mass, axis=0) / np.diff(time)[:, None] + np.diff(faces, axis=1)
        global_error = mass.sum(axis=1)[1:] - mass[0].sum() - np.cumsum(np.diff(time)*(inlet-outlet))
        result[phase+"_cell_rate_defect"] = float(np.max(abs(local)))
        result[phase+"_global_mass_defect"] = float(np.max(abs(global_error)))
        assert result[phase+"_cell_rate_defect"] < 5e-8 and result[phase+"_global_mass_defect"] < 1e-9
    if "nu_w" in state:
        result["peak_total_artificial_mass_flux"] = float(np.max(abs((densities[0]-densities[1])*entropy_flux)))
    if case == "flood":
        fan = (edges[:-1, 1] >= .25) & (edges[:-1, 1] <= .5)
        if np.any(fan):
            result["smooth_fan_jump"] = float(max(jumps[fan]))
        result["pressure_max_error"] = max(abs(value-reference.pressure(x, target))
            for edge, values in zip(edges, p[k][:, [0, -1]]) for x, value in zip(edge, values))
        threshold = TOTAL_FLUX * (fractional_flow(.1) + fractional_flow(reference.shock_saturation)) / 2
        flow = rows["outlet_g"]
        i = np.flatnonzero((flow[1:] >= threshold) & (flow[:-1] < threshold))[0]
        result["breakthrough"] = float(np.interp(threshold, flow[i:i+2], time[i:i+2]))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="Common basename of the Exodus and CSV outputs")
    parser.add_argument("--case", choices=("flood", "pulse"), required=True)
    parser.add_argument("--entropy-penalty", type=float, required=True)
    args = parser.parse_args()
    print(json.dumps(check(args.base, args.case, args.entropy_penalty), indent=2))
