"""Project qualified intrinsic phase derivatives onto a measured current frame.

Preserve the existing finite-compliance fractions, phase flux vectors,
densities and full Newtonian heating. Only directional profile derivatives
change from Cartesian x/y to the supplied current tangent/normal.
"""
import numpy as np
from conditioned_compliant_flow_profiles import (
    reconstruct as base_reconstruct, natural_gradient, linear_natural_gradient)


def reconstruct(X,u,previous_u,d,pw,saturation,velocities,pressure_cell,
                saturation_cell,local,dt,material,data,phases,*,beta_s,normal):
    n=np.asarray(normal,float)
    if n.shape!=(2,) or not np.all(np.isfinite(n)) or np.linalg.norm(n)==0:
        raise ValueError('Require a finite nonzero two-dimensional current normal.')
    n=n/np.linalg.norm(n);t=np.array([n[1],-n[0]])
    result=base_reconstruct(X,u,previous_u,d,pw,saturation,velocities,pressure_cell,
        saturation_cell,local,dt,material,data,phases,beta_s=beta_s)
    reference_inverse=np.linalg.inv(natural_gradient(X,*local))
    q2=lambda values:natural_gradient(values,*local)@reference_inverse
    q1=lambda values:linear_natural_gradient(values[:4],*local)@reference_inverse
    Finv=np.linalg.inv(np.eye(2)+q2(u))
    grad_vs=q2((u-previous_u)/dt)@Finv
    intrinsic,relative,pressure=[],[],[]
    for phase in phases:
        grad_v=q2(velocities[phase])@Finv
        dp=q1(pw)
        if phase=='g':dp=dp+data.capillary_curvature*q1(saturation)
        intrinsic.append(float(t@grad_v@n))
        relative.append(float(t@(grad_v-grad_vs)@n))
        pressure.append(float((dp@Finv)@t))
    result.update(intrinsic_velocity_normal_gradient=intrinsic,
                  relative_velocity_normal_gradient=relative,pressure_gradient=pressure)
    return result
