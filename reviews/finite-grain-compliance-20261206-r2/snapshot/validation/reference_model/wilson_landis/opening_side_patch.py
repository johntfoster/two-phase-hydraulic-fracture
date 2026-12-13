"""Two-dimensional intact-side background fits for objective opening diagnostics.

A fit is a candidate extrapolation, not physical-side acceptance. Full background
reference gradients permit excess-strain measurements under affine shear and
finite rigid rotation. Damage-band width and phase flow never define aperture.
"""
import numpy as np
from opening_geometry import MeasurementError,unit


def polynomial(x,y,degree):
    x,y=np.broadcast_arrays(x,y)
    value=np.stack([np.ones_like(x),x,y],axis=-1)
    dx=np.stack([np.zeros_like(x),np.ones_like(x),np.zeros_like(x)],axis=-1)
    dy=np.stack([np.zeros_like(x),np.zeros_like(x),np.ones_like(x)],axis=-1)
    if degree==2:
        value=np.concatenate([value,np.stack([x*x,x*y,y*y],axis=-1)],axis=-1)
        dx=np.concatenate([dx,np.stack([2*x,y,np.zeros_like(x)],axis=-1)],axis=-1)
        dy=np.concatenate([dy,np.stack([np.zeros_like(x),x,2*y],axis=-1)],axis=-1)
    return value,dx,dy


def fit_patches(points,displacement,damage,center,reference_normal,current_normal,
                normal_window,tangent_half_width,degree=2,damage_threshold=.05):
    X=np.asarray(points,float);u=np.asarray(displacement,float);d=np.asarray(damage,float)
    center=np.asarray(center,float);N=unit(reference_normal);T=np.array([N[1],-N[0]])
    n=unit(current_normal);lo,hi=map(float,normal_window);width=float(tangent_half_width)
    if X.ndim!=2 or X.shape[1]!=2 or u.shape!=X.shape or d.shape!=(len(X),) or center.shape!=(2,):
        raise MeasurementError('Invalid intact-patch arrays.')
    if not all(np.all(np.isfinite(v)) for v in [X,u,d,center]) or degree not in [1,2] or not 0<=lo<hi or width<=0 or not 0<=damage_threshold<1:
        raise MeasurementError('Invalid intact-patch values or controls.')
    x=(X-center)@T/width;y=(X-center)@N/hi
    design=polynomial(x,y,degree)[0];sides={}
    for name,sign in [('minus',-1),('plus',1)]:
        selected=(abs(x)<=1+1e-12)&(sign*y*hi>=lo)&(sign*y<=1+1e-12)&(sign*y>0)&(d<=damage_threshold)
        if np.count_nonzero(selected)<design.shape[1]+2:
            raise MeasurementError('Insufficient intact patch samples on '+name+' side.')
        coefficient,_,rank,singular=np.linalg.lstsq(design[selected],u[selected],rcond=None)
        if rank!=design.shape[1] or singular[0]/singular[-1]>1e10:
            raise MeasurementError('Ill-conditioned intact patch on '+name+' side.')
        sides[name]=dict(trace=coefficient[0].tolist(),coefficients=coefficient.tolist(),
                         samples=int(np.count_nonzero(selected)),condition=float(singular[0]/singular[-1]),
                         maximum_fit_residual=float(np.max(np.linalg.norm(design[selected]@coefficient-u[selected],axis=1))))
    opening=float(n@(np.array(sides['plus']['trace'])-sides['minus']['trace']))
    return dict(center=center.tolist(),reference_normal=N.tolist(),current_normal=n.tolist(),
                tangent_half_width=width,normal_window=[lo,hi],degree=degree,damage_threshold=damage_threshold,
                sides=sides,opening=opening,status='positive_candidate' if opening>0 else 'closed_or_negative',
                physical_side_identification_accepted=False)


def background(fit,point,side):
    """Return fitted displacement and its full reference gradient at a point."""
    N=np.array(fit['reference_normal']);T=np.array([N[1],-N[0]])
    offset=np.asarray(point,float)-fit['center'];width=fit['tangent_half_width'];height=fit['normal_window'][1]
    value,dx,dy=polynomial(offset@T/width,offset@N/height,fit['degree'])
    coefficient=np.array(fit['sides'][side]['coefficients'])
    gradient=np.outer(dx@coefficient/width,T)+np.outer(dy@coefficient/height,N)
    return value@coefficient,gradient


def excess_normal_gradient(F,background_gradient,current_normal):
    """Current-length density of displacement beyond the fitted background.

    n . [(F-I)-Grad_X u_bg] F^-1 n. Subtract the background in reference
    configuration before converting to the current section derivative.
    """
    F=np.asarray(F,float);B=np.asarray(background_gradient,float);n=unit(current_normal)
    if F.shape!=(2,2) or B.shape!=(2,2) or not np.all(np.isfinite(F)) or not np.all(np.isfinite(B)) or np.linalg.det(F)<=0:
        raise MeasurementError('Require finite positive-Jacobian two-dimensional maps.')
    return float(n@((F-np.eye(2)-B)@np.linalg.solve(F,n)))
