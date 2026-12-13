"""Independent implicit mineral-root gradients on affine reference rectangles.

Traces: ct-native-wl-mineral-equilibrium, active-constituent-fractions and
ct-flow-relative-gradient. Differentiate the pressure-connected scalar root;
no spatial finite-difference length is introduced.
"""
import numpy as np
from scipy.special import lambertw


def fractions_and_gradient(F, damage, gradient, pressure, saturation, F_gradient,
                           damage_hessian, pressure_gradient, saturation_gradient, data):
    assert data.phi0[1] == 0 and data.mass is None
    phi0 = float(data.phi0[0]); a = float(data.K[0]/data.Ks[0]); b = (phi0-a)/float(data.Ks[0])
    ell = float(data.ell[0]); Gc = float(data.Gc[0])
    F = np.asarray(F); inverse = np.linalg.inv(F); J = np.linalg.det(F); assert np.all(J > 0)
    d = np.asarray(damage); S = np.asarray(saturation); gradient = np.asarray(gradient)
    z = np.einsum('...ji,...j->...i', inverse, gradient)
    dz = np.einsum('...ji,...jk->...ik', inverse,
        np.asarray(damage_hessian)-np.einsum('...ijk,...i->...jk', F_gradient, z))
    h = Gc/2*(d*d/ell+ell*np.sum(z*z, axis=-1))
    grad_h = (Gc*d/ell)[...,None]*gradient+Gc*ell*np.einsum('...i,...ik->...k', z, dz)
    c = 1-d*d*(3-2*d); grad_c = (-6*d*(1-d))[...,None]*gradient
    pE = pressure-data.capillary_offset+data.capillary_curvature*S*S/2
    grad_pE = pressure_gradient+(data.capillary_curvature*S)[...,None]*saturation_gradient
    logJ = np.log(J); grad_logJ = np.einsum('...ji,...ijk->...k', inverse, F_gradient)
    r0 = np.exp(a*c*logJ/phi0); argument = b*c*(pE+h)*r0/phi0
    assert np.all(argument > -1/np.e)
    W = lambertw(argument); assert np.all(abs(W.imag) < 1e-12)
    ratio = np.divide(W.real, argument, out=np.ones_like(argument), where=argument != 0)
    r = r0*ratio; tangent = phi0/r+b*c*(pE+h); assert np.all(tangent > 0)
    fixed_root_gradient = (-a*logJ+b*(pE+h)*r)[...,None]*grad_c-(a*c)[...,None]*grad_logJ
    fixed_root_gradient += (b*c*r)[...,None]*(grad_pE+grad_h)
    grad_r = -fixed_root_gradient/tangent[...,None]
    pore = 1-phi0*r/J
    grad_pore = -(phi0/J)[...,None]*(grad_r-r[...,None]*grad_logJ)
    fractions = np.stack([pore*S,pore*(1-S)],axis=-1)
    gradients = np.stack([S[...,None]*grad_pore+pore[...,None]*saturation_gradient,
                          (1-S)[...,None]*grad_pore-pore[...,None]*saturation_gradient],axis=-2)
    return dict(fractions=fractions,reference_fraction_gradient=gradients,
        spatial_fraction_gradient=np.einsum('...fi,...ij->...fj',gradients,inverse),
        mineral_volume=r,mineral_residual=phi0*np.log(r)-a*c*logJ+b*c*(pE+h)*r)


def rectangle_shape_hessians(xi, eta, width, height):
    """Q2 displacement and Q1 damage Hessians in reference coordinates."""
    def polynomial(t):
        return np.array([t*(t-1)/2,1-t*t,t*(t+1)/2]),np.array([t-.5,-2*t,t+.5])
    lx,dx=polynomial(xi);ly,dy=polynomial(eta);second=np.array([1.,-2.,1.])
    ix=np.array([0,2,2,0,1,2,1,0,1]);iy=np.array([0,0,2,2,0,1,2,1,1])
    width,height=np.broadcast_arrays(width,height);shape=width.shape
    H=np.zeros(shape+(9,3,3));Hd=np.zeros(shape+(4,3,3))
    H[...,0,0]=second[ix]*ly[iy]*(2/width)[...,None]**2
    H[...,1,1]=lx[ix]*second[iy]*(2/height)[...,None]**2
    H[...,0,1]=H[...,1,0]=dx[ix]*dy[iy]*(4/(width*height))[...,None]
    Hd[...,0,1]=Hd[...,1,0]=np.array([1.,-1.,1.,-1.])/(width*height)[...,None]
    return H,Hd
