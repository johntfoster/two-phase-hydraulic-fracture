#pragma once

#include "GeneralUserObject.h"

/** Check linear convergence with a bounded, accurately evaluated residual. */
class AccurateResidualKSPConvergence : public GeneralUserObject
{
public:
  static InputParameters validParams();
  AccurateResidualKSPConvergence(const InputParameters & parameters);
  void initialSetup() override;
  void initialize() override {}
  void execute() override;
  void finalize() override {}

private:
  void install();
};
