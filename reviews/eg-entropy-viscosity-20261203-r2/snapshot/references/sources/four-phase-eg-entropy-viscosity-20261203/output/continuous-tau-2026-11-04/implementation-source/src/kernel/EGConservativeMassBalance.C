#include "EGConservativeMassBalance.h"
#include "SystemBase.h"
#include "TimeIntegrator.h"
#include "metaphysicl/raw_type.h"
#include <cmath>

registerMooseObject("ReactingMixturePenaltyApp", EGConservativeMassBalance);

InputParameters
EGConservativeMassBalance::validParams()
{
  InputParameters params = ADTimeKernel::validParams();
  params.addClassDescription(
      "Conservative backward-Euler phase inventory storage and volume flux for "
      "variable intrinsic liquid density. Overall row: d(M_liquid+M_gas)/dt + Div W - J*c_f. "
      "Liquid row: dM_liquid/dt + Div W - J*c_f (mass form, no density division). "
      "Inventory properties must use raw total saturation and reference volume. "
      "Facet/boundary operators must carry the same numerical mass flux.");
  params.addParam<MaterialPropertyName>("liquid_inventory", "raw_liquid_reference_density", "J phi S_hat rho_l.");
  params.addParam<MaterialPropertyName>("gas_inventory", "raw_gas_reference_density", "J phi(1-S_hat) rho_g.");
  params.addParam<MaterialPropertyName>("W", "rel_mass_flux_ref", "Reference liquid mass flux.");
  params.addParam<MaterialPropertyName>("jacobian", "jacobian", "J.");
  params.addParam<MaterialPropertyName>("source", "cf_plus", "Liquid mass production per current volume.");
  params.addParam<bool>("overall", false, "True for total liquid+gas balance, false for liquid mass balance.");
  return params;
}

EGConservativeMassBalance::EGConservativeMassBalance(const InputParameters & parameters)
  : ADTimeKernel(parameters),
    _liquid(getADMaterialProperty<Real>("liquid_inventory")),
    _liquid_old(getMaterialPropertyOld<Real>("liquid_inventory")),
    _gas(getADMaterialProperty<Real>("gas_inventory")),
    _gas_old(getMaterialPropertyOld<Real>("gas_inventory")),
    _flux(getADMaterialProperty<RealVectorValue>("W")),
    _J(getADMaterialProperty<Real>("jacobian")),
    _source(getADMaterialProperty<Real>("source")),
    _overall(getParam<bool>("overall"))
{
}

void
EGConservativeMassBalance::initialSetup()
{
  if (_sys.getTimeIntegrator(_var.number()).type() != "ImplicitEuler")
    mooseError("EGConservativeMassBalance supports only ImplicitEuler; do not silently mix time schemes.");
}

ADReal
EGConservativeMassBalance::computeQpResidual()
{
  const ADReal stored_change = _liquid[_qp] - _liquid_old[_qp] +
      (_overall ? _gas[_qp] - _gas_old[_qp] : ADReal(0));
  const ADReal residual = _test[_i][_qp] * (stored_change/_dt - _J[_qp]*_source[_qp])
      - _grad_test[_i][_qp] * _flux[_qp];
  return residual;
}
