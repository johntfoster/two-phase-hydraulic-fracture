#include "EGSharedLiquidFluxDG.h"
#include <algorithm>

registerMooseObject("ReactingMixturePenaltyApp", EGSharedLiquidFluxDG);

InputParameters
EGSharedLiquidFluxDG::validParams()
{
  InputParameters params = ADDGKernel::validParams();
  params.addClassDescription(
      "One liquid mass flux for the P0 overall and liquid-balance rows: "
      "{{W}}.n + (sigma/h){{n.M.n}}[[p_enr]]. The liquid saturation row "
      "uses the SAME mass flux divided by its own density trace. This removes "
      "the artificial gas source caused by independent pressure/saturation fluxes. "
      "It is not a positivity limiter. Only CONSTANT MONOMIAL variables are supported.");
  params.addRequiredCoupledVar("pressure_enrichment", "P0 pressure enrichment supplying the jump.");
  params.addParam<MaterialPropertyName>("W", "rel_mass_flux_ref", "Reference liquid mass flux.");
  params.addParam<MaterialPropertyName>("M", "darcy_mobility_ref", "Reference pressure mobility.");
  params.addParam<MaterialPropertyName>("rho_f_bar", "rho_f_bar", "Intrinsic liquid density.");
  params.addRangeCheckedParam<Real>("sigma", 4.0, "sigma > 0", "Pressure penalty multiplier.");
  params.addParam<bool>("divide_by_density", false,
      "False for overall mass row; true for density-divided liquid saturation row.");
  return params;
}

EGSharedLiquidFluxDG::EGSharedLiquidFluxDG(const InputParameters & parameters)
  : ADDGKernel(parameters),
    _W(getADMaterialProperty<RealVectorValue>("W")),
    _W_neighbor(getNeighborADMaterialProperty<RealVectorValue>("W")),
    _M(getADMaterialProperty<RankTwoTensor>("M")),
    _M_neighbor(getNeighborADMaterialProperty<RankTwoTensor>("M")),
    _pressure_enrichment(adCoupledValue("pressure_enrichment")),
    _pressure_enrichment_neighbor(adCoupledNeighborValue("pressure_enrichment")),
    _rho(getADMaterialProperty<Real>("rho_f_bar")),
    _rho_neighbor(getNeighborADMaterialProperty<Real>("rho_f_bar")),
    _sigma(getParam<Real>("sigma")),
    _divide_by_density(getParam<bool>("divide_by_density"))
{
  if (_var.feType().family != MONOMIAL || _var.feType().order != CONSTANT)
    paramError("variable", "EGSharedLiquidFluxDG requires a CONSTANT MONOMIAL test variable.");
}

ADReal
EGSharedLiquidFluxDG::computeQpResidual(Moose::DGResidualType type)
{
  const auto & n = _normals[_qp];
  const Real h = std::min(_current_elem->hmin(), _neighbor_elem->hmin());
  const ADReal mobility = 0.5 * (n * (_M[_qp] * n) + n * (_M_neighbor[_qp] * n));
  const ADReal mass_flux = 0.5 * (_W[_qp] + _W_neighbor[_qp]) * n +
      (_sigma / h) * mobility *
      (_pressure_enrichment[_qp] - _pressure_enrichment_neighbor[_qp]);
  if (type == Moose::Element)
    return mass_flux * _test[_i][_qp] / (_divide_by_density ? _rho[_qp] : ADReal(1));
  return -mass_flux * _test_neighbor[_i][_qp] /
      (_divide_by_density ? _rho_neighbor[_qp] : ADReal(1));
}
