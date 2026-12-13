// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "FractureProblem.h"

/** Diagnose selected raw residual directions with optional coefficient bounds. */
class FractureBoundedLateJacobianProbeProblem : public FractureProblem
{
public:
  static InputParameters validParams();
  FractureBoundedLateJacobianProbeProblem(const InputParameters & parameters);
  void computeJacobianSys(NonlinearImplicitSystem & system,
                          const NumericVector<Number> & solution,
                          SparseMatrix<Number> & jacobian) override;
private:
  const std::vector<NonlinearVariableName> _probe_variables;
  const std::vector<Real> _probe_steps;
  const bool _probe_row_blocks;
  const std::string _probe_direction_output;
  const std::vector<NonlinearVariableName> _bounded_variables;
  const Real _lower, _upper;
  const unsigned int _requested_jacobian;
  unsigned int _jacobian_calls = 0;
  bool _probing = false;
};
