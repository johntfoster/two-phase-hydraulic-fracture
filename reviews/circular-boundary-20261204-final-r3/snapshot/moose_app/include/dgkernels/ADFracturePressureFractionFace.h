// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADDGKernel.h"
#include "RankTwoTensor.h"

// eq:active-velocity-pressure-face. The primary test is continuous intrinsic velocity.
class ADFracturePressureFractionFace : public ADDGKernel
{
public:
  static InputParameters validParams();
  ADFracturePressureFractionFace(const InputParameters & parameters);
protected:
  ADReal computeQpResidual(Moose::DGResidualType type) override;
  const unsigned _component;
  const ADMaterialProperty<Real> & _pressure, & _neighbor_pressure, & _fraction, & _neighbor_fraction;
  const ADMaterialProperty<Real> & _J, & _neighbor_J;
  const ADMaterialProperty<RankTwoTensor> & _Finv, & _neighbor_Finv;
};
