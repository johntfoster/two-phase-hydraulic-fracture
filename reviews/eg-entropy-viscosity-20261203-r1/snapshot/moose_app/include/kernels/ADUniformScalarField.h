// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "ADKernelValue.h"

class ADUniformScalarField : public ADKernelValue
{
public:
  static InputParameters validParams();
  ADUniformScalarField(const InputParameters & parameters);

protected:
  ADReal precomputeQpResidual() override;

  const ADVariableValue & _uniform_value;
};
