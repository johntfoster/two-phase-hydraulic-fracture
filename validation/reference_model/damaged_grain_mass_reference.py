"""Mass-only reconstruction using the independently qualified mineral root.

The current/reference fraction and fluid EOS are unchanged. This reader omits
elastic energy and its spectral decomposition, which a mass ledger does not
consume. The scalar unrelaxed-energy reader remains the independent control.
"""
import numpy as np
from damaged_grain_field_reference import mineral


def evaluate(F, damage, gradient, pw, saturation, data, beta_s):
    S = np.asarray(saturation)
    pE = pw-data.capillary_offset+data.capillary_curvature*S*S/2
    state = mineral(F, damage, gradient, pE, data, beta_s)
    J, r = state['J'], state['r']
    pore = 1-data.phi0[0]*r/J
    fractions = pore[..., None]*np.stack([S, 1-S], axis=-1)
    pressures = np.stack([pw+data.capillary_curvature*S, np.asarray(pw)], axis=-1)
    ratios = np.ones_like(pressures)
    np.divide(pressures, data.fluid_bulk, out=ratios,
              where=np.asarray(data.fluid_bulk) > 0)
    ratios = np.where(np.asarray(data.fluid_bulk) > 0, 1+ratios, 1.)
    assert np.all(ratios > 0), 'Nonpositive fluid density'
    return dict(J=J, r=r, pE=pE, pw=pw, pg=pressures[..., 0], pore=pore,
                fractions=fractions, masses=J[..., None]*fractions*data.rho0[2:]*ratios)
