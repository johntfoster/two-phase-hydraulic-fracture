// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "ADKernel.h"

class ADFractureWeakBalance : public ADKernel
{
public:
  static InputParameters validParams();
  ADFractureWeakBalance(const InputParameters & parameters);

protected:
  ADReal computeQpResidual() override;
  void precalculateResidual() override;

  const ADMaterialProperty<Real> * const _local;
  const ADMaterialProperty<RealVectorValue> * const _gradient;
  const Real _rate_coefficient;
  const ADMaterialProperty<Real> * const _rate_weight;
  const ADVariableValue * const _rate;
  /// Lump the local term at the nodes of the test functions (nodal quadrature).
  const bool _lumped;
  std::vector<unsigned int> _lump_qp;
  std::vector<Real> _lump_weight;
};
