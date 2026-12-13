"""Vectorized scalar potential for the A/incompressible-water pressure-bath reduction.

The principal Lambert root solves the same mineral equation as model.py's
independent Brent reference. This module supplies no compiled material or stress.
"""
import numpy as np
from scipy.special import lambertw


def evaluate(F, damage, gradient, pressure, data):
    assert data.mass is None and data.phi0[1] == 0
    assert np.all(data.fluid_bulk == 0) and data.capillary_offset == data.capillary_curvature == 0
    F = np.asarray(F, dtype=float)
    assert F.shape[-2:] == (3, 3)
    shape = F.shape[:-2]
    damage = np.broadcast_to(np.asarray(damage, dtype=float), shape)
    pressure = np.broadcast_to(np.asarray(pressure, dtype=float), shape)
    gradient = np.broadcast_to(np.asarray(gradient, dtype=float), shape+(3,))
    J = np.linalg.det(F); assert np.all(J > 0)
    eigenvalues = np.linalg.eigvalsh(np.swapaxes(F, -1, -2)@F)
    assert np.all(eigenvalues > 0)
    e = .5*np.log(eigenvalues); trace = np.sum(e, axis=-1)
    G, K, Ks, phi0, ell, Gc, degradation = [float(getattr(data, key)[0])
        for key in ['G', 'K', 'Ks', 'phi0', 'ell', 'Gc', 'shape']]
    assert G > 0 and K >= 2*G/3 and Ks > K/phi0 and 0 < phi0 < 1
    lam = K-2*G/3
    plus = lam/2*np.maximum(trace, 0)**2+G*np.sum(np.maximum(e, 0)**2, axis=-1)
    minus = lam/2*np.minimum(trace, 0)**2+G*np.sum(np.minimum(e, 0)**2, axis=-1)
    dev = 2*(e-trace[..., None]/3)
    drained = G/2*np.sum(np.expm1(dev)-dev, axis=-1)+K/2*trace**2
    g = -degradation*np.expm1(np.log((degradation-1)/degradation)*(1-damage)**2)
    split = g*plus+minus; spectral = plus+minus
    elastic = np.where(spectral < 1e-24*(K+G), split,
                       drained*split/np.where(spectral == 0, 1., spectral))
    spatial = np.linalg.solve(np.swapaxes(F, -1, -2), gradient[..., None])[..., 0]
    h = Gc/2*(damage*damage/ell+ell*np.sum(spatial*spatial, axis=-1))
    chi = damage*damage*(3-2*damage)
    c = (phi0-K/Ks)/Ks*(1-chi); x = K/Ks*(1-chi)
    target = x*np.log(J); b = c*(pressure+h)
    r0 = np.exp(target/phi0); argument = b*r0/phi0
    assert np.all(argument > -1/np.e)
    W = lambertw(argument)
    assert np.all(abs(W.imag) < 1e-12)
    ratio = np.divide(W.real, argument, out=np.ones_like(argument), where=argument != 0)
    r = r0*ratio
    assert np.all(r > 0) and np.all(phi0+b*r > 0)
    energy = elastic+c*(pressure+h)**2*r*r/2+phi0*r*h
    water = J-phi0*r
    return dict(energy=energy, potential=energy-pressure*water,
                water_volume=water, J=J, pore_fraction=water/J, mineral_volume=r,
                mineral_residual=phi0*np.log(r)+b*r-target)
