// SaturationEntropyDiffusionDG.h
// Interior-penalty (SIPG/IIPG/NIPG) facet coupling of the entropy-viscosity
// diffusion for the enriched saturation field S_hat = S_f + S_f_enr, mirroring
// EGDarcyFluxDG. The continuous P1 backbone carries no jump, so [[S_hat]] = [[S_enr]].
//
//   r = -{{ mu grad(S_hat).n }} [[v]]
//       + epsilon {{ mu grad(v).n }} [[S_hat]]
//       + (sigma/h) {{mu}} [[S_hat]] [[v]]
//
// mu = mu_Stab is the frozen entropy viscosity (element aux variable); its
// element/neighbor values are read as an aux coupled variable (no Jacobian
// contribution). grad(S_hat) = grad(S_f) + grad(S_f_enr).
#pragma once

#include "ADDGKernel.h"

class SaturationEntropyDiffusionDG : public ADDGKernel
{
public:
  static InputParameters validParams();
  SaturationEntropyDiffusionDG(const InputParameters & parameters);

protected:
  virtual ADReal computeQpResidual(Moose::DGResidualType type) override;

  // CG backbone gradient (element + neighbor) to build grad(S_hat).
  const ADVariableGradient & _grad_Sf;
  const ADVariableGradient & _grad_Sf_neighbor;

  // Frozen entropy viscosity, element and neighbor sides.
  const VariableValue & _mu_stab;
  const VariableValue & _mu_stab_neighbor;

  const Real _epsilon;
  const Real _sigma;

  /// Optional: take [[S_hat]] and grad(S_enr) from a coupled S_f_enr instead of
  /// this kernel's variable (placement on the pressure-enrichment row).
  const ADVariableValue * const _S_enr;
  const ADVariableValue * const _S_enr_neighbor;
  const ADVariableGradient * const _grad_S_enr;
  const ADVariableGradient * const _grad_S_enr_neighbor;
  /// Optional: liquid density, both sides (volume flux -> mass flux).
  const ADMaterialProperty<Real> * const _rho_f;
  const ADMaterialProperty<Real> * const _rho_f_neighbor;
};
