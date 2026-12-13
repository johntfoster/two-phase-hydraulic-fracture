// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "ADIntegratedBC.h"
#include "RankTwoTensor.h"

class ADFractureReservoirTraction : public ADIntegratedBC
{
public:
  static InputParameters validParams();
  ADFractureReservoirTraction(const InputParameters & parameters);

protected:
  ADReal computeQpResidual() override;

  const unsigned int _component;
  const ADVariableValue & _fraction;
  const Function & _pressure;
  const ADMaterialProperty<Real> & _jacobian;
  const ADMaterialProperty<RankTwoTensor> & _inverse_deformation;
};
