// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADKernel.h"

class ADFlowMechanicsSplitStabilization : public ADKernel
{
public:
  static InputParameters validParams();
  ADFlowMechanicsSplitStabilization(const InputParameters & parameters);
protected:
  ADReal computeQpResidual() override;
  const ADVariableValue & _pressure;
  const ADVariableValue & _enrichment;
  const VariableValue & _lag_pressure;
  const VariableValue & _lag_enrichment;
  const Real _coefficient;
  const ADMaterialProperty<Real> * _weight;
};
