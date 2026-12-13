#pragma once

#include "GeneralUserObject.h"

/** Install explicit linear-residual convergence without changing a PDE row. */
class TrueResidualKSPConvergence : public GeneralUserObject
{
public:
  static InputParameters validParams();
  TrueResidualKSPConvergence(const InputParameters & parameters);
  void initialSetup() override;
  void initialize() override {}
  void execute() override;
  void finalize() override {}

private:
  void install();
};
