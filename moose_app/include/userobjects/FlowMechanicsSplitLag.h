// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "GeneralUserObject.h"

class FlowMechanicsSplitLag : public GeneralUserObject
{
public:
  static InputParameters validParams();
  FlowMechanicsSplitLag(const InputParameters & parameters);
  void initialize() override {}
  void execute() override;
  void finalize() override {}
};
