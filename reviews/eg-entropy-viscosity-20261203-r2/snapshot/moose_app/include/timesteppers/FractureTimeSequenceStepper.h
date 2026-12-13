// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "TimeSequenceStepper.h"

class FractureTimeSequenceStepper : public TimeSequenceStepper
{
public:
  static InputParameters validParams();
  FractureTimeSequenceStepper(const InputParameters & parameters);

protected:
  Real computeFailedDT() override;
};
