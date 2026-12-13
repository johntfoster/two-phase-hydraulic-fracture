// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "Material.h"
#include "RankTwoTensor.h"
class ReferenceEGDarcyTransport : public Material
{
public:
 static InputParameters validParams();
 ReferenceEGDarcyTransport(const InputParameters &);
protected:
 void computeQpProperties() override;
 const ADMaterialProperty<Real> & _density, & _porosity, & _J, & _drag, & _kr, & _log_sensitivity;
 const ADMaterialProperty<RealVectorValue> & _negative_volume_flux;
 const ADMaterialProperty<RankTwoTensor> & _inverse;
 const Real _viscosity, _permeability;
 ADMaterialProperty<RankTwoTensor> & _mobility;
 MaterialProperty<RealVectorValue> & _speed;
};
