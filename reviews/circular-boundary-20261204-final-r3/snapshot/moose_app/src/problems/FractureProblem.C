// SPDX-License-Identifier: Apache-2.0
#include "FractureProblem.h"

#include "libmesh/nonlinear_implicit_system.h"
#include "libmesh/numeric_vector.h"
#include "libmesh/petsc_nonlinear_solver.h"

registerMooseObject("FourPhaseFractureApp", FractureProblem);

InputParameters
FractureProblem::validParams()
{
  auto params = FEProblem::validParams();
  params.addClassDescription("Reports the damped Newton direction to the PETSc line search.");
  params.addParam<bool>("recover_function_domain_errors", false,
                       "Let PETSc retry rejected residual-domain trials within its line search. "
                       "Jacobian-domain failures still stop the solve.");
  return params;
}

FractureProblem::FractureProblem(const InputParameters & parameters)
  : FEProblem(parameters),
    _recover_function_domain_errors(getParam<bool>("recover_function_domain_errors"))
{
}

void
FractureProblem::computeResidualSys(NonlinearImplicitSystem & system,
                                    const NumericVector<Number> & solution,
                                    NumericVector<Number> & residual)
{
  FEProblem::computeResidualSys(system, solution, residual);
  if (!_recover_function_domain_errors || !getFailNextSystemConvergenceCheck())
    return;

  auto & solver = static_cast<libMesh::PetscNonlinearSolver<Number> &>(*system.nonlinear_solver);
  PetscBool function_domain_error = PETSC_FALSE, jacobian_domain_error = PETSC_FALSE;
  LibmeshPetscCall(SNESGetFunctionDomainError(solver.snes(), &function_domain_error));
  LibmeshPetscCall(SNESGetJacobianDomainError(solver.snes(), &jacobian_domain_error));
  if (function_domain_error && !jacobian_domain_error)
  {
    // Preserve PETSc's domain rejection. Only remove the framework latch
    // that would prevent a subsequent line-search residual evaluation.
    resetFailNextSystemConvergenceCheck();
    _console << "FractureProblem: rejected residual-domain trial; PETSc may backtrack.\n";
  }
}

void
FractureProblem::computePostCheck(NonlinearImplicitSystem & system,
                                  const NumericVector<Number> & old_solution,
                                  NumericVector<Number> & search_direction,
                                  NumericVector<Number> & new_solution,
                                  bool & changed_search_direction,
                                  bool & changed_new_solution)
{
  auto trial_decrement = old_solution.clone();
  trial_decrement->add(-1, new_solution);
  FEProblem::computePostCheck(system,
                              old_solution,
                              *trial_decrement,
                              new_solution,
                              changed_search_direction,
                              changed_new_solution);
  if (getFailNextSystemConvergenceCheck())
  {
    auto & solver = static_cast<libMesh::PetscNonlinearSolver<Number> &>(*system.nonlinear_solver);
    SNESLineSearch line_search;
    LibmeshPetscCall(SNESGetLineSearch(solver.snes(), &line_search));
    LibmeshPetscCall(SNESLineSearchSetReason(line_search, SNES_LINESEARCH_FAILED_DOMAIN));
  }
  if (changed_new_solution)
  {
    // The basic line search repeats its VI projection after a direction change.
    search_direction = old_solution;
    search_direction.add(-1, new_solution);
    changed_search_direction = true;
  }
}
