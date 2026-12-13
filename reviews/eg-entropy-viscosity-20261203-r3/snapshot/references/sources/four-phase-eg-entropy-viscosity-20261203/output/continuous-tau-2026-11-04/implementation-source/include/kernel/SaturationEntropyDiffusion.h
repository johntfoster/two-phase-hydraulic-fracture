// SaturationEntropyDiffusion.h
// Artificial (entropy-viscosity) diffusion added to the CG saturation backbone:
//
//   + integral_T  mu_Stab * grad(S_f) . grad(v)  dV
//
// mu_Stab is the frozen, element-wise entropy viscosity computed by
// EntropyViscosityAux (a MONOMIAL CONSTANT aux variable). Because it is coupled
// as an aux variable it carries no Jacobian dependence, keeping the non-smooth
// min-selector coefficient out of the Newton system (paper Sec. 4).
#pragma once

#include "ADKernel.h"

class SaturationEntropyDiffusion : public ADKernel
{
public:
  static InputParameters validParams();
  SaturationEntropyDiffusion(const InputParameters & parameters);

protected:
  virtual ADReal computeQpResidual() override;

  const VariableValue & _mu_stab; // frozen entropy viscosity (aux variable)

  /// Optional: diffuse a coupled saturation instead of this kernel's variable,
  /// so the same artificial flux can be placed on the pressure row.
  const ADVariableGradient * const _grad_S;
  /// Optional: scale by the liquid density (volume flux -> mass flux).
  const ADMaterialProperty<Real> * const _rho_f;
};
