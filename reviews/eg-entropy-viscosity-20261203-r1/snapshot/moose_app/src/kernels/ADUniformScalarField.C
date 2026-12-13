// SPDX-License-Identifier: Apache-2.0
#include "ADUniformScalarField.h"

registerMooseObject("FourPhaseFractureApp", ADUniformScalarField);

InputParameters
ADUniformScalarField::validParams()
{
  auto params = ADKernelValue::validParams();
  params.addClassDescription("Projects a spatially uniform scalar unknown into a finite element field.");
  params.addRequiredCoupledVar("uniform_value", "First-order scalar unknown that sets the field value.");
  return params;
}

ADUniformScalarField::ADUniformScalarField(const InputParameters & parameters)
  : ADKernelValue(parameters),
    _uniform_value(adCoupledScalarValue("uniform_value"))
{
  if (coupledScalarOrder("uniform_value") != FIRST)
    paramError("uniform_value", "Use a scalar variable of order FIRST.");
}

ADReal
ADUniformScalarField::precomputeQpResidual()
{
  return _u[_qp] - _uniform_value[0];
}
