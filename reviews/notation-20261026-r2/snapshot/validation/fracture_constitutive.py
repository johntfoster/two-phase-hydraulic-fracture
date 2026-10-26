#!/usr/bin/env python3
"""Four-phase constitutive witness; nondimensional illustrative parameters.

C=0 specialization of compressible-energy-compatibility-audit C5/C10.
Independent variables are F, current reference masses m, current fractions phi,
damage d and reference damage gradient q. All four phases are compressible;
only A/B store skeletal and brittle fracture energy. No PDE solver is defined.
"""
from dataclasses import dataclass
import numpy as np

R0 = np.array([2., 3., .8, 1.2])
KG = np.array([10., 12., 4., 8.])
MU = np.array([1.4, .9])
BULK = np.array([2.6, 1.8])


@dataclass
class State:
    F: np.ndarray
    m: np.ndarray
    phi: np.ndarray
    d: float
    q: np.ndarray


def validate(s):
    if np.linalg.det(s.F) <= 0 or np.any(s.m <= 0) or np.any(s.phi <= 0):
        raise ValueError('Positive J, active masses and phase fractions required')
    if not 0 <= s.d <= 1:
        raise ValueError('Damage must lie in [0,1]')
    # Fraction closure is imposed by the mixture equations, not this extended
    # constitutive chart: independent fraction derivatives need off-closure states.


def laws(model, d, zeta):
    """Return g,g_d,g_zeta,Gc,Gc_zeta,ell,ell_zeta for two solids."""
    if model == 'I':
        kap = np.array([.015, .025])
        kp = np.zeros(2)
        G = np.array([.7, 1.1]); Gp = np.zeros(2)
        ell = np.array([.18, .27]); ellp = np.zeros(2)
    elif model == 'II':
        kap = np.full(2, .02 + .01*zeta); kp = np.full(2, .01)
        G = np.full(2, .7 + .4*zeta + .15*zeta*(1-zeta))
        Gp = np.full(2, .55-.3*zeta)
        ell = np.full(2, .18+.09*zeta); ellp = np.full(2, .09)
    else:
        raise ValueError(model)
    g = kap+(1-kap)*(1-d)**2
    gd = -2*(1-kap)*(1-d)
    gz = kp*(1-(1-d)**2)
    return g, gd, gz, G, Gp, ell, ellp


def capillary(phi):
    """qcap=phi_fluid*gamma, homogeneous of degree one in fluid fractions."""
    a,b = phi[2:]; t=a+b
    value=.3*t+.8*a*b/t
    gradient=np.array([0.,0.,.3+.8*b*b/t**2,.3+.8*a*a/t**2])
    return value, gradient


def terms(F, r, phi, d, q, model, zeta=None):
    """Phase specific energies and analytic intermediate constitutive terms."""
    J=np.linalg.det(F); inv=np.linalg.inv(F); invT=inv.T
    if zeta is None:
        zeta=phi[1]*r[1]/(phi[0]*r[0]+phi[1]*r[1])
    z=invT@q; e=np.log(J); I1=np.sum(F*F)
    W=MU*(J**(-2/3)*I1-3)/2+BULK*e*e/2
    WF=np.array([mu*J**(-2/3)*(F-I1*invT/3)+k*e*invT
                 for mu,k in zip(MU,BULK)])
    x=r/R0; p0=KG*(x-1)
    base=KG*(np.log(x)+1/x-1)/R0
    g,gd,gz,G,Gp,ell,ellp=laws(model,d,zeta)
    gamma=d*d/(2*ell)+ell*np.dot(z,z)/2
    h=G*gamma
    hzeta=Gp*gamma+G*ellp*(-d*d/(2*ell*ell)+np.dot(z,z)/2)
    hd=G*d/ell; hz=G[:,None]*ell[:,None]*z
    w=base.copy(); w[:2]+=g*W/R0[:2]
    psi=w.copy(); psi[:2]+=h/r[:2]
    return dict(J=J,inv=inv,invT=invT,z=z,zeta=zeta,r=r,x=x,W=W,WF=WF,
                p0=p0,g=g,gd=gd,gz=gz,h=h,hzeta=hzeta,hd=hd,hz=hz,w=w,psi=psi)


def energy(s,model):
    validate(s)
    J=np.linalg.det(s.F); r=s.m/(J*s.phi)
    t=terms(s.F,r,s.phi,s.d,s.q,model)
    return float(s.m@t['psi']+J*capillary(s.phi)[0])


def derivatives(s,model):
    """Analytic gradient of the complete reduced reference energy E0."""
    validate(s)
    J=np.linalg.det(s.F); r=s.m/(J*s.phi)
    t=terms(s.F,r,s.phi,s.d,s.q,model)
    qcap,gamm=capillary(s.phi)
    Kz=float(np.dot(s.m[:2],t['gz']*t['W']/R0[:2])+J*np.dot(s.phi[:2],t['hzeta']))
    Zm=np.array([-t['zeta'],1-t['zeta'],0.,0.])/(s.m[0]+s.m[1])
    h=np.r_[t['h'],0.,0.]
    xi=np.sum(s.phi[:2,None]*t['hz'],axis=0)
    iso=np.dot(s.phi,h-t['p0'])+qcap
    P=np.einsum('s,sij->ij',s.m[:2]*t['g']/R0[:2],t['WF'])
    P+=J*(iso*np.eye(3)-np.outer(t['z'],xi))@t['invT']
    mu=t['w']+t['p0']/r+Kz*Zm
    fraction=J*(-t['p0']+h+gamm)
    damage=np.dot(s.m[:2],t['gd']*t['W']/R0[:2])+J*np.dot(s.phi[:2],t['hd'])
    micro=J*t['inv']@xi
    return dict(F=P,m=mu,phi=fraction,d=damage,q=micro,Kz=Kz,Zm=Zm,xi=xi,**t)


def action_energy(F,m,r,phi,d,q,model):
    """Off-constraint action storage, transported m held independently fixed.

    zeta is the primitive phi*r ratio, not the transported m ratio. At the
    physical state m=J*phi*r these charts agree in value, not in partials.
    """
    t=terms(F,r,phi,d,q,model)
    return float(m@t['psi']+t['J']*capillary(phi)[0])


def primitive_derivatives(s,model):
    """Off-constraint partials evaluated on m=J*phi*r; J held fixed."""
    a=derivatives(s,model); J=a['J']; r=a['r']; rho=s.phi*r
    K=a['Kz']/J; Z=J*a['Zm']
    h=np.r_[a['h'],0.,0.]
    Hr=s.phi*(a['p0']-h)/r+s.phi*K*Z
    Hp=r*K*Z
    pi=r*Hr
    gam=capillary(s.phi)[1]
    return dict(r=J*Hr,phi=J*(Hp+gam),pi=pi,
                fraction_multiplier=Hp-pi/s.phi+gam,
                mass_potential=a['psi']+pi/rho)


def damage_update(d,driving,dt,viscosity):
    """Projected local viscous step; not a spatial microforce solve."""
    if not (0 <= d <= 1 and dt > 0 and viscosity > 0):
        raise ValueError('Invalid damage state, time step or viscosity')
    return min(1.,d+dt*max(driving,0.)/viscosity)
