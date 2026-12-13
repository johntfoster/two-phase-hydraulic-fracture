// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADIntegratedBC.h"
#include "RankTwoTensor.h"

// Exterior pressure work from integrating eq:ct-tractions by parts.
class ADFracturePressureExteriorWork : public ADIntegratedBC
{
public:
  static InputParameters validParams();
  ADFracturePressureExteriorWork(const InputParameters & parameters);
protected:
  ADReal computeQpResidual() override;
  const unsigned _component;
  const ADMaterialProperty<Real> & _pressure, & _fraction, & _J;
  const ADMaterialProperty<RankTwoTensor> & _Finv;
};
