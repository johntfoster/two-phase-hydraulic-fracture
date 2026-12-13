"""Independent pressure-bath potential evaluated from the displacement gradient.

Trace the same finite energy and mineral root as the F-based references.
Use C-I=H+H.T+H.T@H, log1p and the exponential remainder to retain small
strains. H is a numerical primitive, not a constitutive approximation.
"""
import numpy as np
from scipy.special import lambertw


def exponential_remainder(x):
    x=np.asarray(x,float)
    term=x*x/2;series=term.copy()
    for k in range(3,19):
        term=term*x/k;series=series+term
    return np.where(abs(x)<.125,series,np.expm1(x)-x)


def evaluate(H,damage,gradient,pressure,data,beta_s=0.):
    assert data.mass is None and data.phi0[1]==0 and np.all(data.fluid_bulk==0)
    assert data.capillary_offset==data.capillary_curvature==0 and beta_s>=0
    H=np.asarray(H,float);assert H.shape[-2:]==(3,3)
    shape=H.shape[:-2];damage=np.broadcast_to(np.asarray(damage,float),shape)
    pressure=np.broadcast_to(np.asarray(pressure,float),shape)
    gradient=np.broadcast_to(np.asarray(gradient,float),shape+(3,))
    F=np.eye(3)+H;inverse=np.linalg.inv(F)
    shifted=H+np.swapaxes(H,-1,-2)+np.swapaxes(H,-1,-2)@H
    values,vectors=np.linalg.eigh(shifted);assert np.all(values>-1)
    e=.5*np.log1p(values);trace=np.sum(e,axis=-1)
    minors=sum(H[...,i,i]*H[...,j,j]-H[...,i,j]*H[...,j,i] for i,j in [(0,1),(0,2),(1,2)])
    increment=np.trace(H,axis1=-2,axis2=-1)+minors+np.linalg.det(H)
    assert np.all(increment>-1)
    logJ=np.log1p(increment);J=np.exp(logJ)
    G,K,Ks,phi0,ell,Gc,shape_parameter=[float(getattr(data,k)[0]) for k in ['G','K','Ks','phi0','ell','Gc','shape']]
    assert G>0 and K>=2*G/3 and Ks>K/phi0 and 0<phi0<1
    lam=K-2*G/3
    plus=lam/2*np.maximum(trace,0)**2+G*np.sum(np.maximum(e,0)**2,axis=-1)
    minus=lam/2*np.minimum(trace,0)**2+G*np.sum(np.minimum(e,0)**2,axis=-1)
    dev=2*(e-trace[...,None]/3)
    drained=G/2*np.sum(exponential_remainder(dev),axis=-1)+K/2*trace*trace
    logarithm=np.log((shape_parameter-1)/shape_parameter)
    g=-shape_parameter*np.expm1(logarithm*(1-damage)**2)
    numerator=g*plus+minus;denominator=plus+minus
    safe=np.where(denominator==0,1.,denominator)
    elastic=np.where(denominator<1e-24*(K+G),numerator,drained*numerator/safe)
    spatial=np.einsum('...ji,...j->...i',inverse,gradient)
    h=Gc/2*(damage*damage/ell+ell*np.sum(spatial*spatial,axis=-1))
    chi=damage*damage*(3-2*damage);c0=(phi0-K/Ks)/Ks
    coefficient=c0*(1-chi)+phi0*beta_s*chi;x=K/Ks*(1-chi)
    target=x*logJ/phi0;argument=coefficient*(pressure+h)*np.exp(target)/phi0
    assert np.all(argument>-1/np.e)
    W=lambertw(argument);assert np.all(abs(W.imag)<1e-12)
    z=target-W.real;r=np.exp(z)
    assert np.all(phi0+coefficient*(pressure+h)*r>0)
    energy=elastic+coefficient*(pressure+h)**2*r*r/2+phi0*r*h
    water=(1-phi0)+np.expm1(logJ)-phi0*np.expm1(z)
    return dict(energy=energy,potential=energy-pressure*water,water_volume=water,
        J=J,logJ=logJ,pore_fraction=water/J,mineral_volume=r,log_mineral_volume=z,
        mineral_residual=phi0*z+coefficient*(pressure+h)*r-x*logJ,
        F=F,inverse=inverse,e=e,eigenvalues=1+values,eigenvectors=vectors,
        trace=trace,plus=plus,minus=minus,dev=dev,drained=drained,g=g,
        numerator=numerator,denominator=denominator,spatial=spatial,h=h,
        coefficient=coefficient,x=x,c0=c0)


def directional(H,damage,gradient,pressure,data,dH,ddamage,dgradient,beta_s=0.):
    state=evaluate(H,damage,gradient,pressure,data,beta_s)
    dH=np.asarray(dH,float);ddamage=np.asarray(ddamage,float);dgradient=np.asarray(dgradient,float)
    G,K,Ks,phi0,ell,Gc,shape=[float(getattr(data,k)[0]) for k in ['G','K','Ks','phi0','ell','Gc','shape']]
    F=state['F'];Q=state['eigenvectors'];e=state['e'];trace=state['trace']
    dC=np.swapaxes(dH,-1,-2)@F+np.swapaxes(F,-1,-2)@dH
    principal=np.swapaxes(Q,-1,-2)@dC@Q
    de=.5*np.diagonal(principal,axis1=-2,axis2=-1)/state['eigenvalues'];dtrace=np.sum(de,axis=-1)
    lam=K-2*G/3
    dplus=lam*np.maximum(trace,0)*dtrace+2*G*np.sum(np.maximum(e,0)*de,axis=-1)
    dminus=lam*np.minimum(trace,0)*dtrace+2*G*np.sum(np.minimum(e,0)*de,axis=-1)
    ddrained=G*np.sum(np.expm1(state['dev'])*(de-dtrace[...,None]/3),axis=-1)+K*trace*dtrace
    logarithm=np.log((shape-1)/shape)
    dg=2*shape*logarithm*(1-np.asarray(damage))*np.exp(logarithm*(1-np.asarray(damage))**2)*ddamage
    dnumerator=dg*state['plus']+state['g']*dplus+dminus;ddenominator=dplus+dminus
    safe=np.where(state['denominator']==0,1.,state['denominator']);ratio=state['numerator']/safe
    delastic=ddrained*ratio+state['drained']*(dnumerator-ratio*ddenominator)/safe
    delastic=np.where(state['denominator']<1e-24*(K+G),dnumerator,delastic)
    inverse=state['inverse'];spatial=state['spatial'];r=state['mineral_volume']
    dlogJ=np.einsum('...ji,...ij->...',inverse,dH)
    d_spatial=np.einsum('...ji,...j->...i',inverse,
        dgradient-np.einsum('...ji,...j->...i',dH,spatial))
    dh=Gc*(np.asarray(damage)*ddamage/ell+ell*np.sum(spatial*d_spatial,axis=-1))
    dchi=6*np.asarray(damage)*(1-np.asarray(damage))*ddamage
    dx=-K/Ks*dchi;dc=(phi0*beta_s-state['c0'])*dchi
    return (delastic+(np.asarray(pressure)+state['h'])*r*(dx*state['logJ']+state['x']*dlogJ)
        -.5*(np.asarray(pressure)+state['h'])**2*r*r*dc+phi0*r*dh
        -np.asarray(pressure)*state['J']*dlogJ)
