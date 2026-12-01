#!/usr/bin/env python3
"""Check local derivatives and the intact limit of the coupled solid energy."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq


@dataclass(frozen=True)
class Mineral:
    density: float
    grain_modulus: float
    distension_modulus: float
    shear_modulus: float
    residual: float
    toughness: float
    length: float

    def degradation(self, phase_field):
        return self.residual + (1 - self.residual) * (1 - phase_field) ** 2

    def energies(self, deformation, mineral_volume, phase_field, gradient):
        volume = np.linalg.det(deformation)
        normalized_left_cauchy_green = (
            volume ** (-2 / 3) * deformation @ deformation.T
        )
        shape_energy = self.shear_modulus / 2 * (
            np.trace(normalized_left_cauchy_green) - 3
        )
        distension_energy = self.distension_modulus / 2 * np.log(
            volume / mineral_volume
        ) ** 2
        mineral_energy = self.grain_modulus / 2 * np.log(mineral_volume) ** 2
        elastic_energy = (
            self.degradation(phase_field) * (shape_energy + distension_energy)
            + mineral_energy
        ) / self.density
        crack_energy = self.toughness / 2 * (
            phase_field**2 / self.length + self.length * (gradient @ gradient)
        )
        return elastic_energy, crack_energy, shape_energy + distension_energy

    def state(self, deformation, mineral_volume, phase_field, gradient):
        volume = np.linalg.det(deformation)
        elastic_energy, crack_energy, degradable_energy = self.energies(
            deformation, mineral_volume, phase_field, gradient
        )
        distension = self.degradation(phase_field) * self.distension_modulus
        normalized_left_cauchy_green = (
            volume ** (-2 / 3) * deformation @ deformation.T
        )
        deviator = normalized_left_cauchy_green - np.eye(3) / 3 * np.trace(
            normalized_left_cauchy_green
        )
        crack_derivative = self.toughness * self.length * gradient
        pressure = (
            distension * np.log(volume / mineral_volume)
            - self.grain_modulus * np.log(mineral_volume)
        ) / mineral_volume - crack_energy
        stress_per_mineral_volume = (
            self.degradation(phase_field) * self.shear_modulus * deviator
            + distension * np.log(volume / mineral_volume) * np.eye(3)
        ) / mineral_volume - np.outer(gradient, crack_derivative)
        phase_field_derivative = (
            -2 * (1 - self.residual) * (1 - phase_field) * degradable_energy
        ) / self.density
        return (
            pressure,
            stress_per_mineral_volume,
            crack_derivative,
            phase_field_derivative,
            elastic_energy + crack_energy * mineral_volume / self.density,
        )

    def volume_at_pressure(self, deformation, pressure, phase_field, material_gradient):
        volume = np.linalg.det(deformation)
        gradient = np.linalg.solve(deformation.T, material_gradient)
        _, crack_energy, _ = self.energies(deformation, 1, phase_field, gradient)
        distension = self.degradation(phase_field) * self.distension_modulus

        def residual(mineral_volume):
            return (
                (self.grain_modulus + distension) * np.log(mineral_volume)
                + (pressure + crack_energy) * mineral_volume
                - distension * np.log(volume)
            )

        mineral_volume = brentq(residual, 1e-8, np.e, xtol=1e-14)
        denominator = (
            self.grain_modulus + distension
            + (pressure + crack_energy) * mineral_volume
        )
        assert denominator > 0
        correction = (
            distension * np.eye(3)
            + mineral_volume * self.toughness * self.length * np.outer(gradient, gradient)
        ) / denominator
        return mineral_volume, correction


def derivative(function, value):
    return (function(value + 1e-6) - function(value - 1e-6)) / 2e-6


def check(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=6e-6, atol=3e-8)


def reference_derivatives(mineral, deformation, mass, fraction, phase_field, material_gradient):
    volume = np.linalg.det(deformation)
    mineral_volume = mineral.density * volume * fraction / mass
    gradient = np.linalg.solve(deformation.T, material_gradient)
    pressure, stress, crack_derivative, phase_derivative, energy = mineral.state(
        deformation, mineral_volume, phase_field, gradient
    )

    def reference_energy(deformation, mass, fraction, phase_field, material_gradient):
        volume = np.linalg.det(deformation)
        mineral_volume = mineral.density * volume * fraction / mass
        gradient = np.linalg.solve(deformation.T, material_gradient)
        elastic, crack, _ = mineral.energies(
            deformation, mineral_volume, phase_field, gradient
        )
        return mass * elastic + volume * fraction * crack

    arguments = [deformation, mass, fraction, phase_field, material_gradient]
    for index, direction, expected in (
        (0, np.array([[0.12, 0.04, -0.09], [0.06, -0.15, 0.07], [0.03, 0.08, 0.09]]),
         volume * fraction * (stress - pressure * np.eye(3)) @ np.linalg.inv(deformation).T),
        (1, 1.0, energy + pressure * mineral_volume / mineral.density),
        (2, 1.0, -volume * pressure),
        (3, 1.0, mass * phase_derivative + volume * fraction * mineral.toughness
         * phase_field / mineral.length),
        (4, np.array([0.3, -0.1, 0.2]),
         volume * fraction * np.linalg.solve(deformation, crack_derivative)),
    ):
        def along_path(step):
            perturbed = arguments.copy()
            perturbed[index] = perturbed[index] + step * direction
            return reference_energy(*perturbed)

        check(derivative(along_path, 0), np.sum(expected * direction))


def pressure_derivatives(minerals, masses, deformation, phase_field, material_gradient):
    volume = np.linalg.det(deformation)
    gradient = np.linalg.solve(deformation.T, material_gradient)

    def pressure_potential(pressure):
        potential = -volume * pressure
        for mineral, mass in zip(minerals, masses):
            mineral_volume, _ = mineral.volume_at_pressure(
                deformation, pressure, phase_field, material_gradient
            )
            energy, crack, _ = mineral.energies(
                deformation, mineral_volume, phase_field, gradient
            )
            potential += mass * (
                energy + (crack + pressure) * mineral_volume / mineral.density
            )
        return potential

    def mixture_stress(pressure):
        stress = -pressure * np.eye(3)
        for mineral, mass in zip(minerals, masses):
            mineral_volume, _ = mineral.volume_at_pressure(
                deformation, pressure, phase_field, material_gradient
            )
            fraction = mass * mineral_volume / (volume * mineral.density)
            _, phase_stress, *_ = mineral.state(
                deformation, mineral_volume, phase_field, gradient
            )
            stress += fraction * phase_stress
        return stress

    for pressure in (-0.6, 0.0, 1.3):
        tangent = -np.eye(3)
        solid_reference_volume = 0
        for mineral, mass in zip(minerals, masses):
            mineral_volume, correction = mineral.volume_at_pressure(
                deformation, pressure, phase_field, material_gradient
            )
            fraction = mass * mineral_volume / (volume * mineral.density)
            solid_reference_volume += volume * fraction
            tangent += fraction * correction
        check(derivative(mixture_stress, pressure), tangent)
        check(derivative(pressure_potential, pressure), solid_reference_volume - volume)


def intact_limit(mineral, fraction_reference):
    grain = mineral.grain_modulus
    distension = mineral.distension_modulus
    drained = fraction_reference * distension * grain / (distension + grain)
    match = 1 - drained / (fraction_reference * grain)
    for volume in (0.83, 1.0, 1.16):
        deformation = np.diag([volume, 1, 1])
        for pressure in (-0.6, 0.0, 1.3):
            mineral_volume, correction = mineral.volume_at_pressure(
                deformation, pressure, 0, np.zeros(3)
            )
            check(
                grain * np.log(mineral_volume)
                + match * pressure * mineral_volume
                - drained / fraction_reference * np.log(volume),
                0,
            )
            fraction = fraction_reference * mineral_volume / volume
            source_biot = 1 - drained * mineral_volume / (
                volume * (grain + match * pressure * mineral_volume)
            )
            check(np.eye(3) - fraction * correction, source_biot * np.eye(3))
            if pressure == 0:
                check(mineral_volume, volume ** (drained / (fraction_reference * grain)))
                if volume == 1:
                    check(source_biot, 1 - drained / grain)


def main():
    minerals = (
        Mineral(2.0, 10.0, 2.6, 1.4, 0.015, 0.7, 0.18),
        Mineral(3.0, 12.0, 1.8, 0.9, 0.025, 1.1, 0.27),
    )
    deformation = np.array([[1.09, 0.16, 0.03], [0.02, 0.93, -0.05], [0.01, 0.04, 1.13]])
    phase_field = 0.31
    material_gradient = np.array([0.38, -0.24, 0.14])
    masses = (0.61, 0.74)
    for mineral, mass, fraction in zip(minerals, masses, (0.31, 0.21)):
        reference_derivatives(mineral, deformation, mass, fraction, phase_field, material_gradient)
        intact_limit(mineral, fraction)
    pressure_derivatives(minerals, masses, deformation, phase_field, material_gradient)
    print("PASS: two solid energies, mixed reference derivatives, pressure tangent, and intact Biot limit")


if __name__ == "__main__":
    main()
