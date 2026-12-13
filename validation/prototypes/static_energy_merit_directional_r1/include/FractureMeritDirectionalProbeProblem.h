// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "FractureProblem.h"

/** Held-history energy derivative diagnostic; stops before a Newton update. */
class FractureMeritDirectionalProbeProblem : public FractureProblem
{
public:
  static InputParameters validParams();
  FractureMeritDirectionalProbeProblem(const InputParameters & parameters);
  void computeJacobianSys(NonlinearImplicitSystem & system,
                          const NumericVector<Number> & solution,
                          SparseMatrix<Number> & jacobian) override;
private:
  const std::string _output;
  const PostprocessorName _merit;
  const Real _scale;
  const Real _offset;
  const std::vector<Real> _steps;
};
