// SPDX-License-Identifier: Apache-2.0
#include "ADFractureNormalStretch.h"

#include <cmath>

registerMooseObject("FourPhaseFractureApp", ADFractureNormalStretch);

InputParameters
ADFractureNormalStretch::validParams()
{
  auto params = Material::validParams();
  params.addClassDescription("Computes the apparent-viscosity stretch normal to a crack.");
  params.addParam<RealVectorValue>("reference_normal", "Direction normal to the reference crack plane.");
  params.addCoupledVar("damage", "Damage field whose reference gradient defines the crack normal.");
  params.addRangeCheckedParam<Real>("minimum_damage_gradient",
                                    1e-10,
                                    "minimum_damage_gradient > 0",
                                    "Use the deformation Jacobian below this reference gradient magnitude.");
  return params;
}

ADFractureNormalStretch::ADFractureNormalStretch(const InputParameters & parameters)
  : Material(parameters),
    _reference_normal(isParamValid("reference_normal") ? getParam<RealVectorValue>("reference_normal")
                                                       : RealVectorValue()),
    _damage_gradient(isCoupled("damage") ? &adCoupledGradient("damage") : nullptr),
    _minimum_damage_gradient_squared(std::pow(getParam<Real>("minimum_damage_gradient"), 2)),
    _inverse_deformation(getADMaterialProperty<RankTwoTensor>("fracture_F_inverse")),
    _jacobian(_damage_gradient ? &getADMaterialProperty<Real>("fracture_J") : nullptr),
    _normal_stretch(declareADProperty<Real>("fracture_apparent_viscosity_stretch"))
{
  if (static_cast<bool>(_damage_gradient) == isParamValid("reference_normal"))
    paramError("reference_normal", "Supply either a constant reference normal or a damage field.");
  if (_damage_gradient)
    return;
  const Real magnitude = _reference_normal.norm();
  if (!(magnitude > 0) || !std::isfinite(magnitude))
    paramError("reference_normal", "Supply a finite, nonzero direction.");
  _reference_normal /= magnitude;
}

void
ADFractureNormalStretch::computeQpProperties()
{
  const auto inverse_transpose = _inverse_deformation[_qp].transpose();
  if (_damage_gradient)
  {
    const auto & normal = (*_damage_gradient)[_qp];
    _normal_stretch[_qp] = normal.norm_sq() > _minimum_damage_gradient_squared
                              ? normal.norm() / (inverse_transpose * normal).norm()
                              : (*_jacobian)[_qp];
  }
  else
    _normal_stretch[_qp] = 1.0 / (inverse_transpose * _reference_normal).norm();
}
