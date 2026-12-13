// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "ADDGKernel.h"

class ADFractureEnrichmentFlux : public ADDGKernel
{
public:
  static InputParameters validParams();
  ADFractureEnrichmentFlux(const InputParameters & parameters);

protected:
  ADReal computeQpResidual(Moose::DGResidualType type) override;

  const ADMaterialProperty<RealVectorValue> & _negative_volume_flux, & _neighbor_volume_flux;
  const ADMaterialProperty<Real> & _density, & _neighbor_density;
};
