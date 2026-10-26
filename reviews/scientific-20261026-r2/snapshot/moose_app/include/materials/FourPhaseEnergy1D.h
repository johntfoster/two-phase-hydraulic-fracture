// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADMaterial.h"
#include <array>

/** Plane-strain constitutive derivatives of the declared common-reference energy. */
class FourPhaseEnergy1D : public ADMaterial
{
public:
  static InputParameters validParams();
  FourPhaseEnergy1D(const InputParameters &);
protected:
  void computeQpProperties() override;
  std::array<const ADVariableValue *,4> _m, _phi;
  const ADVariableValue &_d, &_pe;
  const ADVariableGradient &_gu, &_gd;
  std::vector<Real> _r0, _kg, _shear, _bulk;
  unsigned int _model;
  Real _cap0, _cap1;
  ADMaterialProperty<Real> &_F, &_E, &_P, &_Y, &_Xi, &_zeta;
  std::array<ADMaterialProperty<Real> *,4> _mu, _pressure, _fraction;
};
