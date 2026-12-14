// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ElementIntegralPostprocessor.h"

/// Integral of a material property with the nodal (lumped) rule of a nodal variable:
/// sum over elements and nodes k of (integral of phi_k) * property(x_k). This is the
/// phase mass conserved by balances assembled with ADFractureWeakBalance lumped = true.
class LumpedElementIntegralMaterialProperty : public ElementIntegralPostprocessor
{
public:
  static InputParameters validParams();
  LumpedElementIntegralMaterialProperty(const InputParameters & parameters);

protected:
  Real computeIntegral() override;
  Real computeQpIntegral() override { return 0; }

  const ADMaterialProperty<Real> & _prop;
  const MooseVariableFE<Real> & _lump_variable;
};
