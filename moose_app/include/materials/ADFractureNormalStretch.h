// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "Material.h"
#include "RankTwoTensor.h"

class ADFractureNormalStretch : public Material
{
public:
  static InputParameters validParams();
  ADFractureNormalStretch(const InputParameters & parameters);

protected:
  void computeQpProperties() override;

  RealVectorValue _reference_normal;
  const ADVariableGradient * const _damage_gradient;
  const Real _minimum_damage_gradient_squared;
  const ADMaterialProperty<RankTwoTensor> & _inverse_deformation;
  const ADMaterialProperty<Real> * const _jacobian;
  ADMaterialProperty<Real> & _normal_stretch;
};
