// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "Material.h"
#include "RankTwoTensor.h"
class ReferenceEGLegacyFluxTransport : public Material
{
public:
  static InputParameters validParams();
  ReferenceEGLegacyFluxTransport(const InputParameters &);
protected:
  void computeQpProperties() override;
  const ADMaterialProperty<Real> & _density, & _porosity, & _J;
  const ADMaterialProperty<Real> & _drag, & _shear, & _log_sensitivity;
  const ADMaterialProperty<Real> & _bulk;
  const ADMaterialProperty<RealVectorValue> & _negative_volume_flux;
  const ADMaterialProperty<RankTwoTensor> & _inverse;
  ADMaterialProperty<RankTwoTensor> & _resistance, & _mobility;
  MaterialProperty<RealVectorValue> & _speed;
};
