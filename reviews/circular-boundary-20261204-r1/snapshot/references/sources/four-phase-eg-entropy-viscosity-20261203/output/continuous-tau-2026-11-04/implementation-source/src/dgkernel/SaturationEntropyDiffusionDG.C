// SaturationEntropyDiffusionDG.C
#include "SaturationEntropyDiffusionDG.h"
#include <algorithm>

registerMooseObject("ReactingMixturePenaltyApp", SaturationEntropyDiffusionDG);

InputParameters
SaturationEntropyDiffusionDG::validParams()
{
  InputParameters params = ADDGKernel::validParams();
  params.addClassDescription(
      "NOTE: the symmetry term below uses _grad_test of the ENRICHMENT, which is a CONSTANT MONOMIAL and therefore identically zero -- so 'epsilon' does nothing here on its own. The real symmetry term lives in the CG rows (grad v_cg != 0) and is supplied by a companion EGSymmetryDG on the CG variable. Without that companion the scheme is IIPG, not SIPG, whatever epsilon is set to. " "SIPG interior-penalty facet coupling of the entropy-viscosity diffusion "
      "for the enriched saturation S_hat: consistency -{{mu grad S_hat.n}}[[v]] "
      "+ symmetry eps{{mu grad v.n}}[[S_hat]] + penalty (sigma/h){{mu}}[[S_hat]][[v]].");
  params.addRequiredCoupledVar("S_f", "Continuous saturation backbone (for grad S_hat).");
  params.addRequiredCoupledVar("mu_stab", "Frozen element entropy viscosity (aux variable).");
  params.addParam<Real>("epsilon", -1.0, "-1=SIPG (symmetric), 0=IIPG, +1=NIPG.");
  params.addParam<Real>("sigma", 4.0, "Interior-penalty multiplier.");
  // Placement on the pressure-enrichment row: the same facet flux, as mass, so the
  // overall balance sees the artificial liquid flux the saturation row carries
  // (see SaturationEntropyDiffusion). Both omitted reproduces the original kernel.
  params.addCoupledVar("S_f_enr",
      "Saturation enrichment supplying [[S_hat]] when this kernel is placed on "
      "another variable (p_f_enr). Omitted: use this kernel's own variable.");
  params.addParam<MaterialPropertyName>("rho_f_bar", "",
      "Liquid density; when given every term is scaled by rho_f (mass flux).");
  return params;
}

SaturationEntropyDiffusionDG::SaturationEntropyDiffusionDG(const InputParameters & parameters)
  : ADDGKernel(parameters),
    _grad_Sf(adCoupledGradient("S_f")),
    _grad_Sf_neighbor(adCoupledNeighborGradient("S_f")),
    _mu_stab(coupledValue("mu_stab")),
    _mu_stab_neighbor(coupledNeighborValue("mu_stab")),
    _epsilon(getParam<Real>("epsilon")),
    _sigma(getParam<Real>("sigma")),
    _S_enr(isCoupled("S_f_enr") ? &adCoupledValue("S_f_enr") : nullptr),
    _S_enr_neighbor(isCoupled("S_f_enr") ? &adCoupledNeighborValue("S_f_enr") : nullptr),
    _grad_S_enr(isCoupled("S_f_enr") ? &adCoupledGradient("S_f_enr") : nullptr),
    _grad_S_enr_neighbor(isCoupled("S_f_enr") ? &adCoupledNeighborGradient("S_f_enr") : nullptr),
    _rho_f(getParam<MaterialPropertyName>("rho_f_bar").empty()
               ? nullptr
               : &getADMaterialProperty<Real>("rho_f_bar")),
    _rho_f_neighbor(getParam<MaterialPropertyName>("rho_f_bar").empty()
                        ? nullptr
                        : &getNeighborADMaterialProperty<Real>("rho_f_bar"))
{
}

ADReal
SaturationEntropyDiffusionDG::computeQpResidual(Moose::DGResidualType type)
{
  const auto normal = _normals[_qp];

  // With rho_f_bar supplied the coefficient is rho_f*mu (mass flux).
  const ADReal mu_m = _rho_f ? (*_rho_f)[_qp] * _mu_stab[_qp] : ADReal(_mu_stab[_qp]);
  const ADReal mu_p =
      _rho_f ? (*_rho_f_neighbor)[_qp] * _mu_stab_neighbor[_qp] : ADReal(_mu_stab_neighbor[_qp]);
  const ADReal mu_avg = 0.5 * (mu_m + mu_p);

  // Enrichment of S: this kernel's variable, or a coupled S_f_enr.
  const ADVariableGradient & gSe = _S_enr ? *_grad_S_enr : _grad_u;
  const ADVariableGradient & gSe_n = _S_enr ? *_grad_S_enr_neighbor : _grad_u_neighbor;
  const ADVariableValue & Se = _S_enr ? *_S_enr : _u;
  const ADVariableValue & Se_n = _S_enr ? *_S_enr_neighbor : _u_neighbor;

  // grad(S_hat) = grad(S_f) + grad(S_f_enr).
  const ADRealVectorValue grad_Shat_m = _grad_Sf[_qp] + gSe[_qp];
  const ADRealVectorValue grad_Shat_p = _grad_Sf_neighbor[_qp] + gSe_n[_qp];

  // Consistency flux {{mu grad S_hat}}.n
  const ADReal flux_avg =
      0.5 * (mu_m * (grad_Shat_m * normal) + mu_p * (grad_Shat_p * normal));

  // [[S_hat]] = [[S_enr]] (CG part continuous).
  const ADReal jump_s = Se[_qp] - Se_n[_qp];

  const Real h = std::min(_current_elem->hmin(), _neighbor_elem->hmin());
  const ADReal pen = (_sigma / h) * mu_avg * jump_s;

  ADReal r = 0.0;
  switch (type)
  {
    case Moose::Element:
    {
      const ADReal v = _test[_i][_qp];
      r += -flux_avg * v;                                                   // consistency
      r += _epsilon * 0.5 * mu_m * (_grad_test[_i][_qp] * normal) * jump_s; // symmetry
      r += pen * v;                                                          // penalty
      break;
    }
    case Moose::Neighbor:
    {
      const ADReal v = _test_neighbor[_i][_qp];
      r += flux_avg * v;
      r += _epsilon * 0.5 * mu_p * (_grad_test_neighbor[_i][_qp] * normal) * jump_s;
      r += -pen * v;
      break;
    }
  }
  return r;
}
