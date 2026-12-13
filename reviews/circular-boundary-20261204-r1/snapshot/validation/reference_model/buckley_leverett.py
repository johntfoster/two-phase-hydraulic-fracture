#!/usr/bin/env python3
"""Independent Buckley–Leverett entropy solution for the rigid flood fixture."""

import argparse
import json

from scipy.integrate import quad
from scipy.optimize import brentq

from core_flood import INITIAL_SATURATION, INLET_SATURATION, PERMEABILITY_FLOOR, POROSITY, TOTAL_FLUX


def mobility(saturation):
    return saturation**2 + (1 - saturation)**2 + 2 * PERMEABILITY_FLOOR


def fraction(saturation):
    return (saturation**2 + PERMEABILITY_FLOOR) / mobility(saturation)


def fraction_derivative(saturation):
    total = mobility(saturation)
    return (2 * saturation * total
            - (saturation**2 + PERMEABILITY_FLOOR) * (4 * saturation - 2)) / total**2


class CoreFlood:
    """Unit length, initially uniform saturation, fixed injection and open outlet."""

    def __init__(self):
        initial = INITIAL_SATURATION
        initial_flux = fraction(initial)

        def tangent_residual(saturation):
            return (saturation - initial) * fraction_derivative(saturation) - (fraction(saturation) - initial_flux)

        self.shock_saturation = brentq(tangent_residual, (initial + INLET_SATURATION) / 2,
                                       INLET_SATURATION)
        self.shock_speed = TOTAL_FLUX / POROSITY * fraction_derivative(self.shock_saturation)
        self.fan_start_speed = TOTAL_FLUX / POROSITY * fraction_derivative(INLET_SATURATION)
        self.breakthrough = 1 / self.shock_speed

    def saturation(self, x, time):
        if time <= 0:
            return INITIAL_SATURATION
        speed = x / time
        if speed < self.fan_start_speed:
            return INLET_SATURATION
        if speed > self.shock_speed:
            return INITIAL_SATURATION
        return brentq(lambda value: TOTAL_FLUX / POROSITY * fraction_derivative(value) - speed,
                      self.shock_saturation, INLET_SATURATION)

    def integral(self, integrand, left, right, time):
        transitions = [time * speed for speed in (self.fan_start_speed, self.shock_speed)
                       if left < time * speed < right]
        return quad(lambda x: integrand(self.saturation(x, time)), left, right,
                    points=transitions, epsabs=1e-11)[0]

    def observations(self, time):
        return {
            "time": time,
            "shock_position_untruncated": self.shock_speed * time,
            "outlet_injected_phase_flux": TOTAL_FLUX * fraction(self.saturation(1, time)),
            "inlet_pressure": self.pressure(0, time),
            "injected_phase_inventory": POROSITY * self.integral(lambda value: value, 0, 1, time),
        }

    def pressure(self, x, time):
        return self.integral(lambda value: TOTAL_FLUX / mobility(value), x, 1, time)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--time", type=float, action="append", default=[])
    args = parser.parse_args()
    model = CoreFlood()
    print(json.dumps({
        "shock_saturation": model.shock_saturation,
        "shock_speed": model.shock_speed,
        "breakthrough_time": model.breakthrough,
        "observations": [model.observations(time) for time in args.time],
    }, indent=2))


if __name__ == "__main__":
    main()
