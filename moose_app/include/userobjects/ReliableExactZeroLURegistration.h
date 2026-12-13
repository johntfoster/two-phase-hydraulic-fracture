#pragma once

#include "GeneralUserObject.h"

/** Register direct refinement of the unchanged linear system. */
class ReliableExactZeroLURegistration : public GeneralUserObject
{
public:
  static InputParameters validParams();
  ReliableExactZeroLURegistration(const InputParameters & parameters);
  void initialize() override {}
  void execute() override {}
  void finalize() override {}
};
