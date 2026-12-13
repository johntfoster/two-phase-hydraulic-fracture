// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "Material.h"

class ADStaticInitializationMerit : public Material
{
public:
  static InputParameters validParams();
  ADStaticInitializationMerit(const InputParameters & parameters);

protected:
  void computeQpProperties() override;
  const ADMaterialProperty<Real> & _energy;
  const ADVariableValue & _damage;
  const VariableValue & _old_damage;
  const Real _rate;
  ADMaterialProperty<Real> & _merit;
};
