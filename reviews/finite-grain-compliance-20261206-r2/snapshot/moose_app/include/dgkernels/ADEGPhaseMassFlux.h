// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADDGKernel.h"
#include "RankTwoTensor.h"
class ADEGPhaseMassFlux : public ADDGKernel
{
public:
 static InputParameters validParams();
 ADEGPhaseMassFlux(const InputParameters &);
protected:
 ADReal computeQpResidual(Moose::DGResidualType) override;
 const ADMaterialProperty<RealVectorValue> & _negative_flux, & _neighbor_flux;
 const ADMaterialProperty<Real> & _pressure, & _neighbor_pressure;
 const ADMaterialProperty<RankTwoTensor> & _mobility, & _neighbor_mobility;
 const Real _penalty;
};
