"""Independent one-dimensional reference for flow through prescribed damage.

At F=I, constant phase fraction phi, zero solid velocity and unit axial
pressure drive, the active intrinsic-shear equation is
  -(g_S q')' + phi g_D q/kappa = phi/mu.
Use zero normal shear at y=0,H and subtract the matrix flux kappa/mu.
This fixed-state operator check is not a mechanically equilibrated fracture.
"""
import math
import numpy as np
from scipy.linalg import solve_banded


def weights(y, length=1., shape=1.01):
    damage = np.exp(-np.asarray(y) / length)
    drag = -shape * np.expm1(np.log((shape - 1) / shape) * (1 - damage)**2)
    return drag, 1 - drag


def solve(permeability, cells, *, fraction=.2, viscosity=1., length=1., height=8.):
    assert permeability > 0 and 0 < fraction <= 1 and viscosity > 0
    y = np.linspace(0., height, cells + 1)
    h = height / cells
    volume = np.full(cells + 1, h)
    volume[[0, -1]] *= .5
    drag, _ = weights(y, length)
    _, shear_face = weights((y[:-1] + y[1:]) / 2, length)
    conductance = shear_face / h
    diagonal = volume * fraction * drag / permeability
    diagonal[:-1] += conductance
    diagonal[1:] += conductance
    band = np.zeros((3, cells + 1))
    band[0, 1:] = -conductance
    band[1] = diagonal
    band[2, :-1] = -conductance
    q = solve_banded((1, 1), band, volume * fraction / viscosity)
    assert np.all(np.isfinite(q))
    flux = 2 * np.trapezoid(q, y)
    excess = flux - 2 * height * permeability / viscosity
    coefficient = -1.01 * math.log(.01 / 1.01)
    delta = (permeability * length**2 / (fraction * coefficient))**.25
    return dict(y=y, q=q, flux=float(flux), excess_flux=float(excess),
                delta=delta, normalized_excess=float(excess * viscosity / (fraction * delta**3)))


def universal_constant(cells=65536, height=32.):
    """Check integral U for -U''+z^2 U=1 against its beta-integral value."""
    z = np.linspace(0., height, cells + 1)
    h = height / cells
    volume = np.full(cells + 1, h)
    volume[[0, -1]] *= .5
    diagonal = volume * z*z
    diagonal[:-1] += 1 / h
    diagonal[1:] += 1 / h
    band = np.zeros((3, cells + 1))
    band[0, 1:] = -1 / h
    band[1] = diagonal
    band[2, :-1] = -1 / h
    # The far expansion is U=z^-2+6 z^-6+252 z^-10+O(z^-14).
    boundary = height**-2 + 6 * height**-6 + 252 * height**-10
    rhs = volume.copy()
    band[1, -1] = 1.
    band[2, -2] = 0.
    rhs[-1] = boundary
    u = solve_banded((1, 1), band, rhs)
    tail = 1 / height + 6 / (5 * height**5) + 252 / (9 * height**9)
    numerical = float(2 * (np.trapezoid(u, z) + tail))
    exact = math.pi * math.gamma(.25) / (2 * math.gamma(.75))
    return dict(numerical=numerical, exact=exact, relative_error=abs(numerical / exact - 1),
                cells=cells, height=height)
