// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADKernel.h"
#include "RankTwoTensor.h"

class ADFractureMixtureMomentum : public ADKernel
{
public:
  static InputParameters validParams();
  ADFractureMixtureMomentum(const InputParameters & parameters);
protected:
  ADReal computeQpResidual() override;
  const unsigned _component;
  const ADMaterialProperty<Real> & _mass_A, & _mass_B;
  const ADVariableValue * const _solid_acceleration;
  const Real _solid_body_acceleration;
  const ADMaterialProperty<RankTwoTensor> & _solid_pressure_piola;
  std::vector<const ADMaterialProperty<RankTwoTensor> *> _viscous_piola;
  std::vector<const ADMaterialProperty<RealVectorValue> *> _fluid_inertia_body;
};
