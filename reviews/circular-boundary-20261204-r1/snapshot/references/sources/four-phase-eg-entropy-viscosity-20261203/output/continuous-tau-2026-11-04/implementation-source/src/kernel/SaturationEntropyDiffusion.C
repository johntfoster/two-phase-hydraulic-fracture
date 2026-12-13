// SaturationEntropyDiffusion.C
#include "SaturationEntropyDiffusion.h"

registerMooseObject("ReactingMixturePenaltyApp", SaturationEntropyDiffusion);

InputParameters
SaturationEntropyDiffusion::validParams()
{
  InputParameters params = ADKernel::validParams();
  params.addClassDescription(
      "Entropy-viscosity artificial diffusion for the saturation backbone: "
      "+ mu_Stab grad(S_f).grad(v). mu_Stab is a frozen MONOMIAL CONSTANT aux "
      "variable produced by EntropyViscosityAux.");
  params.addRequiredCoupledVar("mu_stab",
      "Frozen element-wise entropy viscosity (aux variable).");
  // ---- Consistent artificial liquid flux in the overall mass balance ----
  // The stabilization is an artificial LIQUID volume flux q_stab = -mu grad(S).
  // Added to the saturation row alone it is not seen by the overall (liquid +
  // gas) mass balance, and the difference of the two rows -- the trapped-gas
  // balance -- acquires a spurious source rho_f div(mu grad S): the stabilization
  // creates and destroys gas. Placing this kernel on p_f with S_f and rho_f_bar
  // supplied adds the same flux, as mass, to the overall balance.
  params.addCoupledVar("S_f",
      "Saturation to diffuse when this kernel is placed on another variable "
      "(the pressure row). Omitted: diffuse this kernel's own variable.");
  params.addParam<MaterialPropertyName>("rho_f_bar", "",
      "Liquid density; when given the flux is rho_f mu grad(S) (mass, for the "
      "overall balance) instead of mu grad(S) (volume, for the saturation row).");
  return params;
}

SaturationEntropyDiffusion::SaturationEntropyDiffusion(const InputParameters & parameters)
  : ADKernel(parameters),
    _mu_stab(coupledValue("mu_stab")),
    _grad_S(isCoupled("S_f") ? &adCoupledGradient("S_f") : nullptr),
    _rho_f(getParam<MaterialPropertyName>("rho_f_bar").empty()
               ? nullptr
               : &getADMaterialProperty<Real>("rho_f_bar"))
{
}

ADReal
SaturationEntropyDiffusion::computeQpResidual()
{
  const ADRealVectorValue & grad_S = _grad_S ? (*_grad_S)[_qp] : _grad_u[_qp];
  const ADReal r = _mu_stab[_qp] * (grad_S * _grad_test[_i][_qp]);
  return _rho_f ? (*_rho_f)[_qp] * r : r;
}
