// SPDX-License-Identifier: Apache-2.0
#include "ADFractureSolidKinematics.h"

#include "FEProblemBase.h"

registerMooseObject("FourPhaseFractureApp", ADFractureSolidKinematics);

InputParameters
ADFractureSolidKinematics::validParams()
{
  auto params = ADKernelValue::validParams();
  params.addClassDescription("Enforces the solid-reference kinematic equation for one component.");
  params.addRequiredCoupledVar("solid_velocity", "The corresponding solid velocity component.");
  return params;
}

ADFractureSolidKinematics::ADFractureSolidKinematics(const InputParameters & parameters)
  : ADKernelValue(parameters),
    _displacement_rate(_var.adUDot()),
    _velocity(adCoupledValue("solid_velocity"))
{
  if (!_fe_problem.isTransient())
    mooseError("ADFractureSolidKinematics requires transient execution.");
}

ADReal
ADFractureSolidKinematics::precomputeQpResidual()
{
  return _displacement_rate[_qp] - _velocity[_qp];
}
