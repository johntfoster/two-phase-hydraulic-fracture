// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "NodalScalarKernel.h"

class PrescribedNodalValue : public NodalScalarKernel
{
public:
  static InputParameters validParams();
  PrescribedNodalValue(const InputParameters & parameters);

  void reinit() override;
  void computeResidual() override;
  void computeJacobian() override;

protected:
  const unsigned int _field_number;
  const Function & _target;
  dof_id_type _field_dof = 0;
  Real _field_value = 0.;
};
