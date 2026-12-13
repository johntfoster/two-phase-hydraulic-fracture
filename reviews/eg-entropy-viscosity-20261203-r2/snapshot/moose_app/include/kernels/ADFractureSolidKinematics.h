// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "ADKernelValue.h"

class ADFractureSolidKinematics : public ADKernelValue
{
public:
  static InputParameters validParams();
  ADFractureSolidKinematics(const InputParameters & parameters);

protected:
  ADReal precomputeQpResidual() override;

  const ADVariableValue & _displacement_rate;
  const ADVariableValue & _velocity;
};
