// SPDX-License-Identifier: Apache-2.0
#include "FractureTimeSequenceStepper.h"

#include <algorithm>
#include <cmath>
#include <limits>

registerMooseObject("FourPhaseFractureApp", FractureTimeSequenceStepper);

InputParameters
FractureTimeSequenceStepper::validParams()
{
  auto params = TimeSequenceStepper::validParams();
  params.addClassDescription("Stops repeated failed steps at the time-sequence roundoff limit.");
  return params;
}

FractureTimeSequenceStepper::FractureTimeSequenceStepper(const InputParameters & parameters)
  : TimeSequenceStepper(parameters)
{
}

Real
FractureTimeSequenceStepper::computeFailedDT()
{
  const Real scale = std::max(std::abs(_time), _dt_min);
  const Real roundoff = 4 * std::numeric_limits<Real>::epsilon() * scale;
  if (computeDT() <= _dt_min + roundoff)
    mooseError("The failed time-sequence step reached the minimum increment.");
  return TimeSequenceStepper::computeFailedDT();
}
