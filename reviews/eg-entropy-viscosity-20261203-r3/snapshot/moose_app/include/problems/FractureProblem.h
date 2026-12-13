// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "FEProblem.h"

/** Keeps the PETSc variational-inequality projection after Newton damping. */
class FractureProblem : public FEProblem
{
public:
  static InputParameters validParams();
  FractureProblem(const InputParameters & parameters);

  void computePostCheck(NonlinearImplicitSystem & system,
                        const NumericVector<Number> & old_solution,
                        NumericVector<Number> & search_direction,
                        NumericVector<Number> & new_solution,
                        bool & changed_search_direction,
                        bool & changed_new_solution) override;
};
