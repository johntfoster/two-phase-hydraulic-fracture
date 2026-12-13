# Prescribed diffuse-strip flow and the mechanical opening

This diagnostic specializes the sole active intrinsic Newtonian closure at
fixed state. It changes no solid law or production discretization. Its traces
are `eq:ct-flow-rate-densities`, `eq:ct-flow-brinkman` and the one-solid weights
`eq:ct-flow-degradation-weights`. The manuscript equations and evidence are in
`sections/two_phase_diffuse_strip_checks.tex`.

The skeleton is stationary. One fluid has constant current fraction phi and
constant viscosity mu, with a constant along-strip pressure-gradient magnitude
G. Isotropic phase permeability is kappa_eff=kappa*k_rel. On a current normal
coordinate y the prescribed damage is d=exp(-abs(y)/ell). The active shape
parameter is1.01, with g_D=-shape*expm1(log((shape-1)/shape)*(1-d)^2) and
g_S=1-g_D. The resulting equation is

\[
 -(g_Sv')'+\frac{\phi g_D}{\kappa_{\rm eff}}v=\frac{G}{\mu}.
\]

Near the center, g_D=C(y/ell)^2+O(abs(y/ell)^3), where
C=shape*log(shape/(shape-1)). The drag/shear balance defines
w=(kappa_eff*ell^2/(C*phi))^(1/4). With y=w*z and v=G*w^2*U/mu,
the leading inner equation is -U''+z^2*U=1, U'(0)=0 and U~z^-2 at infinity.
Its phase-volume-flux contribution is proportional to phi*G*w^3/mu.
At fixed relative permeability the permeability and length exponents are
3/4 and3/2; the phase-fraction exponent is1/4. Those exponents do not apply
to a sweep in which relative permeability also changes.

## Inner constant

For the Fourier convention Uhat(k)=int exp(-iky) U(y)dy, the inner equation
becomes -Uhat''+k^2 Uhat=2*pi*delta(k). The decaying homogeneous solution on
k>0 is proportional to sqrt(k)*K_(1/4)(k^2/2). Its small-k value and right
derivative are Gamma(1/4)/sqrt(2) and Gamma(-1/4)/(2*sqrt(2)). The derivative
jump sets Uhat'(0+)=-pi. Here K_nu is the modified Bessel function of the
second kind and Gamma is the Euler gamma function. Consequently

\[
 \int_0^\infty U(z)\,dz
 =\frac{\pi\Gamma(1/4)}{4\Gamma(3/4)}
 =2.32373800470048\ldots.
\]

Independent collocation on half-domains40 and80, with the integrated tail
1/L+6/(5L^5)+252/(9L^9), verifies that constant within2.7e-12 relative error.
The full finite-profile solve uses H=5ell, center symmetry and the local
Darcy velocity at the outer edge. Its reference solver independently recovers
uniform-weight Poiseuille and Brinkman solutions. Finite-profile flux above
the homogeneous matrix Darcy background approaches the inner result as
w/ell decreases. No mechanical aperture is fitted.

## Compiled check and scope

The compiled fixture uses `ADFractureFluidBalance` in relative-volume-flux
coordinates with the active intrinsic shear option, identity deformation,
constant fraction/mass and prescribed mean pressure gradient. Continuous
weight functions are evaluated at quadrature using generic function materials.
Thus this check isolates the momentum row and does not verify interpolation
of a solved damage field, solid equilibrium, phase mass transport or entropy
viscosity. Production pressure and saturation remain centered conservative EG
with accepted-state entropy viscosity.

Quadratic velocity/flux meshes512,1024,2048 are compared with the independent
boundary-value solution. Both traction boundary work and physical drag/shear
heating enter the work check. The first fixture failed initialization because
it specified duplicate damage ICs; its source, input, log and failed receipt
are retained. The corrected fixture changes only that initialization conflict.

This establishes that the prescribed diffuse damage profile carries a
localized flux with a length set by permeability and damage regularization,
even when no mechanical opening is supplied. It cannot assign physical
crack walls or demonstrate a resolved Poiseuille opening. GOAL item9 still
requires independent displacement opening, actual deformed spacing, flow
localization and refinement in a propagating crack. The conditional slit
conductance must be checked only where its geometry and flow assumptions
hold. The Wilson--Landis matched apparent-viscosity correction is retained
in its separate benchmark branch.
