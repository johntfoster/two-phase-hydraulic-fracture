"""Independent finite-compliance mineral fields and envelope work derivatives.

Traces ct-damaged-grain-compliance, ct-mineral-pressure-residual,
active-constituent-piola and active-constituent-damage-force. The spectral
drained derivative is reused unchanged; all mineral terms use explicit beta_s.
Old saved-field auditors remain unchanged.
"""
import copy
from pathlib import Path
import sys

import numpy as np
from scipy.special import lambertw

sys.path.insert(0, str(Path(__file__).resolve().parent/'wilson_landis'))
from pressure_potential_direction import directional as drained_reference_direction


def mineral(F, d, gradient, pressure, data, beta_s):
    assert data.phi0[1] == 0 and data.mass is None and np.isfinite(beta_s) and beta_s >= 0
    F = np.asarray(F); d = np.asarray(d); gradient = np.asarray(gradient)
    J = np.linalg.det(F); assert np.all(J > 0)
    inverse = np.linalg.inv(F)
    spatial = np.einsum('...ji,...j->...i', inverse, gradient)
    phi, a = float(data.phi0[0]), float(data.K[0]/data.Ks[0])
    c0 = (phi-a)/float(data.Ks[0]); chi = d*d*(3-2*d)
    C = c0*(1-chi)+phi*beta_s*chi
    x = a*(1-chi)
    h = data.Gc[0]/2*(d*d/data.ell[0]+data.ell[0]*np.sum(spatial*spatial, axis=-1))
    r0 = np.exp(x*np.log(J)/phi)
    argument = C*(pressure+h)*r0/phi
    assert np.all(argument > -1/np.e)
    W = lambertw(argument)
    assert np.all(np.isfinite(W)) and np.all(abs(W.imag) < 1e-12)
    ratio = np.divide(W.real, argument, out=np.ones_like(argument), where=argument != 0)
    r = r0*ratio
    tangent = phi/r+C*(pressure+h)
    assert np.all(r > 0) and np.all(tangent > 0)
    return dict(r=r, C=C, x=x, h=h, J=J, inverse=inverse, spatial=spatial, tangent=tangent,
                residual=phi*np.log(r)+C*(pressure+h)*r-x*np.log(J))


def directional(F, damage, gradient, pressure, data, dF, ddamage, dgradient, beta_s):
    F = np.asarray(F); damage = np.asarray(damage); gradient = np.asarray(gradient)
    dF = np.asarray(dF); ddamage = np.asarray(ddamage); dgradient = np.asarray(dgradient)
    state = mineral(F, damage, gradient, pressure, data, beta_s)
    # With p=Gc=0 the old verified envelope derivative is exactly the common
    # drained spectral derivative: its mineral/pressure terms all vanish.
    drained = copy.deepcopy(data)
    drained.Gc = np.zeros(2); drained.fluid_bulk = np.zeros(2)
    drained.capillary_offset = drained.capillary_curvature = 0.
    delastic = drained_reference_direction(F, damage, np.zeros_like(gradient),
                                           np.zeros_like(pressure), drained, dF, ddamage, np.zeros_like(dgradient))
    inverse = state['inverse']; spatial = state['spatial']; r = state['r']
    dlogJ = np.einsum('...ji,...ij->...', inverse, dF)
    d_spatial = np.einsum('...ji,...j->...i', inverse,
                         dgradient-np.einsum('...ji,...j->...i', dF, spatial))
    dh = data.Gc[0]*(damage*ddamage/data.ell[0]+data.ell[0]*np.sum(spatial*d_spatial, axis=-1))
    phi = data.phi0[0]; a = data.K[0]/data.Ks[0]; c0 = (phi-a)/data.Ks[0]
    dchi = 6*damage*(1-damage)*ddamage
    dx = -a*dchi; dC = (phi*beta_s-c0)*dchi
    load = pressure+state['h']
    return (delastic+load*r*(dx*np.log(state['J'])+state['x']*dlogJ)
            -.5*load*load*r*r*dC+phi*r*dh-pressure*state['J']*dlogJ)


def fractions_and_gradient(F, damage, gradient, pressure, saturation, F_gradient,
                           damage_hessian, pressure_gradient, saturation_gradient, data, beta_s):
    F = np.asarray(F); damage = np.asarray(damage); gradient = np.asarray(gradient)
    S = np.asarray(saturation)
    pE = pressure-data.capillary_offset+data.capillary_curvature*S*S/2
    state = mineral(F, damage, gradient, pE, data, beta_s)
    inverse, J, z, r = [state[n] for n in ['inverse', 'J', 'spatial', 'r']]
    dz = np.einsum('...ji,...jk->...ik', inverse,
                   np.asarray(damage_hessian)-np.einsum('...ijk,...i->...jk', F_gradient, z))
    grad_h = (data.Gc[0]*damage/data.ell[0])[..., None]*gradient
    grad_h += data.Gc[0]*data.ell[0]*np.einsum('...i,...ik->...k', z, dz)
    grad_pE = pressure_gradient+(data.capillary_curvature*S)[..., None]*saturation_gradient
    grad_logJ = np.einsum('...ji,...ijk->...k', inverse, F_gradient)
    phi = data.phi0[0]; a = data.K[0]/data.Ks[0]; c0 = (phi-a)/data.Ks[0]
    chi_d = 6*damage*(1-damage)
    C_d = (phi*beta_s-c0)*chi_d; x_d = -a*chi_d
    fixed_gradient = (C_d*(pE+state['h'])*r-x_d*np.log(J))[..., None]*gradient
    fixed_gradient += (state['C']*r)[..., None]*(grad_pE+grad_h)-state['x'][..., None]*grad_logJ
    grad_r = -fixed_gradient/state['tangent'][..., None]
    pore = 1-phi*r/J
    grad_pore = -(phi/J)[..., None]*(grad_r-r[..., None]*grad_logJ)
    fractions = np.stack([pore*S, pore*(1-S)], axis=-1)
    gradients = np.stack([S[..., None]*grad_pore+pore[..., None]*saturation_gradient,
                          (1-S)[..., None]*grad_pore-pore[..., None]*saturation_gradient], axis=-2)
    return dict(fractions=fractions, reference_fraction_gradient=gradients,
                spatial_fraction_gradient=np.einsum('...fi,...ij->...fj', gradients, inverse),
                mineral_volume=r, mineral_residual=state['residual'])
