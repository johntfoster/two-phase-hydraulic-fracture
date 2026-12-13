// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "FEProblem.h"

/** Preserves constrained Newton updates and conforming reference-face traces. */
class FractureProblem : public FEProblem
{
public:
  static InputParameters validParams();
  FractureProblem(const InputParameters & parameters);

  void reinitNeighbor(const Elem * elem, unsigned int side, const THREAD_ID tid) override;

  void computeResidualSys(NonlinearImplicitSystem & system,
                          const NumericVector<Number> & solution,
                          NumericVector<Number> & residual) override;

  void computePostCheck(NonlinearImplicitSystem & system,
                        const NumericVector<Number> & old_solution,
                        NumericVector<Number> & search_direction,
                        NumericVector<Number> & new_solution,
                        bool & changed_search_direction,
                        bool & changed_new_solution) override;

private:
  const bool _recover_function_domain_errors;
  const bool _project_conforming_reference_faces;
};
