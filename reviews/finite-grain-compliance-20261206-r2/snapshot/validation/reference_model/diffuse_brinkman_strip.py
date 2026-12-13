"""Independent stationary intrinsic-shear strip with prescribed damage.

Uniform current phase fraction, stationary skeleton, constant pressure gradient,
and no solid equilibrium or phase mass solve. For d=exp(-abs(y)/ell), the
one-solid active weights are g_D=-shape*expm1(log((shape-1)/shape)*(1-d)^2)
and g_S=1-g_D. The velocity solves

    -(g_S v')' + phi*g_D/(kappa*k_r)*v = G/mu,   G=-partial_parallel p>0.

The near-center scale is w=(kappa*k_r*ell^2/(C*phi))^(1/4),
C=shape*log(shape/(shape-1)). It is not a measured mechanical aperture.
"""
from dataclasses import dataclass,asdict
import numpy as np
from scipy.integrate import solve_bvp


@dataclass(frozen=True)
class Strip:
    permeability: float = 1e-14
    length: float = 1e-4
    fraction: float = .2
    viscosity: float = 1e-3
    pressure_gradient_magnitude: float = 1e6
    shape: float = 1.01
    relative_permeability: float = 1.0001
    half_width_over_length: float = 5.

    @property
    def curvature(self):return self.shape*np.log(self.shape/(self.shape-1))

    @property
    def scale(self):return (self.permeability*self.relative_permeability*self.length**2/(self.curvature*self.fraction))**.25

    def weights(self,y):
        d=np.exp(-np.asarray(y)/self.length)
        drag=-self.shape*np.expm1(np.log((self.shape-1)/self.shape)*(1-d)**2)
        return drag,1-drag


def integrate(solution,function,order=12):
    nodes,weights=np.polynomial.legendre.leggauss(order)
    edges=solution.x
    z=(edges[:-1,None]+edges[1:,None])/2+(edges[1:,None]-edges[:-1,None])*nodes/2
    values=function(z.ravel(),solution.sol(z.ravel())).reshape(z.shape)
    return float(np.sum(values*weights*(edges[1:,None]-edges[:-1,None])/2))


def solve(case,constant_weights=None,no_slip=False):
    assert case.permeability>0 and case.length>0 and 0<case.fraction<=1 and case.viscosity>0
    w=case.scale if constant_weights is None else case.length
    H=case.half_width_over_length*case.length;extent=H/w
    def coefficients(z):
        drag,shear=case.weights(w*np.asarray(z)) if constant_weights is None else (np.full_like(np.asarray(z),constant_weights[0]),np.full_like(np.asarray(z),constant_weights[1]))
        return case.fraction*w*w/(case.permeability*case.relative_permeability)*drag,shear
    if extent>10:
        z=np.unique(np.r_[np.linspace(0,10,161),np.geomspace(10,extent,201)])
    else:z=np.linspace(0,extent,161)
    edge_A,_=coefficients(np.array([extent]))
    boundary=0. if no_slip else 1/edge_A[0]
    def rhs(z,u):
        A,shear=coefficients(z)
        return np.vstack([u[1]/shear,A*u[0]-1])
    def jac(z,u):
        A,shear=coefficients(z);result=np.zeros((2,2,len(z)))
        result[0,1]=1/shear;result[1,0]=A
        return result
    def bc(left,right):return np.array([left[1],right[0]-boundary])
    A,shear=coefficients(z)
    initial=np.vstack([1/(1+A),np.zeros_like(z)])
    solution=solve_bvp(rhs,bc,z,initial,fun_jac=jac,tol=2e-9,bc_tol=1e-12,max_nodes=50000)
    assert solution.success,solution.message
    U=integrate(solution,lambda z,u:u[0])
    shear_work=integrate(solution,lambda z,u:u[1]**2/coefficients(z)[1])
    drag_work=integrate(solution,lambda z,u:coefficients(z)[0]*u[0]**2)
    boundary_work=float(solution.y[0,-1]*solution.y[1,-1])
    scale=max(abs(U),shear_work+drag_work,abs(boundary_work),1e-30)
    work_error=abs(shear_work+drag_work-U-boundary_work)/scale
    factor=2*case.fraction*case.pressure_gradient_magnitude*w**3/case.viscosity
    darcy_integral=extent*case.permeability*case.relative_permeability/(case.fraction*w*w)
    summary=dict(parameters_SI=asdict(case),near_center_scale_m=w,half_width_m=H,
        volume_flux_per_thickness_m2_s=factor*U,
        matrix_Darcy_flux_per_thickness_m2_s=factor*darcy_integral,
        excess_over_matrix_flux_m2_s=factor*(U-darcy_integral),
        normalized_excess_half_integral=U-darcy_integral,
        maximum_intrinsic_velocity_m_s=case.pressure_gradient_magnitude*w*w/case.viscosity*float(solution.y[0].max()),
        relative_weak_work_defect=work_error,collocation_nodes=len(solution.x),
        maximum_collocation_residual=float(solution.rms_residuals.max()),
        quadrature12_to24_flux_difference_m2_s=factor*abs(U-integrate(solution,lambda z,u:u[0],24)),
        boundary='symmetry at center; local Darcy velocity at outer edge' if not no_slip else 'symmetry at center; zero outer velocity',
        mechanical_opening_prescribed_or_measured=False,coupled_fracture_or_item9_verified=False)
    return solution,summary
