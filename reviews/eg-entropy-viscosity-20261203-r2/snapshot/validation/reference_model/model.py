"""Independent scalar-energy reference for the sole active constituent model.

This NumPy/SciPy implementation evaluates energies and bracketed mineral
roots. Mechanical/crack forces used for comparison are scalar differences,
not a port of the compiled stress/tangent formulas.
"""
from dataclasses import dataclass, field
import numpy as np
from scipy.optimize import brentq

@dataclass
class Data:
    G: np.ndarray = field(default_factory=lambda: np.array([1.2, .8]))
    K: np.ndarray = field(default_factory=lambda: np.array([3., 2.]))
    Ks: np.ndarray = field(default_factory=lambda: np.array([30., 25.]))
    phi0: np.ndarray = field(default_factory=lambda: np.array([.4, .3]))
    rho0: np.ndarray = field(default_factory=lambda: np.array([2., 3., .8, 1.2]))
    fluid_bulk: np.ndarray = field(default_factory=lambda: np.array([4., 8.]))
    Gc: np.ndarray = field(default_factory=lambda: np.array([.04, .06]))
    ell: np.ndarray = field(default_factory=lambda: np.array([.6, .8]))
    shape: np.ndarray = field(default_factory=lambda: np.array([1.01, 1.02]))
    mass: np.ndarray | None = None
    capillary_offset: float = .05
    capillary_curvature: float = .2


def elastic(F, d, G, K, shape):
    e = .5*np.log(np.linalg.eigvalsh(F.T@F))
    tr = np.sum(e)
    lam = K-2*G/3
    plus = lam/2*max(tr,0)**2+G*np.sum(np.maximum(e,0)**2)
    minus = lam/2*min(tr,0)**2+G*np.sum(np.minimum(e,0)**2)
    dev = 2*(e-np.mean(e))
    drained = G/2*np.sum(np.expm1(dev)-dev)+K/2*tr**2
    g = -shape*np.expm1(np.log((shape-1)/shape)*(1-d)**2)
    if plus+minus < 1e-24*(G+K):
        return g*plus+minus
    return drained*(g*plus+minus)/(plus+minus)


def mineral_volume(phi, b, target):
    """Brent solve on the increasing pressure-connected mineral branch."""
    if b==0:
        return np.exp(target/phi)
    residual=lambda z:phi*z+b*np.exp(z)-target
    upper=np.log(-phi/b) if b<0 else max(1.,target/phi+1.)
    if b<0 and residual(upper)<=0:
        raise ValueError('No positive-tangent pressure-connected mineral root')
    lower=min(-1.,target/phi-1.)
    while residual(lower)>0:lower=2*lower-1
    return np.exp(brentq(residual,lower,upper,xtol=5e-15))


def evaluate(F, d, q, pw, S, data=None):
    data = data or Data()
    J = np.linalg.det(F)
    spatial = np.linalg.solve(F.T,q)
    gamma_w = data.capillary_offset-data.capillary_curvature*S*S/2
    pE = pw-gamma_w
    pg = pw+data.capillary_curvature*S
    energy = 0.
    potential = -J*pE
    solid_phi = np.zeros(2)
    masses_solid = data.phi0*data.rho0[:2] if data.mass is None else data.mass
    volumes = np.ones(2)
    for s in range(2):
        phi0 = data.phi0[s]
        if phi0 == 0 or masses_solid[s] == 0: continue
        h = data.Gc[s]/2*(d*d/data.ell[s]+data.ell[s]*np.dot(spatial,spatial))
        chi = d*d*(3-2*d)
        c = (phi0-data.K[s]/data.Ks[s])/data.Ks[s]*(1-chi)
        x = data.K[s]/data.Ks[s]*(1-chi)
        r = mineral_volume(phi0,c*(pE+h),x*np.log(J))
        volumes[s] = r
        solid_phi[s] = masses_solid[s]*r/(J*data.rho0[s])
        factor = masses_solid[s]/(phi0*data.rho0[s])
        bulk = elastic(F,d,data.G[s],data.K[s],data.shape[s])+c*(pE+h)**2*r*r/2
        free = factor*(bulk+phi0*r*h)
        energy += free
        potential += free+J*solid_phi[s]*pE
    pore = 1-np.sum(solid_phi)
    fractions = pore*np.array([S,1-S])
    pressures = np.array([pg,pw])
    ratios = np.ones(2)
    for f in range(2):
        if data.fluid_bulk[f] > 0:
            ratios[f] += pressures[f]/data.fluid_bulk[f]
            energy += J*fractions[f]*ratios[f]*data.fluid_bulk[f]*(np.log(ratios[f])+1/ratios[f]-1)
    energy += J*pore*(data.capillary_offset+data.capillary_curvature*S*S/2)
    masses = J*fractions*data.rho0[2:]*ratios
    return dict(energy=energy,potential=potential,solid_phi=solid_phi,volumes=volumes,
                fractions=fractions,masses=masses,pE=pE,pg=pg,pw=pw)


def properties(F, d, q, pw, S, data=None):
    data = data or Data()
    state = evaluate(F,d,q,pw,S,data)
    result = dict(fracture_J=np.linalg.det(F),fracture_reference_energy=state['energy'],
                  fracture_gas_fraction=state['fractions'][0],fracture_water_fraction=state['fractions'][1],
                  fracture_gas_reference_mass=state['masses'][0],fracture_water_reference_mass=state['masses'][1],
                  fracture_equivalent_pressure=state['pE'],fracture_pressure_g=state['pg'],fracture_pressure_w=pw)
    g=-data.shape*np.expm1(np.log((data.shape-1)/data.shape)*(1-d)**2)
    masses=data.phi0*data.rho0[:2] if data.mass is None else data.mass
    weights=np.zeros(2)
    selected=data.phi0>0
    weights[selected]=data.G[selected]*masses[selected]/(data.phi0[selected]*data.rho0[:2][selected])
    result['fracture_drag_weight']=float(np.dot(weights,g)/weights.sum()) if weights.sum()>0 else 0.
    result['fracture_shear_weight']=1-result['fracture_drag_weight']
    for i,suffix in enumerate(('A','B')):
        result['fracture_solid_fraction_'+suffix]=state['solid_phi'][i]
        result['fracture_mineral_volume_'+suffix]=state['volumes'][i]
    for i in range(3):
        for j in range(3):
            step = np.zeros((3,3));step[i,j]=1e-6
            result[f'fracture_P{i}{j}']=(evaluate(F+step,d,q,pw,S,data)['potential']-
                                       evaluate(F-step,d,q,pw,S,data)['potential'])/2e-6
    if 0<d<1:
        force=(evaluate(F,d+1e-6,q,pw,S,data)['potential']-
               evaluate(F,d-1e-6,q,pw,S,data)['potential'])/2e-6
    else:
        direction = 1 if d==0 else -1
        force=(evaluate(F,d+direction*1e-7,q,pw,S,data)['potential']-state['potential'])/(direction*1e-7)
    result['fracture_damage_force']=force
    return result
