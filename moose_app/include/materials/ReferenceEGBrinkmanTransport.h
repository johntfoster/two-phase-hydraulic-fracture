// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "Material.h"
#include "RankTwoTensor.h"

class ReferenceEGBrinkmanTransport : public Material
{
public:
  static InputParameters validParams();
  ReferenceEGBrinkmanTransport(const InputParameters &);
protected:
  void computeQpProperties() override;
  const ADMaterialProperty<Real> & _density, & _porosity, & _fraction, & _J;
  const ADMaterialProperty<Real> & _drag, & _shear, & _kr, & _log_sensitivity;
  const ADMaterialProperty<RealVectorValue> & _negative_volume_flux;
  const ADMaterialProperty<RankTwoTensor> & _inverse;
  const Real _viscosity, _permeability;
  const Real _fraction_floor;
  const ADMaterialProperty<Real> * const _shear_viscosity;
  ADMaterialProperty<RankTwoTensor> & _resistance, & _mobility;
  MaterialProperty<RealVectorValue> & _speed;
};
