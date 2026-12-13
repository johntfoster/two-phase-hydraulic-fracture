"""Batched independent energy with bracketed mineral roots.

Evaluate the same one-solid energy as damaged_grain_reference.py. The
increasing log-volume branch is bracketed independently of Lambert W.
No compiled material, stress, tangent or fraction-gradient formulas enter.
"""
import numpy as np


def mineral_volume(phi, coefficient, target):
    b, target = np.broadcast_arrays(np.asarray(coefficient, float), np.asarray(target, float))
    assert phi > 0 and np.all(np.isfinite(b)) and np.all(np.isfinite(target))
    analytic = target/phi
    negative = b < 0
    upper = np.maximum(1., analytic+1.)
    upper = np.where(negative, np.log(-phi/np.where(negative, b, -1.)), upper)
    residual = lambda z: phi*z+b*np.exp(z)-target
    assert np.all(residual(upper)[negative] > 0), 'No increasing pressure-connected mineral root.'
    lower = np.minimum(-1., analytic-1.)
    for _ in range(1024):
        unbracketed = residual(lower) > 0
        if not np.any(unbracketed):
            break
        lower = np.where(unbracketed, 2*lower-1., lower)
    else:
        raise ValueError('Unable to bracket mineral volume.')
    for _ in range(256):
        midpoint = (lower+upper)/2
        value = residual(midpoint)
        left = value <= 0
        lower = np.where(left, midpoint, lower)
        upper = np.where(left, upper, midpoint)
        tolerance = 5e-15+4*np.finfo(float).eps*np.maximum(abs(lower), abs(upper))
        if np.all(upper-lower <= tolerance):
            break
    else:
        raise ValueError('Mineral-volume bracket did not converge.')
    r = np.exp(np.where(b == 0, analytic, (lower+upper)/2))
    assert np.all(r > 0) and np.all(phi+b*r > 0)
    return r


def evaluate(F, damage, gradient, pw, saturation, data, beta_s, include_energy=True):
    assert data.phi0[1] == 0 and data.mass is None and np.isfinite(beta_s) and beta_s >= 0
    F = np.asarray(F, float)
    shape = F.shape[:-2]
    assert F.shape[-2:] == (3, 3)
    d, pw, S = [np.broadcast_to(np.asarray(value, float), shape) for value in [damage, pw, saturation]]
    q = np.broadcast_to(np.asarray(gradient, float), shape+(3,))
    phi, G, K, Ks, Gc, ell, degradation = [float(getattr(data, key)[0]) for key in
        ['phi0', 'G', 'K', 'Ks', 'Gc', 'ell', 'shape']]
    J = np.linalg.det(F)
    assert np.all(J > 0)
    spatial = np.linalg.solve(np.swapaxes(F, -1, -2), q[..., None])[..., 0]
    h = Gc/2*(d*d/ell+ell*np.sum(spatial*spatial, axis=-1))
    pE = pw-data.capillary_offset+data.capillary_curvature*S*S/2
    pg = pw+data.capillary_curvature*S
    chi = d*d*(3-2*d)
    C = (phi-K/Ks)/Ks*(1-chi)+phi*beta_s*chi
    x = K/Ks*(1-chi)
    target = x*np.log(J)
    r = mineral_volume(phi, C*(pE+h), target)
    pore = 1-phi*r/J
    fractions = pore[..., None]*np.stack([S, 1-S], axis=-1)
    pressures = np.stack([pg, pw], axis=-1)
    bulk = np.asarray(data.fluid_bulk)
    ratios = np.ones_like(pressures)
    np.divide(pressures, bulk, out=ratios, where=bulk > 0)
    ratios = np.where(bulk > 0, 1+ratios, 1.)
    assert np.all(ratios > 0), 'Nonpositive fluid density.'
    result = dict(J=J, r=r, C=C, h=h, pE=pE, pg=pg, pw=pw,
        solid_fraction=phi*r/J, pore=pore, fractions=fractions,
        masses=J[..., None]*fractions*data.rho0[2:]*ratios)
    if not include_energy:
        return result
    eigenvalues = np.linalg.eigvalsh(np.swapaxes(F, -1, -2)@F)
    assert np.all(eigenvalues > 0)
    e = .5*np.log(eigenvalues)
    trace = np.sum(e, axis=-1)
    lam = K-2*G/3
    plus = lam/2*np.maximum(trace, 0)**2+G*np.sum(np.maximum(e, 0)**2, axis=-1)
    minus = lam/2*np.minimum(trace, 0)**2+G*np.sum(np.minimum(e, 0)**2, axis=-1)
    deviator = 2*(e-trace[..., None]/3)
    drained = G/2*np.sum(np.expm1(deviator)-deviator, axis=-1)+K/2*trace**2
    g = -degradation*np.expm1(np.log((degradation-1)/degradation)*(1-d)**2)
    split = g*plus+minus
    spectral = plus+minus
    elastic = np.where(spectral < 1e-24*(G+K), split,
        drained*split/np.where(spectral == 0, 1., spectral))
    A = target-phi*np.log(r)
    assert np.all(A[C == 0] == 0), 'Constrained zero-compliance mineral root.'
    penalty = np.divide(A*A, 2*C, out=np.zeros_like(C), where=C != 0)
    solid = elastic+penalty+phi*r*h
    potential = solid+phi*pE*r-J*pE
    fluid = J[..., None]*fractions*ratios*bulk*(np.log(ratios)+1/ratios-1)
    energy = solid+np.sum(fluid, axis=-1)+J*pore*(data.capillary_offset+data.capillary_curvature*S*S/2)
    result.update(energy=energy, potential=potential)
    return result
