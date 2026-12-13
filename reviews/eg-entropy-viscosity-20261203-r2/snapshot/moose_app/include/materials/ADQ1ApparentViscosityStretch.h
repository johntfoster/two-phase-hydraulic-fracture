// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "Material.h"

#include <array>

class ADQ1ApparentViscosityStretch : public Material
{
public:
  static InputParameters validParams();
  ADQ1ApparentViscosityStretch(const InputParameters & parameters);

protected:
  void computeQpProperties() override;

  const std::array<const ADVariableValue *, 2> _displacement_dofs;
  ADMaterialProperty<Real> & _effective_jacobian;
};
