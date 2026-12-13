// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "ADIntegratedBC.h"

class ADFractureOpenMassFlux : public ADIntegratedBC
{
public:
  static InputParameters validParams();
  ADFractureOpenMassFlux(const InputParameters & parameters);

protected:
  ADReal computeQpResidual() override;

  const ADMaterialProperty<RealVectorValue> & _negative_mass_flux;
};
