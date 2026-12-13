// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "FlowMechanicsSplitLag.h"

class AcceleratedFlowMechanicsSplitLag : public FlowMechanicsSplitLag
{
public:
  static InputParameters validParams();
  AcceleratedFlowMechanicsSplitLag(const InputParameters & parameters);
  void execute() override;
};
