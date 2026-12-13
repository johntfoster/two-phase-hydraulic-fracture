#pragma once

#include "GeneralUserObject.h"

/** Register direct refinement of the unchanged linear system. */
class ReleasedReliableLURegistration : public GeneralUserObject
{
public:
  static InputParameters validParams();
  ReleasedReliableLURegistration(const InputParameters & parameters);
  void initialize() override {}
  void execute() override {}
  void finalize() override {}
};
