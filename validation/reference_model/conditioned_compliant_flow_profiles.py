"""Equivalent centered reconstruction for thin-cell intrinsic flow profiles.

All differentiated interpolants subtract a constant nodal value before taking
their derivative. Partition of unity makes this the same polynomial derivative;
it avoids cancellation between large coordinate or field offsets. No saved
field, material equation, integration order or measurement tolerance changes.
"""
import numpy as np
from transverse_mesh import reference_shapes as original_shapes
from damaged_grain_reference import evaluate


def reference_shapes(points, xi, eta):
    points = np.asarray(points)
    return original_shapes(points - points[8], xi, eta)


def natural_gradient(values, xi, eta):
    """Differentiate Q2 along tensor lines before mixing the two directions."""
    values = np.asarray(values)
    ids = np.array([[0,7,3], [4,8,6], [1,5,2]])
    # Tensor indices here are minus, middle, plus, unlike the node ordering.
    def weights(z):
        return np.array([z*(z-1)/2, 1-z*z, z*(z+1)/2])
    lx, ly = weights(xi), weights(eta)
    xlines = (xi-.5)*(values[ids[0]]-values[ids[1]]) + (xi+.5)*(values[ids[2]]-values[ids[1]])
    ylines = (eta-.5)*(values[ids[:,0]]-values[ids[:,1]]) + (eta+.5)*(values[ids[:,2]]-values[ids[:,1]])
    return np.stack([ly@xlines, lx@ylines], axis=-1)


def linear_natural_gradient(values, xi, eta):
    """Differentiate Q1 using edge differences, preserving constant offsets."""
    v = np.asarray(values)
    return np.array([((1-eta)*(v[1]-v[0])+(1+eta)*(v[2]-v[3]))/4,
                     ((1-xi)*(v[3]-v[0])+(1+xi)*(v[2]-v[1]))/4])


def reconstruct(X, u, previous_u, d, pw, saturation, velocities, pressure_cell,
                saturation_cell, local, dt, material, data, phases, *, beta_s):
    N, G, P, B, _ = reference_shapes(X, *local)
    inverse_map = np.linalg.inv(natural_gradient(X, *local))
    q2_gradient = lambda values: natural_gradient(values, *local) @ inverse_map
    q1_gradient = lambda values: linear_natural_gradient(values, *local) @ inverse_map
    F = np.eye(3)
    F[:2, :2] += q2_gradient(u)
    inverse = np.linalg.inv(F)
    pressure = float(P @ pw[:4] + pressure_cell)
    S = float(P @ saturation[:4] + saturation_cell)
    if not 0 <= S <= 1:
        raise ValueError('Inadmissible reconstructed saturation.')
    gradient = np.r_[q1_gradient(d[:4]), 0.]
    damage = float(P @ d[:4])
    physical = evaluate(F, damage, gradient, pressure, S, data, beta_s)
    if physical['pore'] <= 0:
        raise ValueError('Inadmissible reconstructed pore volume.')
    if dt <= 0:
        raise ValueError('A previous accepted state is required for solid velocity.')
    vs_nodes = (u - previous_u) / dt
    vs = N @ vs_nodes
    grad_vs = np.zeros((3, 3))
    grad_vs[:2, :2] = q2_gradient(vs_nodes)
    grad_vs = grad_vs @ inverse
    g = -material['degradation_shape'] * np.expm1(
        np.log((material['degradation_shape'] - 1) / material['degradation_shape']) * (1 - damage)**2)
    phi, flux, rho, heating, intrinsic_gradient, relative_gradient, pressures, pressure_gradient = ([] for _ in range(8))
    for phase in phases:
        i = 0 if phase == 'g' else 1
        fraction = physical['fractions'][i]
        nodes = velocities[phase]
        velocity = N @ nodes
        grad_v = np.zeros((3, 3))
        grad_v[:2, :2] = q2_gradient(nodes)
        grad_v = grad_v @ inverse
        sym = (grad_v + grad_v.T) / 2
        dev = sym - np.eye(3) * np.trace(sym) / 3
        mu = material['gas_viscosity' if phase == 'g' else 'water_viscosity']
        p = physical['pg'] if phase == 'g' else pressure
        dp = q1_gradient(pw[:4])
        if phase == 'g':
            dp = dp + data.capillary_curvature * q1_gradient(saturation[:4])
        phi.append(float(fraction))
        flux.append(fraction * (velocity - vs))
        rho.append(data.rho0[i + 2] * (1 + p / data.fluid_bulk[i]) if data.fluid_bulk[i] else data.rho0[i + 2])
        heating.append(2 * (1 - g) * fraction * mu * np.sum(dev * dev))
        intrinsic_gradient.append(grad_v[0, 1])
        relative_gradient.append((grad_v - grad_vs)[0, 1])
        pressures.append(p)
        pressure_gradient.append((np.r_[dp, 0.] @ inverse)[0])
    return dict(phi=phi, q=flux, vs=vs, rho=rho, physical_shear_heating=heating,
                intrinsic_velocity_normal_gradient=intrinsic_gradient,
                relative_velocity_normal_gradient=relative_gradient,
                pressure=pressures, pressure_gradient=pressure_gradient)
