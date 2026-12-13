#pragma once

#include "GeneralUserObject.h"

/** Register a solver for the existing assembled equations; no physical rows. */
class ExactZeroLURegistration : public GeneralUserObject
{
public:
  static InputParameters validParams();
  ExactZeroLURegistration(const InputParameters & parameters);
  void initialize() override {}
  void execute() override {}
  void finalize() override {}
};
