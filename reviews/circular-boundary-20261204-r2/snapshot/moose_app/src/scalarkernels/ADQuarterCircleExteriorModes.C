// SPDX-License-Identifier: Apache-2.0
#include "ADQuarterCircleExteriorModes.h"
#include "QuarterCircleExteriorData.h"

registerMooseObject("FourPhaseFractureApp", ADQuarterCircleExteriorModes);

InputParameters
ADQuarterCircleExteriorModes::validParams()
{
  auto p = ADScalarKernel::validParams();
  p.addClassDescription("Exact modal self stiffness for the conservative circular exterior.");
  p.addRequiredParam<UserObjectName>("exterior", "Shared quarter-circle exterior data.");
  return p;
}

ADQuarterCircleExteriorModes::ADQuarterCircleExteriorModes(const InputParameters & p)
  : ADScalarKernel(p), _exterior(getUserObject<QuarterCircleExteriorData>("exterior"))
{
  if (static_cast<unsigned int>(_var.order()) != _exterior.size())
    mooseError("Exterior scalar order must equal 1+2*modes.");
}

ADReal
ADQuarterCircleExteriorModes::computeQpResidual()
{
  ADReal value = 0;
  for (unsigned int j = 0; j < _exterior.size(); ++j)
    value -= _exterior.norm(_i) * _exterior.stiffness(_i, j) * _u[j];
  return value;
}
