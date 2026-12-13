// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADKernel.h"
class ADEGEntropyDiffusion : public ADKernel
{
public:
 static InputParameters validParams();
 ADEGEntropyDiffusion(const InputParameters &);
protected:
 ADReal computeQpResidual() override;
 const ADVariableGradient & _gradient;
 const VariableValue & _viscosity;
 const ADMaterialProperty<Real> & _density;
};
