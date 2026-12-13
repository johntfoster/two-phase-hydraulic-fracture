// SPDX-License-Identifier: Apache-2.0
#include "ADFractureReservoirTraction.h"

#include "Function.h"

registerMooseObject("FourPhaseFractureApp", ADFractureReservoirTraction);

InputParameters
ADFractureReservoirTraction::validParams()
{
  auto params = ADIntegratedBC::validParams();
  params.addClassDescription(
      "Applies a prescribed reservoir pressure traction on the solid reference surface.");
  params.addRequiredRangeCheckedParam<unsigned int>("component", "component < 3", "Spatial component.");
  params.addRequiredParam<FunctionName>("pressure", "Reservoir pressure versus time and reference point.");
  params.addCoupledVar("fraction", 1, "Fluid fraction. Omit it for aggregate momentum.");
  return params;
}

ADFractureReservoirTraction::ADFractureReservoirTraction(const InputParameters & parameters)
  : ADIntegratedBC(parameters),
    _component(getParam<unsigned int>("component")),
    _fraction(adCoupledValue("fraction")),
    _pressure(getFunction("pressure")),
    _jacobian(getADMaterialProperty<Real>("fracture_J")),
    _inverse_deformation(getADMaterialProperty<RankTwoTensor>("fracture_F_inverse"))
{
  if (getParam<bool>("use_displaced_mesh"))
    paramError("use_displaced_mesh", "The traction already includes the surface pull-back.");
}

ADReal
ADFractureReservoirTraction::computeQpResidual()
{
  const auto area_vector =
      (_inverse_deformation[_qp].transpose() * _normals[_qp]) * _jacobian[_qp];
  return _test[_i][_qp] * _fraction[_qp] * _pressure.value(_t, _q_point[_qp]) *
         area_vector(_component);
}
