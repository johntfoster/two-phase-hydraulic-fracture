// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "Material.h"

// Active quadratic capillary pressure relation, eq:ct-pressures-potentials.
class ADFracturePhasePressureGradient : public Material
{
public:
  static InputParameters validParams();
  ADFracturePhasePressureGradient(const InputParameters & parameters);
protected:
  void computeQpProperties() override;
  const ADVariableGradient & _pw_gradient, & _pressure_enrichment_gradient;
  const ADVariableGradient & _sg_gradient, & _saturation_enrichment_gradient;
  const ADVariableValue & _sg, & _saturation_enrichment, & _damage;
  const ADVariableGradient & _damage_gradient;
  const bool _gas;
  const Real _curvature, _crack_curvature;
  ADMaterialProperty<RealVectorValue> & _gradient;
};
