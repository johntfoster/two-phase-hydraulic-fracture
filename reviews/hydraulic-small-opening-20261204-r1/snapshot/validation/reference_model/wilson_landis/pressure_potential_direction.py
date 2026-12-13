"""Envelope derivative of the single-solid pressure-bath potential.

Equation traces: ct-constituent-energy, ct-mineral-pressure-residual,
active-constituent-piola and active-constituent-damage-force. The mineral
volume is stationary, so its implicit derivative cancels from the pressure
potential derivative. This is independent of the compiled AD residual.
"""
import numpy as np
from batched_pressure_potential import evaluate


def directional(F, damage, gradient, pressure, data, dF, ddamage, dgradient):
    state=evaluate(F,damage,gradient,pressure,data)
    F=np.asarray(F,float);dF=np.asarray(dF,float)
    damage=np.asarray(damage,float);ddamage=np.asarray(ddamage,float)
    gradient=np.asarray(gradient,float);dgradient=np.asarray(dgradient,float)
    G,K,Ks,phi0,ell,Gc,shape=[float(getattr(data,k)[0])
        for k in ['G','K','Ks','phi0','ell','Gc','shape']]
    C=np.swapaxes(F,-1,-2)@F
    values,vectors=np.linalg.eigh(C)
    dC=np.swapaxes(dF,-1,-2)@F+np.swapaxes(F,-1,-2)@dF
    # The diagonal in the principal basis gives the spectral directional rate,
    # including repeated eigenvalues through their invariant summed terms.
    principal=np.swapaxes(vectors,-1,-2)@dC@vectors
    de=.5*np.diagonal(principal,axis1=-2,axis2=-1)/values
    e=.5*np.log(values);trace=np.sum(e,axis=-1);dtrace=np.sum(de,axis=-1)
    lam=K-2*G/3
    plus=lam/2*np.maximum(trace,0)**2+G*np.sum(np.maximum(e,0)**2,axis=-1)
    minus=lam/2*np.minimum(trace,0)**2+G*np.sum(np.minimum(e,0)**2,axis=-1)
    dplus=lam*np.maximum(trace,0)*dtrace+2*G*np.sum(np.maximum(e,0)*de,axis=-1)
    dminus=lam*np.minimum(trace,0)*dtrace+2*G*np.sum(np.minimum(e,0)*de,axis=-1)
    dev=2*(e-trace[...,None]/3)
    drained=G/2*np.sum(np.expm1(dev)-dev,axis=-1)+K/2*trace**2
    ddrained=G*np.sum(np.expm1(dev)*(de-dtrace[...,None]/3),axis=-1)+K*trace*dtrace
    logshape=np.log((shape-1)/shape)
    g=-shape*np.expm1(logshape*(1-damage)**2)
    dg=2*shape*logshape*(1-damage)*np.exp(logshape*(1-damage)**2)*ddamage
    numerator=g*plus+minus;dnumerator=dg*plus+g*dplus+dminus
    denominator=plus+minus;ddenominator=dplus+dminus
    safe=np.where(denominator==0,1.,denominator)
    delastic=ddrained*numerator/safe+drained*(dnumerator-numerator*ddenominator/safe)/safe
    delastic=np.where(denominator<1e-24*(K+G),dnumerator,delastic)
    spatial=np.linalg.solve(np.swapaxes(F,-1,-2),gradient[...,None])[...,0]
    d_spatial=np.linalg.solve(np.swapaxes(F,-1,-2),
        (dgradient-(np.swapaxes(dF,-1,-2)@spatial[...,None])[...,0])[...,None])[...,0]
    h=Gc/2*(damage**2/ell+ell*np.sum(spatial**2,axis=-1))
    dh=Gc*(damage*ddamage/ell+ell*np.sum(spatial*d_spatial,axis=-1))
    chi=damage**2*(3-2*damage);dchi=6*damage*(1-damage)*ddamage
    x=K/Ks*(1-chi);dx=-K/Ks*dchi
    dc=-(phi0-K/Ks)/Ks*dchi
    r=state['mineral_volume'];J=state['J']
    # r is held fixed in the partial derivative. The mineral equation converts
    # the logarithmic penalty coefficient into (p+h)r without a singular 1/c.
    return (delastic+(pressure+h)*r*(dx*np.log(J)+x*dtrace)
            -.5*(pressure+h)**2*r*r*dc+phi0*r*dh-pressure*J*dtrace)
