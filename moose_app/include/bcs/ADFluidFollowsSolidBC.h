// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "ADNodalBC.h"

// No-slip specialization of eq:active-normal-flow-pullback, using
// the displacement-rate kinematics in eq:ct-kinematic-weak.
class ADFluidFollowsSolidBC : public ADNodalBC
{
public:
  static InputParameters validParams();
  ADFluidFollowsSolidBC(const InputParameters & parameters);
protected:
  ADReal computeQpResidual() override;
  const ADVariableValue & _solid_velocity;
};
