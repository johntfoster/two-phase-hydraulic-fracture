// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "FractureJacobianProbeProblem.h"

/** Run the existing action diagnostic after earlier ordinary Jacobian assemblies. */
class FractureLateJacobianProbeProblem : public FractureJacobianProbeProblem
{
public:
  static InputParameters validParams();
  FractureLateJacobianProbeProblem(const InputParameters & parameters);
  void computeJacobianSys(NonlinearImplicitSystem & system,
                          const NumericVector<Number> & solution,
                          SparseMatrix<Number> & jacobian) override;

private:
  const unsigned int _requested_jacobian;
  unsigned int _jacobian_calls = 0;
};
