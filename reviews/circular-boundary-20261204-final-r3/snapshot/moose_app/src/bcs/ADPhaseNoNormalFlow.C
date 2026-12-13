// SPDX-License-Identifier: Apache-2.0
#include "ADPhaseNoNormalFlow.h"
#include "MooseVariableFE.h"
#include "MooseMesh.h"
#include "Assembly.h"
#include "ADUtils.h"
#include "libmesh/quadrature.h"

registerMooseObject("FourPhaseFractureApp", ADPhaseNoNormalFlow);

InputParameters
ADPhaseNoNormalFlow::validParams()
{
  auto p = ADIntegratedBC::validParams();
  p.addClassDescription("Phase-pressure lift and face-mean zero relative normal volume flux.");
  p.addRequiredRangeCheckedParam<unsigned int>("component", "component < 3", "Cartesian fluid component.");
  p.addRequiredCoupledVar("multiplier", "Face-constant normal viscous reaction, on boundary elements.");
  p.addRequiredParam<MaterialPropertyName>("pressure", "Intrinsic phase pressure.");
  p.addParam<MaterialPropertyName>("jacobian", "fracture_J", "Deformation determinant.");
  p.addParam<MaterialPropertyName>("inverse_deformation", "fracture_F_inverse", "Inverse deformation gradient.");
  p.addParam<bool>("relative_volume_flux_form", false, "Primary field is spatial relative volume flux.");
  p.addParam<MaterialPropertyName>("fraction", "Current phase fraction for intrinsic velocity tests.");
  p.addRequiredParam<MaterialPropertyName>("negative_volume_flux", "Existing negative reference volume flux from ADFractureFluidBalance.");
  return p;
}

ADPhaseNoNormalFlow::ADPhaseNoNormalFlow(const InputParameters & p)
  : ADIntegratedBC(p), _component(getParam<unsigned int>("component")),
    _relative_volume_flux_form(getParam<bool>("relative_volume_flux_form")),
    _multiplier(*getVar("multiplier", 0)), _lambda(_multiplier.adSlnLower()),
    _lambda_test(_multiplier.phiLower()),
    _pressure(getADMaterialProperty<Real>("pressure")),
    _jacobian(getADMaterialProperty<Real>("jacobian")),
    _inverse(getADMaterialProperty<RankTwoTensor>("inverse_deformation")),
    _fraction(!_relative_volume_flux_form ? &getADMaterialProperty<Real>("fraction") : nullptr),
    _negative_volume_flux(getADMaterialProperty<RealVectorValue>("negative_volume_flux"))
{
  if (_use_displaced_mesh)
    paramError("use_displaced_mesh", "The boundary explicitly pulls back to reference faces.");
  if (_component >= _mesh.dimension())
    paramError("component", "Component must be smaller than the mesh dimension.");
  if (_multiplier.feType().family != MONOMIAL || _multiplier.feType().order != CONSTANT)
    paramError("multiplier", "Use a discontinuous face-constant MONOMIAL multiplier.");
  if (_var.feType().family != LAGRANGE || _var.feType().order != SECOND)
    paramError("variable", "The verified boundary pair requires quadratic Lagrange fluid fields.");
  for (const auto id : _var.activeSubdomains())
    if (_multiplier.activeSubdomains().count(id))
      paramError("multiplier", "Fluid and multiplier variables require disjoint bulk/boundary blocks.");
}

ADReal
ADPhaseNoNormalFlow::computeQpResidual()
{
  if (_lambda_test.size() != 1 || _multiplier.dofIndicesLower().size() != 1)
    mooseError("ADPhaseNoNormalFlow requires one multiplier dof on each selected lower-dimensional face.");
  const auto area = _inverse[_qp].transpose() * _normals[_qp] * _jacobian[_qp];
  const ADReal factor = _fraction ? (*_fraction)[_qp] : ADReal(1);
  return _test[_i][_qp] * factor * (_pressure[_qp] + _lambda[_qp]) * area(_component);
}

void
ADPhaseNoNormalFlow::constraintResiduals()
{
  _constraint_residuals.assign(_lambda_test.size(), ADReal(0));
  for (_qp = 0; _qp < _qrule->n_points(); ++_qp)
    for (unsigned int i = 0; i < _lambda_test.size(); ++i)
      _constraint_residuals[i] -= _JxW[_qp] * _coord[_qp] * _lambda_test[i][_qp] *
                                (_negative_volume_flux[_qp] * _normals[_qp]);
}

void
ADPhaseNoNormalFlow::computeResidual()
{
  ADIntegratedBC::computeResidual();
  if (_component == 0)
  {
    constraintResiduals();
    std::vector<Real> values(_constraint_residuals.size());
    for (unsigned int i = 0; i < values.size(); ++i)
      values[i] = MetaPhysicL::raw_value(_constraint_residuals[i]);
    addResiduals(_assembly, values, _multiplier.dofIndicesLower(), _multiplier.scalingFactor());
  }
}

void
ADPhaseNoNormalFlow::computeJacobian()
{
  ADIntegratedBC::computeJacobian();
  if (_component == 0)
  {
    constraintResiduals();
    addJacobian(_assembly, _constraint_residuals, _multiplier.dofIndicesLower(), _multiplier.scalingFactor());
  }
}

void
ADPhaseNoNormalFlow::computeResidualAndJacobian()
{
  ADIntegratedBC::computeResidualAndJacobian();
  if (_component == 0)
  {
    constraintResiduals();
    addResidualsAndJacobian(_assembly, _constraint_residuals, _multiplier.dofIndicesLower(), _multiplier.scalingFactor());
  }
}

void
ADPhaseNoNormalFlow::computeOffDiagJacobian(unsigned int jvar)
{
  if (jvar == _var.number())
    computeJacobian();
}
