// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADDGKernel.h"
#include "RankTwoTensor.h"

// Integration by parts of eq:active-velocity-pressure-face, with CG velocity tests.
class ADFracturePressureJumpFace : public ADDGKernel
{
public:
  static InputParameters validParams();
  ADFracturePressureJumpFace(const InputParameters & parameters);
protected:
  ADReal computeQpResidual(Moose::DGResidualType type) override;
  const unsigned _component;
  const ADMaterialProperty<Real> & _pressure, & _neighbor_pressure, & _fraction, & _neighbor_fraction;
  const ADMaterialProperty<Real> & _J, & _neighbor_J;
  const ADMaterialProperty<RankTwoTensor> & _Finv, & _neighbor_Finv;
};
