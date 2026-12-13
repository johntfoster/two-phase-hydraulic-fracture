// EGSymmetryDG.C
#include "EGSymmetryDG.h"

registerMooseObject("ReactingMixturePenaltyApp", EGSymmetryDG);

InputParameters
EGSymmetryDG::validParams()
{
  InputParameters params = ADDGKernel::validParams();
  params.addClassDescription(
      "SIPG symmetry (adjoint-consistency) term of an Enriched-Galerkin interior-penalty "
      "form, contributed to the CONTINUOUS rows: +eps {{C grad v_cg . n}} [[u_enr]]. "
      "Apply with variable = the CG variable. Without it the enrichment kernels' epsilon "
      "is a no-op (grad of a CONSTANT MONOMIAL test function is zero) and the scheme is "
      "IIPG rather than SIPG.");
  params.addRequiredCoupledVar("enrichment",
      "The P0 enrichment variable; its jump is [[u_hat]].");
  params.addParam<MaterialPropertyName>("M", "",
      "Tensor mobility (e.g. darcy_mobility_ref). Supply exactly one of M or mu_stab.");
  params.addCoupledVar("mu_stab",
      "Scalar coefficient (e.g. the frozen entropy viscosity aux variable). "
      "Supply exactly one of M or mu_stab.");
  params.addParam<Real>("epsilon", -1.0, "-1=SIPG (symmetric), 0=IIPG, +1=NIPG.");
  params.addParam<MaterialPropertyName>("rho_f_bar", "",
      "Optional liquid density scaling for the pressure-row entropy mass flux.");
  return params;
}

EGSymmetryDG::EGSymmetryDG(const InputParameters & parameters)
  : ADDGKernel(parameters),
    _enr(adCoupledValue("enrichment")),
    _enr_neighbor(adCoupledNeighborValue("enrichment")),
    _M(getParam<MaterialPropertyName>("M").empty()
           ? nullptr
           : &getADMaterialProperty<RankTwoTensor>("M")),
    _M_neighbor(getParam<MaterialPropertyName>("M").empty()
                    ? nullptr
                    : &getNeighborADMaterialProperty<RankTwoTensor>("M")),
    _mu(isCoupled("mu_stab") ? &coupledValue("mu_stab") : nullptr),
    _mu_neighbor(isCoupled("mu_stab") ? &coupledNeighborValue("mu_stab") : nullptr),
    _rho_f(getParam<MaterialPropertyName>("rho_f_bar").empty()
               ? nullptr : &getADMaterialProperty<Real>("rho_f_bar")),
    _rho_f_neighbor(getParam<MaterialPropertyName>("rho_f_bar").empty()
               ? nullptr : &getNeighborADMaterialProperty<Real>("rho_f_bar")),
    _epsilon(getParam<Real>("epsilon"))
{
  if (static_cast<bool>(_M) == static_cast<bool>(_mu))
    mooseError("EGSymmetryDG: supply exactly one of 'M' (tensor mobility) or "
               "'mu_stab' (scalar coefficient).");
}

ADReal
EGSymmetryDG::computeQpResidual(Moose::DGResidualType type)
{
  const auto normal = _normals[_qp];

  // [[u_hat]] = [[u_enr]] (the continuous part carries no jump).
  const ADReal jump = _enr[_qp] - _enr_neighbor[_qp];

  // eps * {{C grad v_cg . n}} [[u_hat]], with {{.}} the 1/2 average.
  switch (type)
  {
    case Moose::Element:
    {
      const ADRealVectorValue gv = _grad_test[_i][_qp];
      const ADReal Cgv_n = _M ? ((*_M)[_qp] * gv) * normal : (*_mu)[_qp] * (gv * normal);
      return _epsilon * 0.5 * (_rho_f ? (*_rho_f)[_qp] : ADReal(1.0)) * Cgv_n * jump;
    }
    case Moose::Neighbor:
    {
      const ADRealVectorValue gv = _grad_test_neighbor[_i][_qp];
      const ADReal Cgv_n =
          _M ? ((*_M_neighbor)[_qp] * gv) * normal : (*_mu_neighbor)[_qp] * (gv * normal);
      return _epsilon * 0.5 * (_rho_f_neighbor ? (*_rho_f_neighbor)[_qp] : ADReal(1.0)) * Cgv_n * jump;
    }
  }
  return 0.0;
}
