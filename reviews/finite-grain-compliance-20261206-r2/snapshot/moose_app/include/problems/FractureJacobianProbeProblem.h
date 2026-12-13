// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "FractureProblem.h"

/** Measures Jacobian actions at the first Newton state, then terminates. */
class FractureJacobianProbeProblem : public FractureProblem
{
public:
  static InputParameters validParams();
  FractureJacobianProbeProblem(const InputParameters & parameters);
  void computeJacobianSys(NonlinearImplicitSystem & system,
                          const NumericVector<Number> & solution,
                          SparseMatrix<Number> & jacobian) override;
private:
  const std::vector<NonlinearVariableName> _probe_variables;
  const std::vector<Real> _probe_steps;
  const bool _probe_row_blocks;
  const std::string _probe_direction_output;
  bool _probing = false;
};
